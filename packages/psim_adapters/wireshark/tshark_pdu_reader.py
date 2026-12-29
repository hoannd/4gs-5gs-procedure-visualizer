"""The Index pass: read the fields of each PDU with tshark (SAD C.4.3)."""

import marshal
from collections.abc import Iterator, Mapping
from pathlib import Path
from tempfile import TemporaryFile
from typing import IO, Final

from psim_adapters.wireshark.listed_frames import NUMBER_FIELD
from psim_adapters.wireshark.pdml_reader import read_trees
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

_TRANSPORTS: Final = ("sctp", "tcp", "udp")

# Bytes for the length of a row in the temporary file.
_SIZE_LENGTH: Final = 4


class TsharkPDUReader:
    """Read a derived trace once, or twice if a frame needs its tree."""

    def __init__(
        self,
        rules: DissectionRules,
        frame_lists: FrameLists,
        profile: Mapping[str, bytes],
    ) -> None:
        """Take the rules, and the files of the profile for one manifest."""
        self._rules = rules
        self._frame_lists = frame_lists
        self._profile = profile

    def read(self, trace: Path, request: FieldRequest) -> Iterator[RawPDU]:
        """Return the PDUs in the order of their message keys.

        Raises:
            ToolError: tshark failed, or it does not know a field.
        """
        fields = list_fields(self._rules, request, self._frame_lists)
        options = ("-C", PROFILE_NAME)
        unclear: set[int] = set()
        # The second pass does not dissect the other transports.
        unused = list(_TRANSPORTS)
        # The rows wait in a file, because the second pass can only start
        # when the first one has found all frames for it.
        with TemporaryFile() as rows:
            for row in read_field_rows(
                trace, fields, options, profile=self._profile
            ):
                pdus = self._read_simple(row, request)
                if pdus == ():
                    continue
                if pdus is None:
                    unclear.add(int(row[NUMBER_FIELD][0]))
                    unused = [n for n in unused if not has_layer(row, n)]
                _write_row(rows, row)
            rows.seek(0)
            trees = (
                read_trees(
                    trace,
                    unclear,
                    self._profile,
                    [
                        *options,
                        *(f"--disable-protocol={name}" for name in unused),
                    ],
                )
                if unclear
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
                        for pdu in split_frame(layers, self._rules)
                    )
                yield from pdus
            # Read to the end, so that a late failure of tshark is seen.
            for _ in trees:
                pass

    def _read_simple(
        self, row: FieldRow, request: FieldRequest
    ) -> tuple[RawPDU, ...] | None:
        return read_simple_frame(row, self._rules, request, self._frame_lists)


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
