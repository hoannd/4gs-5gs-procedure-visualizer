"""Compare the content of the variants 3a with the messages of the lab traces.

The Binder makes this comparison for all traces later. This test has a smaller
question: does each step of the written content have its message in the trace?
"""

import json
from functools import cache
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML

from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    FilesystemContentSourcesAdapter,
)
from psim_core.authoring.content_set import (
    ContentSet,
    list_message_steps,
    list_steps,
    load_content,
)
from psim_core.model.content_files import VerificationFile
from psim_core.model.scenario import MessageStep, StepMatch

ROOT = Path(__file__).resolve().parents[3]
VARIANTS = ("4g/3a", "5g/3a")
Record = dict[str, Any]


@cache
def _load_content() -> ContentSet:
    sources = FilesystemContentSourcesAdapter(ROOT / "content")
    content, issues = load_content(sources)
    assert issues == []
    return content


def _list_observable_steps(variant: str) -> list[MessageStep]:
    file = _load_content().map_variants()[variant]
    return [step for _, step in list_message_steps(file) if step.observable]


@cache
def _list_records(variant: str) -> list[Record]:
    path = ROOT / "test/golden/lab" / variant / "expected/message-index.jsonl"
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


@cache
def _map_node_types(variant: str) -> dict[str, set[str]]:
    path = ROOT / "test/golden/lab" / variant / "topology.yaml"
    nodes = YAML(typ="safe").load(path.read_text("utf-8"))["nodes"]
    return {
        node["name"]: (
            {node["type"]}
            if isinstance(node["type"], str)
            else set(node["type"])
        )
        for node in nodes
    }


def _get_value(record: Record, name: str) -> object:
    group, _, key = name.partition(".")
    return record[group].get(key) if key else record[group]


def _is_match(record: Record, match: StepMatch) -> bool:
    if match.any is not None:
        return any(_is_match(record, choice) for choice in match.any)
    return record["msg_type"] == match.msg_type and all(
        _get_value(record, name) == value
        for name, value in (match.where or {}).items()
    )


def _list_procedure_records(variant: str) -> list[Record]:
    """Return the part of the trace from the first step to the last step."""
    records = _list_records(variant)
    steps = _list_observable_steps(variant)
    places = [
        next(
            place
            for place, record in enumerate(records)
            if step.match and _is_match(record, step.match)
        )
        for step in (steps[0], steps[-1])
    ]
    return records[places[0] : places[1] + 1]


def _find_evidence(variant: str, step: MessageStep) -> list[int]:
    assert step.match is not None
    return [
        place
        for place, record in enumerate(_list_procedure_records(variant))
        if _is_match(record, step.match)
    ]


@pytest.mark.parametrize("variant", VARIANTS)
def test_given_lab_trace_when_matched_then_each_step_has_its_message(
    variant: str,
) -> None:
    types = _map_node_types(variant)
    records = _list_procedure_records(variant)
    for step in _list_observable_steps(variant):
        evidence = _find_evidence(variant, step)
        assert evidence, f"{step.id} has no message"
        assert len(evidence) == 1 or (step.match and step.match.multi)
        for place in evidence:
            record = records[place]
            assert record["interface"] == step.interface, step.id
            assert step.from_ in types[record["src_node"]], step.id
            assert step.to in types[record["dst_node"]], step.id


@pytest.mark.parametrize("variant", VARIANTS)
def test_given_lab_trace_when_matched_then_order_is_that_of_steps(
    variant: str,
) -> None:
    places = [
        _find_evidence(variant, step)[0]
        for step in _list_observable_steps(variant)
    ]

    assert places == sorted(places)


@pytest.mark.parametrize("variant", VARIANTS)
def test_given_content_when_loaded_then_each_step_has_opened_clause(
    variant: str,
) -> None:
    content = _load_content()
    opened = {
        item.step: item.spec
        for file in content.list_files(VerificationFile)
        for item in file.model.root
    }
    for placed in list_steps(content.map_variants()[variant]):
        reference = placed.step.spec_ref
        spec = opened[placed.step_id]
        assert reference is not None
        assert spec.version
        assert (spec.doc, spec.clause, spec.step) == (
            reference.doc,
            reference.clause,
            reference.step,
        )
