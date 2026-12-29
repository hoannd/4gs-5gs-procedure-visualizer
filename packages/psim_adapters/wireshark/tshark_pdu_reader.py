"""The Index pass: read the fields of each PDU with tshark (SAD C.4.3)."""

import json
from collections.abc import Iterator, Mapping
from pathlib import Path
from tempfile import TemporaryFile

from psim_adapters.wireshark.pdml_reader import read_trees
from psim_adapters.wireshark.programs import PROFILE_NAME
from psim_adapters.wireshark.simple_frames import (
    NUMBER_FIELD,
    list_fields,
    read_simple_frame,
)
from psim_adapters.wireshark.tshark_fields import read_field_rows
from psim_core.decoding.dissection_tree import split_frame
from psim_core.decoding.raw_pdu import FieldRequest, RawPDU, build_raw_pdu
from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.errors import ToolError


class TsharkPDUReader:
    """Read a derived trace once, or twice if a frame needs its tree."""

    def __init__(
        self, rules: DissectionRules, profile: Mapping[str, bytes]
    ) -> None:
        """Take the rules and the files of the profile for one manifest."""
        self._rules = rules
        self._profile = profile

    def read(self, trace: Path, request: FieldRequest) -> Iterator[RawPDU]:
        """Return the PDUs in the order of their message keys.

        Raises:
            ToolError: tshark failed, or it does not know a field.
        """
        fields = list_fields(self._rules, request)
        options = ("-C", PROFILE_NAME)
        unclear: set[int] = set()
        # The rows wait in a file, because the second pass can only start
        # when the first one has found all frames for it.
        with TemporaryFile("w+", encoding="utf-8") as rows:
            for row in read_field_rows(
                trace, fields, options, profile=self._profile
            ):
                pdus = read_simple_frame(row, self._rules, request)
                if pdus == ():
                    continue
                if pdus is None:
                    unclear.add(int(row[NUMBER_FIELD][0]))
                rows.write(f"{json.dumps(row)}\n")
            rows.seek(0)
            trees = (
                read_trees(trace, unclear, profile=self._profile)
                if unclear
                else iter(())
            )
            for line in rows:
                row = {k: tuple(v) for k, v in json.loads(line).items()}
                pdus = read_simple_frame(row, self._rules, request)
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
