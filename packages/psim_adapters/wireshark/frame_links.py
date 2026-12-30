"""Correct the frame numbers that sharkd gives for a cut trace (C.4.6).

A label can name another frame, such as `[Response In: 6]`. sharkd counts
the frames of the file that it has loaded.
"""

import re
from collections.abc import Sequence
from typing import Any, Final

_FRAME_LAYER: Final = "frame"
_NUMBER_FIELD: Final = "frame.number"
# sharkd adds this key to a field whose value is a frame number.
_LINK: Final = "fnum"
_HEAD: Final = re.compile(r"(?<=^Frame )[0-9]+")
_VALUE: Final = re.compile(r"(?<=: )[0-9]+")
_FILTER_VALUE: Final = re.compile(r"(?<= == )[0-9]+$")
# The parts of a message, such as `(2000 bytes): #5(1000), #6(1000)`.
_PART: Final = re.compile(r"(?<=#)[0-9]+(?=\()")


def restore_numbers(
    items: Sequence[dict[str, Any]], numbers: Sequence[int]
) -> None:
    """Change the nodes of an answer in place.

    Args:
        items: The nodes, with the keys of table C4-3.
        numbers: The number in the trace of each frame of the file.
    """

    def restore(match: re.Match[str]) -> str:
        return str(numbers[int(match[0]) - 1])

    def replace(
        item: dict[str, Any], key: str, pattern: re.Pattern[str]
    ) -> None:
        if key in item:
            item[key] = pattern.sub(restore, item[key], count=1)

    for item in items:
        children = item.get("n", ())
        if item["fn"] == _FRAME_LAYER:
            replace(item, "l", _HEAD)
        elif _LINK in item or item["fn"] == _NUMBER_FIELD:
            replace(item, "l", _VALUE)
            replace(item, "f", _FILTER_VALUE)
        elif any(_LINK in child for child in children):
            item["l"] = _PART.sub(restore, item["l"])
        restore_numbers(children, numbers)
