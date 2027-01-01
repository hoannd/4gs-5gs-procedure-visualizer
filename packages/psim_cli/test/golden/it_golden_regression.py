"""Compare the pipeline with the expected results of the golden traces."""

import os
import re
import warnings
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from psim_adapters.filesystem.filesystem_spec_entries_adapter import (
    FilesystemSpecEntriesAdapter,
)
from psim_adapters.input_files import read_input_file, read_link_rules
from psim_adapters.wireshark.pcapng_reader import read_frames
from psim_cli.test.golden.golden_evidence import (
    build_evidence,
    list_level,
    read_expected_evidence,
    split_scores,
    write_expected_evidence,
)
from psim_cli.test.golden.golden_run import (
    CIPHERED_NOTE,
    CONTENT_REV,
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
from psim_cli.test.golden.golden_spec_ies import list_missing_ies
from psim_core.binding.trial_binding import TrialBinding, TrialStep
from psim_core.correlation.ue_correlation import correlate_messages
from psim_core.decoding.message_ends import UE_NODE
from psim_core.decoding.spec_matcher import SpecMatcher
from psim_core.model import MessageDetail, MessageRecord, ProcedureInstance
from psim_core.model.artifact_paths import get_published_pack_directory
from psim_core.model.catalog import UEIdentifier
from psim_core.model.identifiers import compute_trace_id
from psim_core.model.message_record import MessageIdentifier
from psim_core.model.nas_notes import CipheredReason
from psim_core.model.privacy_rules import (
    PRIVACY_RULES_FILE,
    PrivacyRules,
    ValueKind,
)
from psim_core.model.scenario import BuiltVariant, MessageStep
from psim_core.model.vocabulary import CipherState, InputKind
from psim_core.publication.leak_scanner import LeakScanner
from psim_core.publication.real_values import list_ue_values

pytestmark = pytest.mark.integration

# Each trace runs the nine stages. Those of the first tuple have one case, and
# their levels 5 and 6 are for its variant.
ONE_CASE = (
    "lab/4g/1a",
    "lab/4g/2a",
    "lab/4g/3a",
    "lab/4g/4a",
    "lab/4g/5a",
    "lab/4g/6a",
    "lab/4g/8a",
    "lab/4g/9a",
    "lab/4g/10a",
    "lab/5g/1a",
    "lab/5g/1b",
    "lab/5g/2a",
    "lab/5g/3a",
    "lab/5g/4a",
    "lab/5g/5a",
    "lab/5g/6a",
    "lab/5g/8a",
    "lab/5g/9a",
    "lab/5g/10a",
    "lab/5g/11a",
)
# The levels 5 and 6 of these traces are for each of their procedures.
LONG_TRACES = (
    "long/4g/one-ue",
    "long/4g/three-ues",
    "long/5g/one-ue",
    "long/5g/three-ues",
    "long/5g/sbi-tls",
)
# Secrets of the TLS connections of a trace, in its directory.
KEY_LOG = "keys/sslkeylog.txt"
# The network ciphers the NAS messages, and the pipeline has no key.
WITH_CIPHERED_NAS = ("long/4g/nas-ciphered", "long/5g/nas-ciphered")
UNKNOWN_NAME = "unknown"
# A checklist names both parts of a message in two frames.
DATA_PART = "(DATA)"
# The checklist names the screen only when the variant has several.
MAIN = "main/"
CIPHERED_TYPE = "nas.ciphered"
WITHOUT_ENTRY = {CIPHERED_TYPE, "ngap.InformationElement"}
LEVEL_3 = "ue_contexts"
LEVEL_4 = "instances"
LEVEL_5 = "bindings"
LEVELS_5_AND_6 = (LEVEL_5, "pack")
SCORE_TOLERANCE = 0.01
# How the IMSIs and the IMEIs of all test SIMs and test phones start.
LAB_NUMBERS = ("00101000000", "353490069873", "437081612581")


class Golden(NamedTuple):
    run: GoldenRun
    expected: Path


# These name a subscriber, or are unique for all time (RFC 6733, 8.8).
UNIQUE_IDS = {
    "imsi",
    "subscription_id",
    "msisdn",
    "mei",
    "imeisv",
    "diameter_session_id",
    "supi",
    "supi_or_suci",
    "suci",
    "suci_msin",
    "pei",
}
# The address of a notification can have a SUPI in it.
SUPI_PART = re.compile(r"imsi-[0-9]+")
FRAMES_OF_A_COPY = 1_000_000
NAS_PREFIX = "nas"
needs_null_algorithm = pytest.mark.parametrize(
    "golden",
    [*ONE_CASE, *LONG_TRACES],
    indirect=True,
)
needs_ciphered_nas = pytest.mark.parametrize(
    "golden", WITH_CIPHERED_NAS, indirect=True
)
# After 5g/11a, the UE of the lab starts its PDU session again (5g/1b). So case
# 1 comes back, and S6 takes the trace for a long one (ADR-PSIM-086).
WITH_ONE_CASE = [name for name in ONE_CASE if name != "lab/5g/11a"]
# In the 4G trace with ciphered NAS and in the one with TLS, no case comes back.
# So S6 can't see that these traces are long (ADR-PSIM-048, section 4).
needs_clear_kind = pytest.mark.parametrize(
    "golden",
    [
        *WITH_ONE_CASE,
        *(name for name in LONG_TRACES if name != "long/5g/sbi-tls"),
        "long/5g/nas-ciphered",
    ],
    indirect=True,
)
needs_content = pytest.mark.parametrize("golden", ONE_CASE, indirect=True)
needs_one_case = pytest.mark.parametrize("golden", WITH_ONE_CASE, indirect=True)


@pytest.fixture(
    scope="module",
    # The traces that take longest come first, so that no process has to wait
    # for one of them at the end.
    params=[
        *LONG_TRACES,
        *WITH_CIPHERED_NAS,
        *ONE_CASE,
    ],
)
def golden(
    request: pytest.FixtureRequest,
    tmp_path_factory: pytest.TempPathFactory,
    content: Path,
) -> Iterator[Golden]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-golden`")
    directory = GOLDEN / request.param
    key_log = directory / KEY_LOG
    for run in run_pipeline(
        directory,
        tmp_path_factory.mktemp("data"),
        server_url,
        last_level=6,
        content=content,
        key_log=key_log if key_log.exists() else None,
    ):
        expected = directory / "expected"
        if request.config.getoption("--update"):
            write_expected(run, expected)
            write_expected_evidence(run, expected)
        yield Golden(run, expected)


@pytest.fixture
def evidence(golden: Golden) -> Evidence:
    (evidence,) = golden.run.evidence
    return evidence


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


def test_given_golden_trace_when_decoded_in_full_then_each_mandatory_ie_found(
    golden: Golden,
) -> None:
    entries = FilesystemSpecEntriesAdapter(GOLDEN.parents[1] / "content")
    matcher = SpecMatcher(entries)
    missing = {}
    for key, detail in golden.run.details.items():
        entry = matcher.find_entry(detail)
        if entry is None:
            # Nobody can read a ciphered message, and one container of NGAP
            # has no name in the trace.
            assert detail.summary.msg_type in WITHOUT_ENTRY
        elif paths := list(list_missing_ies(detail.tree, entry.ies)):
            missing[key, entry.spec_key] = paths

    assert missing == {}


def test_given_golden_trace_when_correlated_then_level_3_is_equal(
    golden: Golden,
) -> None:
    actual = build_evidence(golden.run)
    expected = read_expected_evidence(golden.expected)

    assert actual[LEVEL_3] == expected[LEVEL_3]


def test_given_golden_trace_when_detected_then_level_4_is_equal(
    golden: Golden,
) -> None:
    actual, scores = split_scores(build_evidence(golden.run))
    expected, expected_scores = split_scores(
        read_expected_evidence(golden.expected)
    )

    assert actual[LEVEL_4] == expected[LEVEL_4]
    assert scores == pytest.approx(expected_scores, abs=SCORE_TOLERANCE)


@needs_clear_kind
def test_given_golden_trace_when_detected_then_input_kind_of_its_directory(
    golden: Golden,
) -> None:
    kinds = {"lab": InputKind.ONE_CASE, "long": InputKind.LONG_TRACE}
    directory = golden.expected.parent.relative_to(GOLDEN).parts[0]

    assert golden.run.overview.input_kind is kinds[directory]


@needs_one_case
def test_given_one_case_when_detected_then_its_own_variant_is_proposed(
    golden: Golden,
) -> None:
    # The trace also has the procedures that bring the UE to the case.
    proposed = golden.run.overview.proposed

    assert proposed is not None
    assert proposed.variant_key == golden.run.checklist["procedure"]["variant"]


@pytest.mark.parametrize("level", LEVELS_5_AND_6)
def test_given_golden_trace_when_published_then_levels_5_and_6_are_equal(
    golden: Golden, level: str
) -> None:
    actual = list_level(build_evidence(golden.run), level)
    expected = list_level(read_expected_evidence(golden.expected), level)

    assert actual
    assert actual == expected


def test_given_every_message_when_indexed_then_type_and_ends_are_known(
    golden: Golden,
) -> None:
    unknown = [
        record.key
        for record in golden.run.records.values()
        if UNKNOWN_NAME in record.msg_type.split(".")
        or None in {record.src_node, record.dst_node, record.interface}
    ]

    assert golden.run.records
    assert unknown == []


@needs_null_algorithm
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


@needs_ciphered_nas
def test_given_no_key_when_indexed_then_each_ciphered_nas_has_reason(
    golden: Golden,
) -> None:
    run = golden.run
    ciphered = {
        key: record
        for key, record in run.records.items()
        if record.cipher_state is CipherState.CIPHERED
    }

    assert ciphered.keys() == {
        key
        for key, record in run.records.items()
        if record.msg_type == CIPHERED_TYPE
    }
    assert all(record.cipher_reason for record in ciphered.values())
    for key in ciphered.keys() & run.details.keys():
        assert run.details[key].cipher_note == ciphered[key].cipher_reason
    (context,) = run.decode_report.nas
    reasons = [record.cipher_reason for record in ciphered.values()]
    assert context.deciphered == 0
    assert context.ciphered_reasons == {
        CipheredReason.NO_KEY: reasons.count(CipheredReason.NO_KEY)
    }


@needs_ciphered_nas
def test_given_no_key_when_indexed_then_no_nas_has_a_wrong_type(
    golden: Golden,
) -> None:
    run = golden.run
    named: dict[int, list[str]] = {}
    for message in run.list_messages():
        time = run.frame_times[message["frame"]]
        named.setdefault(time, []).append(message["message"])

    readable = [
        record
        for record in run.records.values()
        if record.protocol.startswith(NAS_PREFIX)
        and UE_NODE in {record.src_node, record.dst_node}
        and record.cipher_state is not CipherState.CIPHERED
    ]

    assert readable
    # The person read each message of the UE, with the key if necessary.
    for record in readable:
        assert record.msg_name is not None
        assert any(
            record.msg_name in name
            for name in named[record.ts]
            if not name.endswith(CIPHERED_NOTE)
        ), record.key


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
        if message["message"].endswith(DATA_PART):
            # The frame has only the body of a message that started before.
            assert run.find_records(message["frame"]) == []
            continue
        found = run.find_messages(message)
        assert found
        for record in found:
            names = list_field_names(run.details[record.key].model_dump())
            assert message["fields"].keys() <= names


def test_given_checklist_when_correlated_then_one_context_for_each_ue(
    golden: Golden,
) -> None:
    run = golden.run
    owners = {item.message_key: item.ue_id for item in run.timeline}

    assert owners.keys() == run.records.keys()
    # The contexts that each message can have, by the UE of the checklist. A
    # trace with one UE gives it no name.
    choices: dict[str | None, list[set[str | None]]] = {}
    for procedure in run.list_procedures():
        choices.setdefault(procedure.get("ue"), []).extend(
            {owners[record.key] for record in run.find_messages(message)}
            for message in procedure["messages"]
            if not message["message"].endswith(DATA_PART)
        )
    contexts = {ue: set.intersection(*found) for ue, found in choices.items()}
    assert {len(found) for found in contexts.values()} == {1}
    in_checklist = {ue_id for found in contexts.values() for ue_id in found}
    assert len(in_checklist) == len(contexts)
    # The checklist names each UE of the trace, so each identifier leads to
    # one of them.
    named = {owners[key] for key, record in run.records.items() if record.ids}
    assert named == in_checklist


# Only with NAS that S3 opens. The network gives a temporary identity in a
# ciphered message, so S5 can't see that it goes to another UE.
@needs_null_algorithm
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
    variant = run.checklist["procedure"]["variant"]

    bindings = {
        item.step.removeprefix(f"{variant}/").removeprefix(MAIN): item
        for item in evidence.bindings.bindings
    }

    assert {
        step: list(item.message_keys)
        for step, item in bindings.items()
        if item.message_keys
    } == expected
    # The other message steps are on the radio, which has no capture, or the
    # network did not need them, such as a new authentication in 4g/4a.
    others = {item.reason for s, item in bindings.items() if s not in expected}
    assert "not_observable:Uu" in others
    assert others <= {"not_observable:Uu", "not_found"}


# Not the 5G trace with ciphered NAS. Its first frame after the registration has
# two ciphered messages, and S7 gives neither to a step. Nobody can see its
# deregistration without the key. `it_ciphered_binding.py` has its other steps.
@pytest.mark.parametrize(
    "golden", [*LONG_TRACES, "long/4g/nas-ciphered"], indirect=True
)
def test_given_long_trace_when_bound_then_each_procedure_of_the_person(
    golden: Golden,
) -> None:
    run = golden.run
    left = list(run.evidence)

    for procedure in run.list_procedures():
        same = [item for item in left if _is_procedure(run, item, procedure)]
        assert len(same) == 1, (procedure["variant"], procedure.get("ue"))
        left.remove(same[0])
    # The person named each procedure of the trace.
    assert [item.pack.variant for item in left] == []


def _is_procedure(
    run: GoldenRun, evidence: Evidence, procedure: Mapping[str, Any]
) -> bool:
    """Tell whether each step has the messages that the person named."""
    variant = procedure["variant"]
    if evidence.pack.variant != variant:
        return False
    steps: dict[str, list[set[str]]] = {}
    for message in procedure["messages"]:
        if not message["message"].endswith(DATA_PART):
            # With several UEs, one frame can have the message of each.
            keys = {record.key for record in run.find_messages(message)}
            steps.setdefault(message["step"], []).append(keys)
    bound = {
        item.step.removeprefix(f"{variant}/").removeprefix(MAIN): set(
            item.message_keys
        )
        for item in evidence.bindings.bindings
        if item.message_keys
    }
    if "ue" in procedure:
        # Of a trace with several UEs, the person read only the messages
        # between the RAN and the core.
        named = {
            run.records[key].interface
            for choices in steps.values()
            for keys in choices
            for key in keys
        }
        bound = {
            step: keys
            for step, keys in bound.items()
            if {run.records[key].interface for key in keys} <= named
        }
    return bound.keys() == steps.keys() and all(
        len(bound[step]) == len(choices)
        and all(bound[step] & keys for keys in choices)
        for step, choices in steps.items()
    )


@needs_content
def test_given_content_when_bound_to_its_own_trace_then_trial_passes(
    golden: Golden, evidence: Evidence
) -> None:
    """Gate of table G3-6. `--update` cannot change its answer."""
    run = golden.run
    variant = run.checklist["procedure"]["variant"]
    named = _map_checklist(run)
    instance = _get_instance(run, evidence)
    signed = {item.message_key for item in instance.message_keys}
    optional = _list_optional_steps(run, variant)

    trial = TrialBinding.from_steps(
        TrialStep(
            name=name,
            state=item.state,
            method=item.method,
            reason=item.reason,
            is_optional=name in optional,
            is_named=name in named,
            is_anchor=not signed.isdisjoint(named.get(name, ())),
        )
        for item in evidence.bindings.bindings
        for name in [item.step.removeprefix(f"{variant}/").removeprefix(MAIN)]
    )

    assert trial.is_passed, [(s.name, s.reason) for s in trial.missing]


@needs_content
def test_given_lab_trace_when_published_then_default_pack_of_its_variant(
    golden: Golden, evidence: Evidence
) -> None:
    instance = _get_instance(golden.run, evidence)

    assert instance.outcome == evidence.pack.outcome == "success::normal"
    assert evidence.pack.trace_class == "lab"
    assert evidence.pack.counts.CIPHERED == 0
    published = evidence.index.variants[evidence.pack.variant]
    assert published.default == evidence.pack.pack_id


@needs_content
def test_given_lab_trace_when_published_then_no_file_names_its_sim(
    golden: Golden, evidence: Evidence
) -> None:
    run = golden.run
    scanner = _build_scanner(run)
    # The same scan finds the SIM in the messages before the filter. Only the
    # messages of an S1 Release never name their UE.
    assert any(map(scanner.scan, run.details.values())) is (
        evidence.pack.variant != "4g/3a"
    )

    files = [path for path in run.publish.rglob("*") if path.is_file()]
    pack = run.publish.parent / get_published_pack_directory(
        evidence.pack.pack_id
    )
    messages = [
        MessageDetail.from_json(path.read_bytes())
        for path in (pack / "messages").iterdir()
    ]

    assert evidence.pack.privacy_profile == "pseudonymized"
    assert len(files) > len(messages) > 0
    assert [
        path.relative_to(run.publish)
        for path in files
        if scanner.scan_text(path.read_text(encoding="utf-8"))
    ] == []
    assert [leak for item in messages for leak in scanner.scan(item)] == []
    assert [item.key for item in messages if _has_lab_number(item)] == []


def test_given_golden_trace_when_all_stages_run_then_log_names_no_sim(
    golden: Golden,
) -> None:
    lines = golden.run.log.splitlines()
    scanner = _build_scanner(golden.run)

    assert "psim correlate" in lines
    # `psim probe` shows the nodes to the person who makes the Topology Map.
    assert [
        (line, kinds)
        for line in lines
        if (kinds := set(scanner.scan_text(line)) - {ValueKind.NODE_ADDRESS})
    ] == []


def _build_scanner(run: GoldenRun) -> LeakScanner:
    """Look for each identifier of a UE that S4 read in the trace."""
    rules = read_input_file(
        GOLDEN.parents[1] / "content" / PRIVACY_RULES_FILE, PrivacyRules
    )
    return LeakScanner(
        list_ue_values(
            (
                UEIdentifier(
                    kind=item.kind,
                    value=item.value,
                    valid_from=0,
                    valid_to=0,
                    evidence_key=record.key,
                )
                for record in run.records.values()
                for item in record.ids
            ),
            rules,
        )
    )


def _has_lab_number(detail: MessageDetail) -> bool:
    """Look for the numbers of the lab without the code of the filter."""
    text = detail.to_json()
    for data in (text, *(source.data for source in detail.sources)):
        plain = data.hex()
        swapped = "".join(
            plain[i + 1] + plain[i] for i in range(0, len(plain), 2)
        )
        for number in LAB_NUMBERS:
            if number.encode() in data or number in plain or number in swapped:
                return True
    return False


def _map_checklist(run: GoldenRun) -> dict[str, list[str]]:
    """Return the message keys of each step that the person confirmed."""
    steps: dict[str, list[str]] = {}
    for message in run.list_messages():
        if not message["message"].endswith(DATA_PART):
            key = run.find_message(message).key
            steps.setdefault(message["step"], []).append(key)
    return steps


def _get_instance(run: GoldenRun, evidence: Evidence) -> ProcedureInstance:
    (instance,) = (
        item
        for item in run.instances or ()
        if item.instance_id == evidence.instance_id
    )
    return instance


def _list_optional_steps(run: GoldenRun, variant: str) -> set[str]:
    path = run.publish / "scenario" / CONTENT_REV / f"{variant}.json"
    return {
        f"{screen.key}/{step.id}".removeprefix(MAIN)
        for screen in BuiltVariant.from_json(path.read_bytes()).screens
        for step in screen.steps
        if isinstance(step, MessageStep) and step.optional
    }


def _rename(identifier: MessageIdentifier) -> str:
    """Return the value for another subscriber, or the same number again."""
    if identifier.kind in UNIQUE_IDS:
        return f"{identifier.value}-again"
    return SUPI_PART.sub(r"\g<0>-again", identifier.value)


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
                    item.model_copy(update={"value": _rename(item)})
                    for item in record.ids
                ),
            }
        )
        for record in records
    ]
