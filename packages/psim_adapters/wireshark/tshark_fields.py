"""Read fields of all frames with `tshark -T fields` (SAD C.4.3)."""

from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Final

from psim_adapters.wireshark.programs import open_program
from psim_core.model.errors import ToolError

# A value can hold a comma or a semicolon, but not this control character.
_AGGREGATOR: Final = "\x1f"
_SEPARATOR: Final = "\t"

# Values by field. A field without a value is absent.
type FieldRow = dict[str, tuple[str, ...]]


def build_reading_command(trace: Path, options: Sequence[str]) -> list[str]:
    """Return the part of the command that all calls of tshark share.

    `-n` keeps names out of the result, and `-2` lets tshark see the whole
    trace before it writes, as sharkd does.
    """
    return ["tshark", "-n", "-2", "-r", str(trace.resolve()), *options]


def read_field_rows(
    trace: Path,
    fields: Sequence[str],
    options: Sequence[str] = (),
    *,
    profile: Mapping[str, bytes] | None = None,
) -> Iterator[FieldRow]:
    """Return one row for each frame, in the order of the trace.

    Args:
        trace: The file to read.
        fields: Names of the fields, each once.
        options: More options of tshark.
        profile: Files of the profile `psim`, for the option `-C psim`.

    Raises:
        ToolError: tshark failed, or it does not know a field.
    """
    command = build_reading_command(trace, options)
    command += ["-T", "fields", "-E", "occurrence=a"]
    command += ["-E", "separator=/t", "-E", f"aggregator={_AGGREGATOR}"]
    for field in fields:
        command += ["-e", field]
    with open_program(command, profile=profile) as lines:
        for line in lines:
            yield parse_field_row(line, fields)


def parse_field_row(line: str, fields: Sequence[str]) -> FieldRow:
    """Read one line of tshark.

    Raises:
        ToolError: The line has another number of fields.
    """
    values = line.removesuffix("\n").split(_SEPARATOR)
    if len(values) != len(fields):
        raise ToolError("a line of tshark has a wrong number of fields")
    return {
        field: tuple(value.split(_AGGREGATOR))
        for field, value in zip(fields, values, strict=True)
        if value
    }
