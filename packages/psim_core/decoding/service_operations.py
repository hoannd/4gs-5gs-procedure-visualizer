"""Find the service operation of a request from its method and path (C.5.4)."""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Final
from urllib.parse import unquote

from psim_core.model.protocol_adapter import ServiceOperation

_VERSION: Final = re.compile(r"v[0-9]+")


@dataclass(frozen=True, slots=True)
class OperationMatch:
    """A line of the table that fits a request."""

    operation: ServiceOperation
    # The version in the request. The table fits every version.
    api_version: str
    parameters: Mapping[str, str]


class ServiceOperationTable:
    """The lines of `message.operations` of one adapter."""

    def __init__(self, operations: Iterable[ServiceOperation]) -> None:
        """Take the lines. The first line that fits a request counts."""
        self._lines = [
            (operation, _split_path(operation.path)) for operation in operations
        ]
        self._services = {segments[0] for _, segments in self._lines}

    def find(self, method: str, path: str) -> OperationMatch | None:
        """Return the operation, or None when no line fits.

        A path can have a prefix of the installation before the name of the
        service, so the search starts at the first name that the table has.
        """
        segments = _split_path(path.partition("?")[0])
        while segments and segments[0] not in self._services:
            segments = segments[1:]
        for operation, template in self._lines:
            if operation.method != method:
                continue
            parameters = _match_segments(template, segments)
            if parameters is not None:
                version = next(filter(_VERSION.fullmatch, segments), "")
                return OperationMatch(operation, version, parameters)
        return None


def _split_path(path: str) -> list[str]:
    return path.strip("/").split("/")


def _match_segments(
    template: list[str], segments: list[str]
) -> dict[str, str] | None:
    if len(template) != len(segments):
        return None
    parameters = {}
    for expected, actual in zip(template, segments, strict=True):
        if expected.startswith("{"):
            parameters[expected.strip("{}")] = unquote(actual)
        elif expected != actual and not (
            _VERSION.fullmatch(expected) and _VERSION.fullmatch(actual)
        ):
            return None
    return parameters
