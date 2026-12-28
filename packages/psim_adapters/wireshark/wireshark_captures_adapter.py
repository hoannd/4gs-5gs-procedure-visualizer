"""Read and merge capture files with capinfos, tshark and mergecap."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Final

from psim_adapters.wireshark.pcapng_reader import read_content, read_frames
from psim_adapters.wireshark.programs import ProgramError, run_program
from psim_core.intake.ports.for_merging_captures import MergedCapture
from psim_core.model.errors import InputDataError, ToolError
from psim_core.model.identifiers import CapturedFrame

# FR-07 wants PCAP and PCAPNG. Wireshark also opens other files, even films.
_FILE_TYPES: Final = frozenset({"pcap", "nsecpcap", "pcapng"})


class WiresharkCapturesAdapter:
    """Adapter of ForMergingCaptures."""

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

    @contextmanager
    def merge(
        self, files: Sequence[Path], drop_filter: str
    ) -> Iterator[MergedCapture]:
        """Drop packets from each file and merge the files in this order."""
        with TemporaryDirectory(prefix="psim-merge-") as name:
            directory = Path(name)
            # mergecap writes the names into the merged file. So they are
            # the same in each run, and they show nothing about the uploads.
            names = [f"{number:04d}.pcapng" for number in range(len(files))]
            counts = []
            for file, kept in zip(files, names, strict=True):
                run_program(
                    [
                        "tshark",
                        "-n",
                        "-2",
                        "-r",
                        str(file.resolve()),
                        "-Y",
                        f"not ({drop_filter})",
                        "-w",
                        kept,
                    ],
                    directory=directory,
                )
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
