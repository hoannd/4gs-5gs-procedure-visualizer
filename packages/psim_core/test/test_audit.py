from datetime import timedelta, timezone
from typing import Any

import pytest
from pydantic import ValidationError

from psim_core.model.audit import AuditAnchor, AuditEntry, AuditEvent
from psim_core.test.audit_samples import ENTRY, NOW, build_entry


def test_given_first_event_when_sealed_then_hash_of_the_adr() -> None:
    event = AuditEvent.seal(ENTRY, None)

    # ADR-PSIM-026 has this value. A change here breaks every old log.
    assert (event.seq, event.prev_hash) == (1, None)
    assert event.hash == (
        "e6322cb7f2fc4b13d9aa4490ac75beccec43b2559c2a6831a110b895fdc6694c"
    )


def test_given_last_event_when_next_sealed_then_linked() -> None:
    first = AuditEvent.seal(ENTRY, None)

    second = AuditEvent.seal(ENTRY, AuditAnchor(seq=1, hash=first.hash))

    assert (second.seq, second.prev_hash) == (2, first.hash)
    assert second.hash != first.hash


def test_given_other_time_zone_when_sealed_then_same_hash() -> None:
    bangkok = NOW.astimezone(timezone(timedelta(hours=7)))

    assert AuditEvent.seal(build_entry(at=bangkok), None) == AuditEvent.seal(
        ENTRY, None
    )


def test_given_empty_field_when_sealed_then_absent_from_the_content() -> None:
    content = build_entry(reason=None).build_content()

    assert "reason" not in content
    assert content["details"] == {"files": 2, "lab": True}


@pytest.mark.parametrize(
    "change",
    [
        {"reason": "IMSI 001010000000001"},
        {"reason": "x" * 501},
        {"reason": ""},
        {"action": "Upload trace"},
        {"at": NOW.replace(tzinfo=None)},
        {"details": {"value": 1.5}},
        {"details": {"value": ["x"]}},
    ],
)
def test_given_wrong_field_when_built_then_refused(
    change: dict[str, Any],
) -> None:
    with pytest.raises(ValidationError):
        AuditEntry(**(dict(ENTRY) | change))
