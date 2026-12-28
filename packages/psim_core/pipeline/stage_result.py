"""Answer of a stage to the program that started it."""

from typing import NamedTuple


class StageResult(NamedTuple):
    """Identifier of a result, and whether an older run already made it."""

    identifier: str
    was_cached: bool
