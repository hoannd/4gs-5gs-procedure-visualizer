"""Compare the pipeline with the expected results of the golden traces."""

import os
import re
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
    GOLDEN,
    Evidence,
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

# The variants with a scenario and a signature run the nine stages. The others
# run S1 to S4 and S8, for the levels 1 and 2.
WITH_CONTENT = ("lab/4g/3a", "lab/5g/3a")
WITHOUT_CONTENT = (
    "lab/4g/1a",
    "lab/4g/2a",
    "lab/4g/4a",
    "lab/4g/5a",
    "lab/5g/1a",
    "lab/5g/1b",
    "lab/5g/2a",
    "lab/5g/4a",
    "lab/5g/5a",
    "long/4g/one-ue",
    "long/5g/one-ue",
)
# S3 follows a security context on one connection only. After idle, the UE has
# a new connection without a Security Mode Command, so S3 opens nothing there.
STILL_CIPHERED = {
    "lab/4g/5a": {"677.1"},
    "lab/5g/4a": {"888.1"},
    "lab/5g/5a": {"973.1", "976.1", "977.1"},
    "long/4g/one-ue": {"644.1"},
    "long/5g/one-ue": {
        "847.1",
        "992.1",
        "995.1",
        "996.1",
        "1046.1",
        "1086.1",
    },
}
# The work package R1-08c gives the SBI messages of these traces their names.
# Until then, only the traces with content compare them with the checklist.
SBI = "sbi"
SERVICE_OPERATION = re.compile(r"N[a-z0-9]+_")
# A checklist names both parts of a message in two frames.
DATA_PART = "(DATA)"
CIPHERED_TYPE = "nas.ciphered"
LEVELS = ("ue_contexts", "instances", "bindings", "pack")
SCORE_TOLERANCE = 0.01


class Golden(NamedTuple):
    run: GoldenRun
    expected: Path
    # Message keys of the NAS messages that S3 cannot open yet.
    ciphered: set[str]
    has_sbi_names: bool


needs_content = pytest.mark.parametrize("golden", WITH_CONTENT, indirect=True)


@pytest.fixture(scope="module", params=[*WITH_CONTENT, *WITHOUT_CONTENT])
def golden(
    request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[Golden]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-golden`")
    directory = GOLDEN / request.param
    for run in run_pipeline(
        directory,
        tmp_path_factory.mktemp("data"),
        server_url,
        has_content=request.param in WITH_CONTENT,
    ):
        expected = directory / "expected"
        if request.config.getoption("--update"):
            write_expected(run, expected)
            if run.evidence is not None:
                write_expected_evidence(run.evidence, expected)
        yield Golden(
            run,
            expected,
            STILL_CIPHERED.get(request.param, set()),
            has_sbi_names=request.param in WITH_CONTENT,
        )


@pytest.fixture
def evidence(golden: Golden) -> Evidence:
    assert golden.run.evidence is not None
    return golden.run.evidence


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


@needs_content
@pytest.mark.parametrize("level", LEVELS)
def test_given_golden_trace_when_published_then_levels_3_to_6_are_equal(
    golden: Golden, evidence: Evidence, level: str
) -> None:
    actual, scores = split_scores(build_evidence(evidence))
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
        if (
            record.msg_type.endswith(".unknown")
            and (golden.has_sbi_names or record.protocol != SBI)
        )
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
    assert golden.ciphered == {
        key
        for key, record in golden.run.records.items()
        if record.msg_type == CIPHERED_TYPE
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

    for message in run.list_messages():
        if not golden.has_sbi_names and SERVICE_OPERATION.match(
            message["message"]
        ):
            continue
        if message["message"].endswith(DATA_PART):
            # The frame has only the body of a message that started before.
            assert run.find_records(message["frame"]) == []
            continue
        keys = {record.key for record in run.find_records(message["frame"])}
        if "UE" in {message["from"], message["to"]} and golden.ciphered & keys:
            continue
        record = run.find_message(message)
        names = list_field_names(run.details[record.key].model_dump())
        assert message["fields"].keys() <= names


@needs_content
def test_given_checklist_when_correlated_then_messages_belong_to_one_ue(
    golden: Golden, evidence: Evidence
) -> None:
    run = golden.run
    owners = {item.message_key: item.ue_id for item in evidence.timeline}

    assert owners.keys() == run.records.keys()
    procedure = {owners[key] for key in _map_checklist(run).values()}
    assert procedure == {owner for owner in owners.values() if owner}
    assert len(procedure) == 1


@needs_content
def test_given_checklist_when_bound_then_steps_have_messages_of_the_person(
    golden: Golden, evidence: Evidence
) -> None:
    run = golden.run
    expected = _map_checklist(run)
    prefix = f"{run.checklist['procedure']['variant']}/main/"

    bindings = {
        item.step.removeprefix(prefix): item
        for item in evidence.bindings.bindings
    }

    assert {
        step: item.message_keys[0]
        for step, item in bindings.items()
        if item.message_keys
    } == expected
    # The only other message steps are on the radio, which has no capture.
    others = {item.reason for s, item in bindings.items() if s not in expected}
    assert others == {"not_observable:Uu"}


@needs_content
def test_given_lab_trace_when_published_then_default_pack_of_its_variant(
    evidence: Evidence,
) -> None:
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
        for message in run.list_messages()
        if not message["message"].endswith(DATA_PART)
        for record in (run.find_message(message),)
    }
