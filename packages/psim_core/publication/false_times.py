"""Absolute times in a text, and the same times at a false moment (C.9.4).

All times of a pack move by one number of seconds. So the time between two
messages stays the same, and a time with only seconds in it still agrees with
the time of its frame (ADR-PSIM-057).
"""

import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Final

_MONTHS: Final = (
    *("Jan", "Feb", "Mar", "Apr", "May", "Jun"),
    *("Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
)
_DAYS: Final = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
_MONTH: Final = f"(?P<month>{'|'.join(_MONTHS)})"
_CLOCK: Final = r"(?P<clock>[0-9]{2}:[0-9]{2}:[0-9]{2})"

# An earlier moment is a clock that nobody set, or no time at all, and a
# later one is not a time either. Such a value says nothing about the trace.
_FIRST: Final = datetime(2000, 1, 1, tzinfo=UTC)
_LAST: Final = datetime(2100, 1, 1, tzinfo=UTC)
_EPOCH: Final = datetime(1970, 1, 1, tzinfo=UTC)
# The time in a UUID counts steps of 100 ns from the calendar of 1582.
_UUID_EPOCH: Final = datetime(1582, 10, 15, tzinfo=UTC)
_UUID_STEPS: Final = 10_000_000
# The clock of NTP counts seconds from 1900, in 32 bits.
_NTP_OFFSET: Final = 2_208_988_800
_NTP_SIZE: Final = 1 << 32
_MILLISECOND_DIGITS: Final = 13


@dataclass(frozen=True, slots=True)
class FoundTime:
    """A time in a text."""

    start: int
    end: int
    moment: datetime
    # A row of digits can look like a time by chance. A date cannot.
    is_date: bool


type _Reader = Callable[[re.Match[str]], datetime]
type _Writer = Callable[[re.Match[str], datetime], str]


def _read_date(match: re.Match[str]) -> datetime:
    month = match["month"]
    number = int(month) if month.isdigit() else _MONTHS.index(month) + 1
    hour, minute, second = map(int, match["clock"].split(":"))
    return datetime(
        int(match["year"]),
        number,
        int(match["day"]),
        hour,
        minute,
        # Python has no leap second.
        min(second, 59),
        tzinfo=UTC,
    )


def _write_dissector_date(match: re.Match[str], moment: datetime) -> str:
    month = _MONTHS[moment.month - 1]
    rest = match[0][match.end("clock") - match.start() :]
    return f"{month} {moment.day:2}, {moment.year} {moment:%H:%M:%S}{rest}"


def _write_header_date(match: re.Match[str], moment: datetime) -> str:
    day, month = _DAYS[moment.weekday()], _MONTHS[moment.month - 1]
    rest = match[0][match.end("clock") - match.start() :]
    return f"{day}, {moment:%d} {month} {moment.year} {moment:%H:%M:%S}{rest}"


def _write_iso_date(match: re.Match[str], moment: datetime) -> str:
    rest = match[0][match.end("clock") - match.start() :]
    return f"{moment:%Y-%m-%d}{match['between']}{moment:%H:%M:%S}{rest}"


def _read_uuid(match: re.Match[str]) -> datetime:
    steps = int(match["high"] + match["middle"] + match["low"], 16)
    return _UUID_EPOCH + timedelta(seconds=steps // _UUID_STEPS)


def _write_uuid(match: re.Match[str], moment: datetime) -> str:
    steps = int(match["high"] + match["middle"] + match["low"], 16)
    seconds = int((moment - _UUID_EPOCH).total_seconds())
    text = f"{seconds * _UUID_STEPS + steps % _UUID_STEPS:015x}"
    written = f"{text[7:]}-{text[3:7]}-{match['version']}{text[:3]}"
    return written.upper() if match[0].isupper() else written


def _read_number(match: re.Match[str]) -> datetime:
    seconds = int(match[0])
    if len(match[0]) == _MILLISECOND_DIGITS:
        seconds //= 1000
    return _EPOCH + timedelta(seconds=seconds)


def _write_number(match: re.Match[str], moment: datetime) -> str:
    seconds = int((moment - _EPOCH).total_seconds())
    if len(match[0]) == _MILLISECOND_DIGITS:
        return f"{seconds}{match[0][-3:]}"
    return str(seconds)


_DATES: Final[tuple[tuple[re.Pattern[str], _Reader, _Writer], ...]] = (
    # The dissector: `Dec 29, 2026 09:36:04.000000000 UTC`.
    (
        re.compile(
            rf"\b{_MONTH} +(?P<day>[0-9]{{1,2}}), (?P<year>[0-9]{{4}}) {_CLOCK}"
        ),
        _read_date,
        _write_dissector_date,
    ),
    # A header of HTTP: `Tue, 29 Dec 2026 09:30:38 GMT`.
    (
        re.compile(
            rf"\b(?:{'|'.join(_DAYS)}), (?P<day>[0-9]{{2}}) {_MONTH} "
            rf"(?P<year>[0-9]{{4}}) {_CLOCK}"
        ),
        _read_date,
        _write_header_date,
    ),
    # RFC 3339, as in the bodies of the SBI. The zone stays as it is.
    (
        re.compile(
            r"(?<![0-9])(?P<year>[0-9]{4})-(?P<month>[0-9]{2})-"
            rf"(?P<day>[0-9]{{2}})(?P<between>[Tt ]){_CLOCK}"
        ),
        _read_date,
        _write_iso_date,
    ),
)
_NUMBERS: Final[tuple[tuple[re.Pattern[str], _Reader, _Writer], ...]] = (
    # Some programs put the time into a UUID, and give it the version of a
    # random one. So the version does not count.
    (
        re.compile(
            r"(?<![0-9A-Za-z])(?P<low>[0-9A-Fa-f]{8})-"
            r"(?P<middle>[0-9A-Fa-f]{4})-"
            r"(?P<version>[0-9A-Fa-f])(?P<high>[0-9A-Fa-f]{3})"
            r"(?=-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}(?![0-9A-Za-z]))"
        ),
        _read_uuid,
        _write_uuid,
    ),
    # Seconds or milliseconds from 1970.
    (
        re.compile(
            r"(?<![0-9A-Za-z.])(?:[0-9]{9,10}|[0-9]{13})(?![0-9A-Za-z])"
        ),
        _read_number,
        _write_number,
    ),
)


def shift_times(text: str, seconds: int) -> str:
    """Return the text with each time in it moved back."""
    edits = [
        (match.start(), match.end(), write(match, moment - _to_delta(seconds)))
        for match, moment, write, _ in _find(text)
    ]
    for start, end, false in sorted(edits, reverse=True):
        text = text[:start] + false + text[end:]
    return text


def find_times(text: str) -> Iterator[FoundTime]:
    """Return each time of a text."""
    for match, moment, _, is_date in _find(text):
        yield FoundTime(match.start(), match.end(), moment, is_date)


def shift_ntp_time(moment: datetime, seconds: int) -> tuple[bytes, bytes]:
    """Return the four bytes of a time in NTP, the real ones and the false."""
    real = int((moment - _EPOCH).total_seconds()) + _NTP_OFFSET
    return (
        (real % _NTP_SIZE).to_bytes(4),
        ((real - seconds) % _NTP_SIZE).to_bytes(4),
    )


def _find(
    text: str,
) -> Iterator[tuple[re.Match[str], datetime, _Writer, bool]]:
    for forms, is_date in ((_DATES, True), (_NUMBERS, False)):
        for pattern, read, write in forms:
            for match in pattern.finditer(text):
                try:
                    moment = read(match)
                except ValueError, OverflowError:
                    # Such as month 13: it only looks like a date.
                    continue
                if _FIRST <= moment < _LAST:
                    yield match, moment, write, is_date


def _to_delta(seconds: int) -> timedelta:
    return timedelta(seconds=seconds)
