"""Compare the pipeline with the expected results of the golden traces."""

import os
import warnings
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import pytest

from psim_adapters.wireshark.pcapng_reader import read_frames
from psim_cli.test.golden.golden_evidence import (
    build_evidence,
    read_expected_evidence,
    split_scores,
    write_expected_evidence,
)
from psim_cli.test.golden.golden_run import (
    LAB,
    GoldenRun,
    build_index_lines,
    drop_labels,
    list_field_names,
    list_labels,
    read_expected_details,
    read_expected_index,
    run_pipeline,
    write_expected,
)
from psim_core.model.identifiers import compute_trace_id

pytestmark = pytest.mark.integration

# A checklist names both parts of a message in two frames.
SERVICE_SEPARATOR = ","
DATA_PART = "(DATA)"
CIPHERED_TYPE = "nas.ciphered"
LEVELS = ("ue_contexts", "instances", "bindings", "pack")
SCORE_TOLERANCE = 0.01


class Golden(NamedTuple):
    run: GoldenRun
    expected: Path


@pytest.fixture(scope="module", params=["4g/3a", "5g/3a"])
def golden(
    request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[Golden]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-golden`")
    directory = LAB / request.param
    for run in run_pipeline(
        directory, tmp_path_factory.mktemp("data"), server_url
    ):
        expected = directory / "expected"
        if request.config.getoption("--update"):
            write_expected(run, expected)
            write_expected_evidence(run.evidence, expected)
        yield Golden(run, expected)


def test_given_golden_trace_when_indexed_then_level_1_is_equal(
    golden: Golden,
) -> None:
    actual = build_index_lines(golden.run.records)

    assert actual == read_expected_index(golden.expected)


def test_given_golden_trace_when_decoded_in_full_then_level_2_is_equal(
    golden: Golden,
) -> None:
    actual = {
        key: detail.model_dump(mode="json")
        for key, detail in golden.run.details.items()
    }
    expected = read_expected_details(golden.expected)

    assert drop_labels(actual) == drop_labels(expected)
    for key, detail in actual.items():
        if list_labels(detail) != list_labels(expected[key]):
            # A soft difference: a person reads it, and the test passes.
            warnings.warn(f"new labels in message {key}", stacklevel=1)


@pytest.mark.parametrize("level", LEVELS)
def test_given_golden_trace_when_published_then_levels_3_to_6_are_equal(
    golden: Golden, level: str
) -> None:
    actual, scores = split_scores(build_evidence(golden.run.evidence))
    expected, expected_scores = split_scores(
        read_expected_evidence(golden.expected)
    )

    assert actual[level] == expected[level]
    if level == "instances":
        assert scores == pytest.approx(expected_scores, abs=SCORE_TOLERANCE)


def test_given_every_message_when_indexed_then_type_and_ends_are_known(
    golden: Golden,
) -> None:
    unknown = [
        record.key
        for record in golden.run.records.values()
        if record.msg_type.endswith(".unknown")
        or None in {record.src_node, record.dst_node, record.interface}
    ]

    assert golden.run.records
    assert unknown == []


def test_given_null_algorithm_when_deciphered_then_each_nas_is_open(
    golden: Golden,
) -> None:
    (context,) = golden.run.decode_report.nas

    assert context.ciphering in {"EEA0", "NEA0"}
    assert (context.deciphered > 0, context.ciphered) == (True, 0)
    assert CIPHERED_TYPE not in {
        record.msg_type for record in golden.run.records.values()
    }


def test_given_null_algorithm_when_deciphered_then_frames_keep_their_shape(
    golden: Golden,
) -> None:
    merged = list(read_frames(golden.run.merged))
    derived = list(read_frames(golden.run.derived))

    # Everything but the data: the number, the time and both lengths.
    assert [
        (len(frame.data), frame._replace(data=b"")) for frame in derived
    ] == [(len(frame.data), frame._replace(data=b"")) for frame in merged]
    assert golden.run.decode_report.derived_trace.id == compute_trace_id(
        derived
    )
    # The header type of a NAS message has 4 bits, so few bytes change.
    changed = [
        sum(a != b for a, b in zip(old.data, new.data, strict=True))
        for old, new in zip(merged, derived, strict=True)
    ]
    assert sum(changed) == golden.run.decode_report.nas[0].deciphered


def test_given_checklist_when_indexed_then_messages_are_those_of_the_person(
    golden: Golden,
) -> None:
    run = golden.run

    for message in run.checklist["procedure"]["messages"]:
        name, separator, _ = message["message"].partition(SERVICE_SEPARATOR)
        records = run.find_records(message["frame"])
        if message["message"].endswith(DATA_PART):
            # The frame has only the body of a message that started before.
            assert records == []
            continue
        (record,) = records
        assert (record.src_node, record.dst_node) == (
            message["from"],
            message["to"],
        )
        assert record.msg_name
        if separator:
            assert record.msg_name.startswith(name)
        else:
            assert record.msg_name == name
        names = list_field_names(run.details[record.key].model_dump())
        assert message["fields"].keys() <= names


def test_given_checklist_when_correlated_then_messages_belong_to_one_ue(
    golden: Golden,
) -> None:
    run = golden.run
    owners = {item.message_key: item.ue_id for item in run.evidence.timeline}

    assert owners.keys() == run.records.keys()
    procedure = {owners[key] for key in _map_checklist(run).values()}
    assert procedure == {owner for owner in owners.values() if owner}
    assert len(procedure) == 1


def test_given_checklist_when_bound_then_steps_have_messages_of_the_person(
    golden: Golden,
) -> None:
    run = golden.run
    expected = _map_checklist(run)
    prefix = f"{run.checklist['procedure']['variant']}/main/"

    bindings = {
        item.step.removeprefix(prefix): item
        for item in run.evidence.bindings.bindings
    }

    assert {
        step: item.message_keys[0]
        for step, item in bindings.items()
        if item.message_keys
    } == expected
    # The only other message steps are on the radio, which has no capture.
    others = {item.reason for s, item in bindings.items() if s not in expected}
    assert others == {"not_observable:Uu"}


def test_given_lab_trace_when_published_then_default_pack_of_its_variant(
    golden: Golden,
) -> None:
    evidence = golden.run.evidence
    (instance,) = (
        item
        for item in evidence.instances
        if item.instance_id == evidence.instance_id
    )

    assert instance.outcome == evidence.pack.outcome == "success::normal"
    assert evidence.pack.trace_class == "lab"
    assert evidence.pack.counts.CIPHERED == 0
    published = evidence.index.variants[evidence.pack.variant]
    assert published.default == evidence.pack.pack_id


def _map_checklist(run: GoldenRun) -> dict[str, str]:
    """Return the message key of each step that the person confirmed."""
    return {
        message["step"]: record.key
        for message in run.checklist["procedure"]["messages"]
        for record in run.find_records(message["frame"])
    }
