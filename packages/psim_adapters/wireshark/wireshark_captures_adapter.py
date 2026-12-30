"""Read and merge capture files with capinfos, tshark and mergecap."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from decimal import Decimal
from hashlib import blake2b
from pathlib import Path
from typing import Final

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.wireshark.ip_fragments import (
    FRAGMENT_FIELDS,
    find_orphans,
)
from psim_adapters.wireshark.pcapng_reader import read_content, read_frames
from psim_adapters.wireshark.pcapng_writer import copy_without_frames
from psim_adapters.wireshark.programs import ProgramError, run_program
from psim_adapters.wireshark.tshark_fields import FieldRow, read_field_rows
from psim_core.intake.ports.for_merging_captures import (
    MergedCapture,
    PacketMark,
)
from psim_core.model.errors import InputDataError, ToolError
from psim_core.model.identifiers import CapturedFrame

# FR-07 wants PCAP and PCAPNG. Wireshark also opens other files, even films.
_FILE_TYPES: Final = frozenset({"pcap", "nsecpcap", "pcapng"})

_TIME: Final = "frame.time_epoch"
# A packet has these values at each point that it goes through. The bytes of
# layer 2, the hop limit and the checksums can be different.
_PACKET_FIELDS: Final = (
    "ip.src",
    "ip.dst",
    "ip.id",
    "ipv6.src",
    "ipv6.dst",
    "tcp.srcport",
    "tcp.dstport",
    "tcp.ack_raw",
    "tcp.len",
    "sctp.srcport",
    "sctp.dstport",
    "sctp.verification_tag",
    "udp.srcport",
    "udp.dstport",
)
# Numbers that make a packet different from the others of its connection.
_SEQUENCE_FIELDS: Final = ("tcp.seq_raw", "sctp.data_tsn_raw")


class WiresharkCapturesAdapter:
    """Adapter of ForMergingCaptures."""

    def __init__(self, area: TemporaryArea) -> None:
        """Take the place for the files while they are merged."""
        self._area = area

    def count_packets(self, file: Path) -> int:
        """Read an uploaded file to its end and return its packets."""
        try:
            # -t is the type and -c the count, each after a tab.
            output = run_program(
                ["capinfos", "-T", "-M", "-r", "-t", "-c", str(file.resolve())]
            )
        except ProgramError as err:
            raise InputDataError(f"cannot read {file.name}: {err}") from err
        try:
            # A name can have a tab too.
            file_type, count = output.rstrip("\n").rsplit("\t", 2)[1:]
            packets = int(count)
        except ValueError as err:
            raise ToolError("the answer of capinfos is not clear") from err
        if file_type not in _FILE_TYPES:
            raise InputDataError(f"{file.name} is not a PCAP or PCAPNG file")
        return packets

    def read_marks(
        self, file: Path, message_fields: Sequence[str]
    ) -> Iterator[PacketMark]:
        """Return a mark for each packet that has a sequence number."""
        fields = (_TIME, *_PACKET_FIELDS, *_SEQUENCE_FIELDS, *message_fields)
        for row in read_field_rows(file, fields):
            if any(name in row for name in _SEQUENCE_FIELDS):
                # A dissector can fail at one point only, for example when
                # the capture started late. So use no field above TCP here.
                for name in message_fields:
                    row.pop(name, None)
            elif not any(name in row for name in message_fields):
                continue
            yield _build_mark(row)

    @contextmanager
    def merge(
        self,
        files: Sequence[Path],
        clock_offsets_ns: Sequence[int],
        drop_filter: str,
    ) -> Iterator[MergedCapture]:
        """Correct the clocks, drop packets and merge in this order."""
        with self._area.open_directory() as directory:
            # mergecap writes the names into the merged file. So they are
            # the same in each run, and they show nothing about the uploads.
            names = [f"{number:04d}.pcapng" for number in range(len(files))]
            counts = []
            for file, offset_ns, kept in zip(
                files, clock_offsets_ns, names, strict=True
            ):
                source = file.resolve()
                if offset_ns:
                    source = directory / f"adjusted-{kept}"
                    _shift_times(file.resolve(), source, -offset_ns)
                _drop_packets(source, directory / kept, drop_filter)
                content = read_content(directory / kept)
                if content.has_secrets:
                    raise InputDataError(
                        f"{file.name} holds decryption keys. Remove them with "
                        "`editcap --discard-all-secrets`"
                    )
                counts.append(content.interface_count)
            # Without `-I none`, two points can become one interface.
            run_program(
                ["mergecap", "-I", "none", "-w", "merged.pcapng", *names],
                directory=directory,
            )
            merged = directory / "merged.pcapng"
            if read_content(merged).interface_count != sum(counts):
                raise ToolError("mergecap lost an interface")
            yield MergedCapture(merged, tuple(counts))

    def read_frames(self, merged: Path) -> Iterator[CapturedFrame]:
        """Return the frames of the merged file in their order."""
        return read_frames(merged)


def _build_mark(row: FieldRow) -> PacketMark:
    time = row.pop(_TIME)[0]
    # The fields have a fixed order, so equal packets give equal texts.
    text = repr(tuple(row.items()))
    return PacketMark(
        ts_ns=int(Decimal(time).scaleb(9)),
        identity=blake2b(text.encode(), digest_size=16).digest(),
    )


def _drop_packets(source: Path, target: Path, drop_filter: str) -> None:
    """Drop the packets that fit the filter, with all their fragments."""
    # Without reassembly, the filter sees the first fragment, which has the
    # headers. With it, the filter would see the last fragment only.
    options = [
        "-o",
        "ip.defragment:FALSE",
        "-o",
        "ipv6.defragment:FALSE",
        "-Y",
        f"not ({drop_filter})",
        "-w",
        str(target),
        # Write the fields too, one row for each frame of the new file.
        "-P",
    ]
    orphans = find_orphans(read_field_rows(source, FRAGMENT_FIELDS, options))
    if orphans:
        whole = target.with_suffix(".whole")
        target.rename(whole)
        copy_without_frames(whole, target, orphans)


def _shift_times(source: Path, target: Path, shift_ns: int) -> None:
    # editcap reads a decimal number of seconds. A float is not exact here.
    seconds = f"{Decimal(shift_ns).scaleb(-9):f}"
    run_program(["editcap", "-t", seconds, str(source), str(target)])
