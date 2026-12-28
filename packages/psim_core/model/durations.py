"""Durations of the content, such as `10s`, as nanoseconds."""

import re
from typing import Final

from psim_core.model.errors import InputDataError

_DURATION: Final = re.compile(r"([0-9]+)(ms|s|m|h)")
_SECOND: Final = 1_000_000_000
_UNITS: Final = {
    "ms": _SECOND // 1000,
    "s": _SECOND,
    "m": 60 * _SECOND,
    "h": 3600 * _SECOND,
}


def parse_duration(text: str) -> int:
    """Return the nanoseconds of a duration.

    Raises:
        InputDataError: The text is not a duration.
    """
    match = _DURATION.fullmatch(text)
    if match is None:
        raise InputDataError(f"{text!r} is not a duration such as 10s")
    return int(match[1]) * _UNITS[match[2]]
