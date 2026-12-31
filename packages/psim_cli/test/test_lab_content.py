"""Compare the content of the variants with the messages of the lab traces.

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
from psim_core.model.content_files import LifelinesFile, VerificationFile
from psim_core.model.scenario import MessageStep, StepMatch

ROOT = Path(__file__).resolve().parents[3]
VARIANTS = (
    "4g/1a",
    "4g/2a",
    "4g/3a",
    "4g/4a",
    "4g/5a",
    "4g/6a",
    "4g/8a",
    "4g/9a",
    "4g/10a",
    "5g/1a",
    "5g/1b",
    "5g/2a",
    "5g/3a",
    "5g/4a",
    "5g/5a",
    "5g/6a",
    "5g/8a",
    "5g/9a",
    "5g/10a",
    "5g/11a",
)
# Optional steps that the lab network does not have.
STEPS_WITHOUT_MESSAGE = {
    # The UE of the lab detaches because of a switch off.
    "4g/2a/main/s9",
    "4g/4a/main/s5",
    "4g/4a/main/s5a",
    # The MME of the lab keeps the GUTI, and does not authenticate again.
    "4g/5a/main/s7",
    "4g/9a/main/s5",
    "4g/9a/main/s5a",
    "4g/9a/main/s9",
    "5g/9a/main/s5",
    "5g/9a/main/s5a",
    "5g/9a/main/s6",
    "5g/9a/main/s6a",
    # The two gNB of the lab forward no data, and the source does not send the
    # state of its radio bearers.
    "5g/6a/preparation/s9",
    "5g/6a/preparation/s9a",
    "5g/6a/execution/s3",
    "5g/6a/execution/s4",
    "5g/6a/execution/s15",
    "5g/6a/execution/s15a",
    "5g/8a/preparation/s9",
    "5g/8a/preparation/s9a",
    "5g/8a/execution/s3",
    "5g/8a/execution/s4",
    "5g/8a/execution/s15",
    "5g/8a/execution/s15a",
    # The MME keeps the GUTI, and the PCF asks for no report of the area.
    "4g/8a/tau/s4",
    "5g/8a/registration/s3",
    "5g/8a/registration/s3a",
    # The UDM of the lab does not tell the old AMF that it is not the serving
    # AMF, so the old AMF removes nothing (ADR-PSIM-086).
    "5g/11a/registration/s2b",
    "5g/11a/registration/s2c",
    "5g/11a/registration/s2d",
    "5g/11a/registration/s2e",
    "5g/11a/registration/s2f",
    "5g/11a/registration/s2g",
}
# The MME of the lab asks for the end of the session one frame before it tells
# the UE (ADR-PSIM-080).
FRAMES_BEFORE_FIRST_STEP = {"4g/10a": 1}
# TS 23.401, clause 5.3.2.1 has ESM Information before Update Location. The
# lab network does it later (ADR-PSIM-043). The SMF of the lab answers the AMF
# after its own calls to the PCF and the UDM (ADR-PSIM-069). The user plane can
# send its End Marker before its answer (ADR-PSIM-077).
STEPS_OUT_OF_ORDER = {
    "4g/1a/security/s10",
    "4g/1a/security/s11",
    "4g/10a/main/s2",
    "5g/2a/main/s4",
    "5g/10a/main/s4",
    "4g/6a/completion/s5",
    "5g/6a/execution/s10",
    "4g/8a/completion/s5",
    "5g/8a/execution/s10",
}
# Both calls of the AMF to the AUSF have one name. The first one asks for the
# challenge, and the second one has the answer of the UE (ADR-PSIM-069). The
# last of the three calls of a handover has no type of N2 information, so the
# content can't name the difference (ADR-PSIM-077).
PLACE_AMONG_EQUAL_STEPS = {
    "5g/1a/security/s5": 0,
    "5g/1a/security/s7": 0,
    "5g/1a/security/s10": 1,
    "5g/1a/security/s10a": 1,
    "5g/6a/execution/s8": 2,
    "5g/6a/execution/s11": 2,
    "5g/8a/execution/s8": 2,
    "5g/8a/execution/s11": 2,
}
# NAS-5GS repeats a whole message in this one.
COPYING_MESSAGE = "nas-5gs.SecurityModeComplete"
Record = dict[str, Any]


@cache
def _load_content() -> ContentSet:
    sources = FilesystemContentSourcesAdapter(ROOT / "content")
    content, issues = load_content(sources)
    assert issues == []
    return content


def _list_observable_steps(variant: str) -> list[tuple[str, MessageStep]]:
    file = _load_content().map_variants()[variant]
    return [
        (placed.step_id, step)
        for placed, step in list_message_steps(file)
        if step.observable
    ]


@cache
def _list_records(variant: str) -> list[Record]:
    path = ROOT / "test/golden/lab" / variant / "expected/message-index.jsonl"
    records = [
        json.loads(line) for line in path.read_text("utf-8").splitlines()
    ]
    copying = {
        record["key"]
        for record in records
        if record["msg_type"] == COPYING_MESSAGE
    }
    return [record for record in records if record["parent"] not in copying]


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


def _get_frame(record: Record) -> int:
    return int(record["key"].partition(".")[0])


def _list_procedure_records(variant: str) -> list[Record]:
    """Return the part of the trace from the first step to the last step.

    A NAS message and the message that carries it are in one frame, and the
    diagram draws the NAS message first. So the part starts and ends with
    whole frames. It starts at the last place where the procedure starts,
    because a trace can have another procedure before this one.
    """
    records = _list_records(variant)
    steps = [
        step
        for step_id, step in _list_observable_steps(variant)
        if step_id not in STEPS_WITHOUT_MESSAGE
    ]
    first, last = (
        [
            _get_frame(record)
            for record in records
            if step.match
            and record["interface"] == step.interface
            and _is_match(record, step.match)
        ]
        for step in (steps[0], steps[-1])
    )
    start = max(first) - FRAMES_BEFORE_FIRST_STEP.get(variant, 0)
    end = min(frame for frame in last if frame >= start)
    return [record for record in records if start <= _get_frame(record) <= end]


def _find_evidence(
    variant: str, step_id: str, step: MessageStep
) -> list[Record]:
    """Return the messages of a step, without a copy inside another one.

    NAS-5GS can repeat a whole message in a container of itself.
    """
    assert step.match is not None
    found = {
        record["key"]: record
        for record in _list_procedure_records(variant)
        if record["interface"] == step.interface
        and _is_match(record, step.match)
        and _joins_nodes(variant, step, record)
    }
    evidence = [
        record for record in found.values() if record["parent"] not in found
    ]
    place = PLACE_AMONG_EQUAL_STEPS.get(step_id)
    return evidence if place is None else [evidence[place]]


def _joins_nodes(variant: str, step: MessageStep, record: Record) -> bool:
    types = _map_node_types(variant)
    # The UE has no address, so it is not in the topology.
    ends = {"ue": {"ue"}} | types
    vocabulary = _load_content().get_model(LifelinesFile)
    assert vocabulary is not None
    # Two stations of a handover have a role each, and one type.
    return (
        vocabulary.get_node_type(step.from_) in ends[record["src_node"]]
        and vocabulary.get_node_type(step.to) in ends[record["dst_node"]]
    )


def _list_other_keys(variant: str, step: MessageStep) -> set[str]:
    return {
        record["key"]
        for step_id, other in _list_observable_steps(variant)
        if step_id not in STEPS_WITHOUT_MESSAGE and other.match == step.match
        for record in _find_evidence(variant, step_id, other)
    }


@pytest.mark.parametrize("variant", VARIANTS)
def test_given_lab_trace_when_matched_then_each_step_has_its_message(
    variant: str,
) -> None:
    for step_id, step in _list_observable_steps(variant):
        evidence = _find_evidence(variant, step_id, step)
        if step_id in STEPS_WITHOUT_MESSAGE:
            assert step.optional
            # Another step can have the same message.
            assert {item["key"] for item in evidence} <= _list_other_keys(
                variant, step
            )
            continue
        assert evidence, f"{step_id} has no message"
        assert len(evidence) == 1 or (step.match and step.match.multi)


@pytest.mark.parametrize("variant", VARIANTS)
def test_given_lab_trace_when_matched_then_order_is_that_of_steps(
    variant: str,
) -> None:
    frames = [
        _get_frame(_find_evidence(variant, step_id, step)[0])
        for step_id, step in _list_observable_steps(variant)
        if step_id not in STEPS_WITHOUT_MESSAGE | STEPS_OUT_OF_ORDER
    ]

    assert frames == sorted(frames)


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
