from datetime import UTC, datetime

import pytest

from psim_core.publication.false_times import (
    find_times,
    shift_ntp_time,
    shift_times,
)

DAY = 24 * 3600


@pytest.mark.parametrize(
    ("text", "false"),
    [
        (
            "Dec 29, 2026 09:36:04.000000000 UTC",
            "Dec 28, 2026 09:36:04.000000000 UTC",
        ),
        ("Jan  1, 2027 00:00:00 UTC", "Dec 31, 2026 00:00:00 UTC"),
        ("Jan 10, 2027 00:00:00 UTC", "Jan  9, 2027 00:00:00 UTC"),
        (
            "Tue, 29 Dec 2026 09:30:38.479 GMT",
            "Mon, 28 Dec 2026 09:30:38.479 GMT",
        ),
        ("2026-12-29T09:30:38.449713Z", "2026-12-28T09:30:38.449713Z"),
        ("2026-12-29T16:30:38+07:00", "2026-12-28T16:30:38+07:00"),
        ("1798536638", "1798450238"),
        ("1798536638479", "1798450238479"),
    ],
)
def test_given_time_when_shifted_then_same_form_one_day_earlier(
    text: str, false: str
) -> None:
    assert shift_times(text, DAY) == false


def test_given_uuid_with_time_when_shifted_then_only_time_changes() -> None:
    # A core of the lab made it. It has the version of a random UUID.
    text = "745bf60a-036a-41f2-a825-e7ada2811fb9"
    (found,) = find_times(text)
    assert found.moment == datetime(2026, 12, 29, 9, 30, 15, tzinfo=UTC)
    assert not found.is_date

    false = shift_times(text, DAY)

    (moved,) = find_times(false)
    assert (found.moment - moved.moment).total_seconds() == DAY
    assert false[14] == "4"
    assert false[18:] == text[18:]
    assert shift_times(text.upper(), DAY) == false.upper()


@pytest.mark.parametrize(
    "text",
    [
        # A clock that nobody set, and a number that is not a time.
        "Jan  1, 1970 00:00:07 UTC",
        "123456789",
        "720",
        # A UUID whose number is no time of this century.
        "00000000-0000-4000-8000-000000000001",
        # It only looks like a date.
        "2026-13-29T09:30:38Z",
        "5000000000001",
    ],
)
def test_given_no_time_when_shifted_then_text_stays(text: str) -> None:
    assert shift_times(text, DAY) == text


def test_given_ntp_time_when_shifted_then_seconds_from_1900() -> None:
    moment = datetime(2026, 12, 29, 9, 30, 38, tzinfo=UTC)

    real, false = shift_ntp_time(moment, DAY)

    assert real.hex() == "eeddfc3e"
    assert int.from_bytes(real) - int.from_bytes(false) == DAY
