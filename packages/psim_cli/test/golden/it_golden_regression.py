"""Compare the pipeline with the expected results of the golden traces."""

import os
import re
import warnings
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import pytest

from psim_adapters.input_files import read_link_rules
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
    build_details,
    build_index_lines,
    drop_labels,
    list_field_names,
    list_labels,
    read_expected_details,
    read_expected_index,
    run_pipeline,
    write_expected,
)
from psim_core.correlation.ue_correlation import correlate_messages
from psim_core.model import MessageRecord
from psim_core.model.identifiers import compute_trace_id

pytestmark = pytest.mark.integration

# The variants with a scenario and a signature run the nine stages. The others
# run S1 to S4 and S8, for the levels 1 and 2, and those of the 4G run S5 too,
# for level 3. The 5GS follows with the work package R1-10c.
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
    "long/4g/three-ues",
    "long/5g/one-ue",
)
# The work package R1-08c gives the SBI messages of these traces their names.
# Until then, only the traces with content compare them with the checklist.
SBI = "sbi"
SERVICE_OPERATION = re.compile(r"N[a-z0-9]+_")
# A checklist names both parts of a message in two frames.
DATA_PART = "(DATA)"
CIPHERED_TYPE = "nas.ciphered"
LEVEL_3 = "ue_contexts"
LEVELS_4_TO_6 = ("instances", "bindings", "pack")
SCORE_TOLERANCE = 0.01


class Golden(NamedTuple):
    run: GoldenRun
    expected: Path
    has_sbi_names: bool


WITH_CORRELATION = (
    *WITH_CONTENT,
    *(name for name in WITHOUT_CONTENT if "/4g/" in name),
)
# The numbers of the 5GS get their rules with the work package R1-10c.
WITH_REUSE = tuple(name for name in WITH_CORRELATION if "/4g/" in name)
# These name a subscriber, or are unique for all time (RFC 6733, 8.8).
UNIQUE_IDS = {
    "imsi",
    "subscription_id",
    "msisdn",
    "mei",
    "imeisv",
    "diameter_session_id",
}
FRAMES_OF_A_COPY = 1_000_000
needs_content = pytest.mark.parametrize("golden", WITH_CONTENT, indirect=True)
needs_correlation = pytest.mark.parametrize(
    "golden", WITH_CORRELATION, indirect=True
)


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
        has_correlation=request.param in WITH_CORRELATION,
    ):
        expected = directory / "expected"
        if request.config.getoption("--update"):
            write_expected(run, expected)
            if run.timeline is not None:
                write_expected_evidence(run, expected)
        yield Golden(
            run,
            expected,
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
    actual = build_details(golden.run)
    expected = read_expected_details(golden.expected)

    assert drop_labels(actual) == drop_labels(expected)
    for key, detail in actual.items():
        if list_labels(detail) != list_labels(expected[key]):
            # A soft difference: a person reads it, and the test passes.
            warnings.warn(f"new labels in message {key}", stacklevel=1)


@needs_correlation
def test_given_golden_trace_when_correlated_then_level_3_is_equal(
    golden: Golden,
) -> None:
    actual = build_evidence(golden.run)
    expected = read_expected_evidence(golden.expected)

    assert actual[LEVEL_3] == expected[LEVEL_3]


@needs_content
@pytest.mark.parametrize("level", LEVELS_4_TO_6)
def test_given_golden_trace_when_published_then_levels_4_to_6_are_equal(
    golden: Golden, level: str
) -> None:
    actual, scores = split_scores(build_evidence(golden.run))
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
    contexts = golden.run.decode_report.nas

    assert contexts
    for context in contexts:
        assert context.ciphering in {"EEA0", "NEA0"}
        assert (context.deciphered > 0, context.ciphered) == (True, 0)
    assert not [
        key
        for key, record in golden.run.records.items()
        if record.msg_type == CIPHERED_TYPE
    ]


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
    assert sum(changed) == sum(
        context.deciphered for context in golden.run.decode_report.nas
    )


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
        record = run.find_message(message)
        names = list_field_names(run.details[record.key].model_dump())
        assert message["fields"].keys() <= names


@needs_correlation
def test_given_checklist_when_correlated_then_one_context_for_each_ue(
    golden: Golden,
) -> None:
    run = golden.run
    assert run.timeline is not None
    owners = {item.message_key: item.ue_id for item in run.timeline}

    assert owners.keys() == run.records.keys()
    contexts: dict[str | None, set[str | None]] = {}
    for procedure in run.list_procedures():
        # A trace with one UE gives it no name.
        contexts.setdefault(procedure.get("ue"), set()).update(
            owners[run.find_message(message).key]
            for message in procedure["messages"]
            if not message["message"].endswith(DATA_PART)
        )
    assert {len(found) for found in contexts.values()} == {1}
    in_checklist = {ue_id for found in contexts.values() for ue_id in found}
    assert len(in_checklist) == len(contexts)
    # The checklist names each UE of the trace, so each identifier leads to
    # one of them.
    named = {owners[key] for key, record in run.records.items() if record.ids}
    assert named == in_checklist


@pytest.mark.parametrize("golden", WITH_REUSE, indirect=True)
def test_given_numbers_again_for_other_ues_when_correlated_then_apart(
    golden: Golden,
) -> None:
    # The same trace comes a second time, with other subscribers. The network
    # gives each TEID, GUTI and connection number of the first ones again.
    first = list(golden.run.records.values())
    records = [*first, *_give_numbers_again(first)]
    rules = read_link_rules(GOLDEN.parents[1] / "content")

    result = correlate_messages(records, rules, "cr-111111111111")

    copies: dict[str, set[bool]] = {}
    for item in result.timeline:
        if item.ue_id is not None:
            is_copy = int(item.message_key.split(".")[0]) > FRAMES_OF_A_COPY
            copies.setdefault(item.ue_id, set()).add(is_copy)
    assert golden.run.timeline is not None
    ues = {item.ue_id for item in golden.run.timeline} - {None}
    assert len(result.contexts) == 2 * len(ues)
    assert [ue_id for ue_id, found in copies.items() if len(found) > 1] == []
    assert result.quality.correlation_conflicts == 0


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


def _give_numbers_again(records: list[MessageRecord]) -> list[MessageRecord]:
    times = [record.ts for record in records]
    delay = max(times) - min(times) + 5_000_000_000
    return [
        record.model_copy(
            update={
                "frame": record.frame + FRAMES_OF_A_COPY,
                "parent_frame": record.parent_frame
                and record.parent_frame + FRAMES_OF_A_COPY,
                "ts": record.ts + delay,
                "ids": tuple(
                    item.model_copy(update={"value": f"{item.value}-again"})
                    if item.kind in UNIQUE_IDS
                    else item
                    for item in record.ids
                ),
            }
        )
        for record in records
    ]
