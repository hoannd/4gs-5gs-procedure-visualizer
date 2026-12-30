"""The Index pass: read the fields of each PDU with tshark (SAD C.4.3)."""

import marshal
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryFile
from typing import IO, Final

from psim_adapters.wireshark.listed_frames import NUMBER_FIELD
from psim_adapters.wireshark.pdml_reader import read_trees
from psim_adapters.wireshark.pdu_carriers import (
    CONNECTION_FIELD,
    PORT_FIELDS,
)
from psim_adapters.wireshark.programs import PROFILE_NAME
from psim_adapters.wireshark.simple_frames import (
    has_layer,
    list_fields,
    read_simple_frame,
)
from psim_adapters.wireshark.tshark_fields import FieldRow, read_field_rows
from psim_core.decoding.dissection_tree import split_frame
from psim_core.decoding.raw_pdu import FieldRequest, RawPDU, build_raw_pdu
from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.errors import ToolError
from psim_core.model.frame_lists import FrameLists
from psim_core.model.nas_notes import NO_NOTES, FrameNotes

_TRANSPORTS: Final = ("sctp", "tcp", "udp")
_OPTIONS: Final = ("-C", PROFILE_NAME)

# Bytes for the length of a row in the temporary file.
_SIZE_LENGTH: Final = 4


@dataclass(slots=True)
class RowSummary:
    """What the first pass tells about the frames."""

    frame_count: int = 0
    # The frames that need their tree.
    unclear: set[int] = field(default_factory=set)
    # The second pass does not dissect these transports.
    unused: list[str] = field(default_factory=lambda: list(_TRANSPORTS))
    # The first frame of each TCP connection, by the number of tshark.
    connections: dict[str, int] = field(default_factory=dict)
    # Whether a frame has a transport inside another one.
    has_tunnel: bool = False


class TsharkPDUReader:
    """Read a derived trace once, or twice if a frame needs its tree."""

    def __init__(
        self,
        rules: DissectionRules,
        frame_lists: FrameLists,
        profile: Mapping[str, bytes],
        find_notes: Callable[[int], FrameNotes] = lambda _: NO_NOTES,
    ) -> None:
        """Take the rules, and what belongs to one manifest.

        Args:
            rules: The protocols that have PDUs.
            frame_lists: The rules to divide the values of a frame.
            profile: The files of the profile.
            find_notes: Returns the notes of S3 about a frame of the trace.
        """
        self._rules = rules
        self._frame_lists = frame_lists
        self._profile = profile
        self._find_notes = find_notes

    def read(
        self, trace: Path, request: FieldRequest, directory: Path
    ) -> Iterator[RawPDU]:
        """Return the PDUs in the order of their message keys.

        Args:
            trace: The derived trace.
            request: The fields that the PDUs need.
            directory: Where a temporary file of the size of the trace fits.

        Raises:
            ToolError: tshark failed, or it does not know a field.
        """
        # The rows wait in a file, because the second pass can only start
        # when the first one has found all frames for it.
        with TemporaryFile(dir=directory) as rows:
            summary = self.write_rows(trace, request, rows)
            rows.seek(0)
            yield from self.read_pdus(trace, request, rows, summary)

    def write_rows(
        self, trace: Path, request: FieldRequest, target: IO[bytes]
    ) -> RowSummary:
        """Run the first pass, and keep the rows of the frames with a PDU.

        Raises:
            ToolError: tshark failed, or it does not know a field.
        """
        fields = list_fields(self._rules, request, self._frame_lists)
        summary = RowSummary()
        for row in read_field_rows(
            trace, fields, _OPTIONS, profile=self._profile
        ):
            summary.frame_count += 1
            number = int(row[NUMBER_FIELD][0])
            if CONNECTION_FIELD in row:
                for connection in row[CONNECTION_FIELD]:
                    summary.connections.setdefault(connection, number)
            summary.has_tunnel |= sum(name in row for name in PORT_FIELDS) > 1
            pdus = self._read_simple(row, request)
            if pdus == ():
                continue
            if pdus is None:
                summary.unclear.add(number)
                summary.unused = [
                    name for name in summary.unused if not has_layer(row, name)
                ]
            _write_row(target, row)
        return summary

    def read_pdus(
        self,
        trace: Path,
        request: FieldRequest,
        rows: IO[bytes],
        summary: RowSummary,
    ) -> Iterator[RawPDU]:
        """Return the PDUs of the rows, with the second pass if necessary.

        Raises:
            ToolError: tshark failed.
        """
        trees = (
            read_trees(
                trace,
                summary.unclear,
                self._profile,
                [
                    *_OPTIONS,
                    *(f"--disable-protocol={name}" for name in summary.unused),
                ],
            )
            if summary.unclear
            else iter(())
        )
        for row in _read_rows(rows):
            pdus = self._read_simple(row, request)
            if pdus is None:
                number, layers = next(trees, (0, ()))
                if row[NUMBER_FIELD] != (str(number),):
                    raise ToolError("tshark lost a frame")
                pdus = tuple(
                    build_raw_pdu(number, pdu, request)
                    for pdu in split_frame(
                        layers, self._rules, self._find_notes(number)
                    )
                )
            yield from pdus
        # Read to the end, so that a late failure of tshark is seen.
        for _ in trees:
            pass

    def _read_simple(
        self, row: FieldRow, request: FieldRequest
    ) -> tuple[RawPDU, ...] | None:
        return read_simple_frame(
            row,
            self._rules,
            request,
            self._frame_lists,
            self._find_notes(int(row[NUMBER_FIELD][0])),
        )


def _write_row(file: IO[bytes], row: FieldRow) -> None:
    # marshal is some times faster than JSON. The file never leaves this
    # process, so a change of the format has no effect.
    data = marshal.dumps(row)
    file.write(len(data).to_bytes(_SIZE_LENGTH))
    file.write(data)


def _read_rows(file: IO[bytes]) -> Iterator[FieldRow]:
    while size := file.read(_SIZE_LENGTH):
        # Only this process wrote the file.
        yield marshal.loads(file.read(int.from_bytes(size)))  # noqa: S302
