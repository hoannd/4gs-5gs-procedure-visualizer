"""The variant, the score and the end of an instance (SAD C.7.3 and C.7.5)."""

from collections.abc import Collection, Sequence
from typing import Any

import pytest

from psim_core.detection.instance_builder import UEMessages, build_instance
from psim_core.detection.signature_matcher import find_candidates
from psim_core.detection.ue_history import UEHistory
from psim_core.model import MessageRecord, ProcedureInstance, UEContext
from psim_core.model.link_rules import LinkRuleKind, LinkStrength
from psim_core.model.signature import SimpleSignature
from psim_core.model.timeline import TimelineEntry
from psim_core.test.signalling_samples import (
    SECOND,
    START,
    build_message,
    build_release,
    build_signature,
)

UE_ID = "ue-111111111111-1"
REVISION = "dt-222222222222"
ALL = ("Radio", "Core")
SEALED = {"cipher_state": "ciphered"}


def _build(
    signature: SimpleSignature,
    records: Sequence[MessageRecord],
    interfaces: Collection[str] = ALL,
    *,
    trace_start: float = -100,
    weak: Collection[int] = (),
) -> list[ProcedureInstance]:
    """Run the search and describe each result."""
    ue = _build_ue(records, interfaces, trace_start, weak)
    return _describe(signature, ue)


def _build_ue(
    records: Sequence[MessageRecord],
    interfaces: Collection[str] = ALL,
    trace_start: float = -100,
    weak: Collection[int] = (),
) -> UEMessages:
    history = UEHistory(
        records,
        START + round(trace_start * SECOND),
        max(record.ts for record in records),
    )
    return UEMessages(
        UEContext(
            ue_id=UE_ID,
            correlation_rev="cr-111111111111",
            identifiers=(),
            first_ts=records[0].ts,
            last_ts=records[-1].ts,
            interfaces=dict.fromkeys(interfaces, 1),
        ),
        history,
        {
            record.key: TimelineEntry(
                message_key=record.key,
                ue_id=UE_ID,
                link=LinkRuleKind.SHARED_VALUE,
                strength=LinkStrength.WEAK
                if record.frame in weak
                else LinkStrength.STRONG,
            )
            for record in records
        },
    )


def _describe(
    signature: SimpleSignature, ue: UEMessages, parent: str | None = None
) -> list[ProcedureInstance]:
    return [
        build_instance(f"pi-222222222222-{number}", REVISION, item, ue, parent)
        for number, item in enumerate(
            find_candidates([signature], ue.history), 1
        )
    ]


def _name(ref: str, msg_type: str, **changes: Any) -> dict[str, Any]:
    return {"ref": ref, "msg_type": msg_type} | changes


def _build_variants(**tests: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build variants from their tests, by the last part of their key."""
    return [
        {"variant": f"4g/{key[1:]}", "signature": key, "when": when}
        for key, when in tests.items()
    ]


def test_given_full_release_when_built_then_each_part_is_one() -> None:
    (instance,) = _build(build_signature(), build_release())

    assert instance.confidence.model_dump() == {
        "score": 1.0,
        "completeness": 1.0,
        "ending": 1.0,
        "classification": 1.0,
        "linking": 1.0,
    }
    assert instance.closed_by == "end"
    assert [
        (item.variant_key, item.score) for item in instance.alternatives
    ] == [("4g/3b", 0.0)]


def test_given_cut_trace_when_built_then_reason_and_lower_score() -> None:
    (instance,) = _build(build_signature(), build_release()[:4])

    assert instance.outcome == "incomplete::trace-end"
    assert instance.closed_by == "trace_end"
    assert instance.confidence.ending == 0
    assert instance.confidence.score == pytest.approx(0.8)


def test_given_absent_interface_when_built_then_score_stays() -> None:
    records = [r for r in build_release() if r.interface == "Radio"]

    (instance,) = _build(build_signature(), records, ["Radio"])

    assert instance.confidence.score == 1
    assert instance.coverage.present == ("Radio",)
    assert instance.coverage.absent == ("Core",)
    assert instance.coverage.hidden_messages == 2


def test_given_weak_links_when_built_then_linking_is_their_share() -> None:
    (instance,) = _build(build_signature(), build_release(), weak=[2])

    assert instance.confidence.linking == pytest.approx(0.8)
    assert instance.confidence.score == pytest.approx(0.98)


@pytest.mark.parametrize(
    ("end", "required", "records"),
    [
        pytest.param("core.Bye", "radio.Order", slice(4), id="end"),
        pytest.param("radio.Done", "core.Bye", slice(5), id="required"),
    ],
)
def test_given_end_on_absent_interface_when_built_then_reason_names_it(
    end: str, required: str, records: slice
) -> None:
    def name(ref: str, msg_type: str) -> dict[str, Any]:
        on_core = msg_type.startswith("core")
        return _name(ref, msg_type) | ({"interface": "Core"} if on_core else {})

    signature = build_signature(
        required=[name("need", required)],
        expected=[],
        end={"any": [name("last", end)]},
    )

    (instance,) = _build(signature, build_release()[records], ["Radio"])

    assert instance.outcome == "incomplete::interface-missing:Core"


@pytest.mark.parametrize(
    ("at", "is_found"),
    [
        pytest.param(1.3, True, id="just_after"),
        pytest.param(1.5, False, id="too_late"),
    ],
)
def test_given_expected_message_after_end_when_built_then_it_counts(
    at: float, *, is_found: bool
) -> None:
    release = build_release()
    late = release[2].model_copy(
        update={"frame": 9, "ts": START + round(at * SECOND)}
    )

    (instance,) = _build(build_signature(), [*release[:2], *release[3:], late])

    keys = [item.message_key for item in instance.message_keys]
    assert ("9.0" in keys) == is_found
    assert instance.confidence.completeness == pytest.approx(
        1 if is_found else 2 / 3, abs=1e-3
    )
    # The end of the procedure does not move.
    assert instance.t_end == release[4].ts
    assert instance.outcome == "success::normal"


def test_given_new_start_after_end_when_built_then_no_more_late_messages() -> (
    None
):
    release = build_release()
    again = build_message(8, "radio.Ask", at=0.5)
    late = release[2].model_copy(update={"frame": 9, "ts": again.ts + 1})

    first, second = _build(
        build_signature(), [*release[:2], *release[3:], again, late]
    )

    assert "9.0" not in [item.message_key for item in first.message_keys]
    assert second.outcome == "incomplete::trace-end"


def test_given_late_end_when_built_then_expected_message_after_it_stays() -> (
    None
):
    signature = build_signature(
        end={"any": [_name("order", "radio.Order", fallback=True)]},
        expected=[_name("req", "core.Request", interface="Core")],
    )
    records = [
        build_message(1, "radio.Ask"),
        build_message(2, "radio.Order", at=1),
        build_message(3, "core.Request", at=1.5),
    ]

    (instance,) = _build(signature, records)

    assert [item.message_key for item in instance.message_keys] == [
        "1.0",
        "2.0",
        "3.0",
    ]


def test_given_message_of_other_variant_when_absent_then_not_missing() -> None:
    signature = build_signature(
        expected=[
            _name("req", "core.Request", interface="Core"),
            _name("extra", "core.Extra", interface="Core"),
            _name("odd", "core.Odd", interface="Core"),
        ],
        variants=_build_variants(
            v3a=[
                {"present": "ask", "weight": 1},
                {"absent": "odd", "weight": 1},
            ],
            v3b=[
                {"any": [{"present": "extra"}, {"absent": "ask"}], "weight": 1}
            ],
        ),
    )

    (instance,) = _build(signature, build_release())

    assert instance.variant_key == "4g/3a"
    assert instance.confidence.completeness == 1


@pytest.mark.parametrize(
    ("parent", "completeness"),
    [
        pytest.param(None, 0.6667, id="alone"),
        pytest.param("pi-222222222222-9", 1, id="in-chain"),
    ],
)
def test_given_message_of_own_variant_when_in_chain_then_not_missing(
    parent: str | None, completeness: float
) -> None:
    signature = build_signature(
        expected=[
            _name("req", "core.Request", interface="Core"),
            _name("extra", "core.Extra", interface="Core"),
        ],
        variants=_build_variants(v3a=[{"present": "extra", "weight": 1}]),
    )

    (instance,) = _describe(signature, _build_ue(build_release()), parent)

    assert instance.confidence.completeness == completeness


@pytest.mark.parametrize(
    ("second", "classification"),
    [
        pytest.param([1, 0], 0.5, id="equal"),
        pytest.param([3, 1], 0.75, id="near"),
        pytest.param([1, 1], 1.0, id="half"),
        pytest.param([1, 3], 1.0, id="far"),
    ],
)
def test_given_second_variant_when_near_then_classification_is_lower(
    second: list[int], classification: float
) -> None:
    met, missed = second
    tests: list[dict[str, Any]] = [{"present": "ask", "weight": met}]
    if missed:
        tests.append({"absent": "ask", "weight": missed})
    signature = build_signature(
        variants=_build_variants(
            v3a=[{"present": "ask", "weight": 1}], v3b=tests
        )
    )

    (instance,) = _build(signature, build_release())

    assert instance.variant_key == "4g/3a"
    assert instance.confidence.classification == classification
    assert instance.alternatives[0].score == met / (met + missed)


@pytest.mark.parametrize(
    ("before", "trace_start", "interfaces", "scores"),
    [
        pytest.param([], -100, ALL, {"3a": 1, "3b": 0}, id="not_before"),
        pytest.param([-2], -100, ALL, {"3a": 0, "3b": 1}, id="before"),
        pytest.param([-9], -100, ALL, {"3a": 1, "3b": 0}, id="long_before"),
        pytest.param([0.05], -100, ALL, {"3a": 1, "3b": 0}, id="after"),
        # The trace does not answer, so neither variant has a point.
        pytest.param([], -1, ALL, {"3a": 0, "3b": 0}, id="short_trace"),
        pytest.param([-2], -3, ALL, {"3a": 0, "3b": 1}, id="short_but_there"),
        pytest.param(
            [], -100, ["Radio"], {"3a": 0, "3b": 0}, id="no_interface"
        ),
    ],
)
def test_given_message_before_start_when_tested_then_variant_fits(
    before: list[float],
    trace_start: float,
    interfaces: Collection[str],
    scores: dict[str, float],
) -> None:
    page = {"msg_type": "core.Page", "interface": "Core", "before": "5s"}
    signature = build_signature(
        variants=_build_variants(
            v3a=[{"absent": page, "weight": 1}],
            v3b=[{"present": page, "weight": 3}],
        )
    )
    pages = [build_message(90, "core.Page", at=at) for at in before]

    (instance,) = _build(
        signature,
        [*pages, *build_release()],
        interfaces,
        trace_start=trace_start,
    )

    best = max(scores.values())
    assert scores[instance.variant_key.removeprefix("4g/")] == best
    assert {
        item.variant_key.removeprefix("4g/"): item.score
        for item in instance.alternatives
    }.items() <= scores.items()
    assert instance.confidence.classification == best


def _build_note_signature(**changes: Any) -> SimpleSignature:
    """Build a release whose order carries a note, and needs it."""
    return build_signature(
        required=[
            _name("order", "radio.Order"),
            _name("note", "note.Accept", inside=["radio.Order"], after="ask"),
        ],
        expected=[],
        **changes,
    )


@pytest.mark.parametrize(
    ("carrier", "msg_type", "completeness"),
    [
        pytest.param(4, "note.Accept", 1.0, id="readable"),
        pytest.param(4, "note.Sealed", 0.75, id="ciphered_in_its_place"),
        pytest.param(1, "note.Sealed", 0.5, id="ciphered_in_another_place"),
        pytest.param(1, "note.Accept", 0.5, id="other_place"),
        pytest.param(4, "other.Sealed", 0.5, id="other_protocol"),
    ],
)
def test_given_ciphered_message_when_in_its_place_then_half_a_point(
    carrier: int, msg_type: str, completeness: float
) -> None:
    release = build_release()
    note = build_message(
        carrier,
        msg_type,
        at=(release[carrier - 1].ts - START) / SECOND,
        sub=1,
        parent_sub=0,
        **({} if msg_type == "note.Accept" else SEALED),
    )

    (instance,) = _build(
        _build_note_signature(),
        [*release[:carrier], note, *release[carrier:]],
    )

    assert instance.confidence.completeness == completeness
    is_readable = completeness == 1
    assert instance.outcome.startswith("success") == is_readable


def test_given_ciphered_message_when_scored_then_absence_proves_nothing() -> (
    None
):
    release = build_release()
    note = build_message(
        4, "note.Sealed", at=0.3, sub=1, parent_sub=0, **SEALED
    )
    signature = _build_note_signature(
        variants=_build_variants(
            v3a=[
                {"present": "ask", "weight": 1},
                {"present": "note", "weight": 3},
            ],
            v3b=[{"absent": "note", "weight": 3}],
        )
    )

    (instance,) = _build(signature, [*release[:4], note, release[4]])

    assert instance.variant_key == "4g/3a"
    assert instance.alternatives[0].score == 0


def test_given_copy_inside_other_message_when_searched_then_one_instance() -> (
    None
):
    start = {
        "any": [_name("ask", "note.Ask", inside=["radio.Ask"])],
    }
    signature = build_signature(start=start)
    real = build_message(1, "note.Ask", sub=1, parent_sub=0)
    copy = build_message(1, "note.Ask", sub=2, parent_sub=1)
    release = build_release()

    (instance,) = _build(signature, [release[0], real, copy, *release[1:]])

    assert instance.outcome == "success::normal"
    assert instance.message_keys[0].message_key == "1.1"
