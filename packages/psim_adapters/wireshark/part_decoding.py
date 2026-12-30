"""Decode the parts of a trace in several processes (SAD C.4.6)."""

import multiprocessing
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from concurrent.futures import Future, ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from threading import BoundedSemaphore
from typing import Final

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.wireshark.pdu_carriers import (
    CONNECTION_FIELD,
    read_carrier,
)
from psim_adapters.wireshark.trace_lanes import PartSizes, read_lanes
from psim_adapters.wireshark.trace_parts import (
    TracePart,
    split_trace,
)
from psim_adapters.wireshark.tshark_pdu_reader import (
    RowSummary,
    TsharkPDUReader,
)
from psim_core.decoding.decoding_rules import DecodingRules
from psim_core.decoding.message_ends import MessageEndsFinder
from psim_core.decoding.message_records import (
    CarriedPDU,
    MessageRecordBuilder,
)
from psim_core.decoding.raw_pdu import FieldRequest, RawPDU
from psim_core.decoding.repeated_messages import (
    add_frame_copies,
    mark_repeated_messages,
)
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.errors import ToolError
from psim_core.model.nas_notes import FrameNotes, NASNotes

_ROWS_SUFFIX: Final = ".rows"
_RECORDS_SUFFIX: Final = ".jsonl"


@dataclass(frozen=True, slots=True)
class RecordSource:
    """All that a process needs to make Message Records from frames."""

    rules: DecodingRules
    topology: TopologyMap
    profile: Mapping[str, bytes]
    request: FieldRequest
    notes: NASNotes

    def build_reader(self, part: TracePart | None = None) -> TsharkPDUReader:
        """Return a reader for the whole trace, or for one part of it."""

        def find_notes(frame: int) -> FrameNotes:
            number = frame if part is None else part.numbers[frame - 1]
            return self.notes.select_frame(number)

        return TsharkPDUReader(
            self.rules.dissection,
            self.rules.frame_lists,
            self.profile,
            find_notes,
        )

    def build_records(self, pdus: Iterable[RawPDU]) -> Iterator[MessageRecord]:
        """Return the records of PDUs, which have the order of the trace."""
        builder = MessageRecordBuilder(
            self.rules.adapters,
            MessageEndsFinder(self.topology, self.rules.interfaces),
        )
        return builder.build(
            CarriedPDU(pdu, read_carrier(pdu.carrier)) for pdu in pdus
        )


class DecodingProcesses:
    """What all jobs of one program share that read a trace in parts."""

    def __init__(self, count: int, area: TemporaryArea) -> None:
        """Take the largest number of processes, and a place for the parts."""
        self.count = count
        self.area = area
        self._free = BoundedSemaphore(count)

    def decode(
        self, source: RecordSource, parts: Sequence[TracePart]
    ) -> Iterator[MessageRecord] | None:
        """Return the records of all parts, or None when they do not fit.

        The parts do not fit when a tunnel over UDP has a connection inside:
        then a range can start in the middle of the connection.

        Raises:
            ToolError: tshark failed, or a process ended too early.
        """
        with self.open_pool(len(parts), _keep_source, source) as pool:
            summaries = self.run(pool, _read_part, [(p,) for p in parts])
            if any(
                summary.has_tunnel and not part.has_connections
                for part, summary in zip(parts, summaries, strict=True)
            ):
                return None
            numbers = _number_connections(parts, summaries)
            files = self.run(
                pool,
                _build_part,
                list(zip(parts, summaries, numbers, strict=True)),
            )
        return _read_records(files)

    @contextmanager
    def open_pool[Source](
        self, part_count: int, keep: Callable[[Source], None], source: Source
    ) -> Iterator[ProcessPoolExecutor]:
        """Give processes for the parts of one trace.

        Args:
            part_count: The number of parts.
            keep: Each process calls it once with the source.
            source: What the work on each part needs.

        Raises:
            ToolError: A process ended too early.
        """
        # A fork of a program with threads can stop for ever.
        context = multiprocessing.get_context("forkserver")
        try:
            with ProcessPoolExecutor(
                min(self.count, part_count),
                context,
                initializer=keep,
                initargs=(source,),
            ) as pool:
                yield pool
        except BrokenProcessPool:
            raise ToolError("a process for a part of a trace ended") from None

    def run[Result](
        self,
        pool: ProcessPoolExecutor,
        work: Callable[..., Result],
        tasks: Iterable[tuple[object, ...]],
    ) -> list[Result]:
        """Return the result of each task, in the order of the tasks."""
        futures: list[Future[Result]] = []
        try:
            for task in tasks:
                # Another trace can use the same processes in turn.
                self._free.acquire()
                try:
                    future = pool.submit(work, *task)
                except BaseException:
                    self._free.release()
                    raise
                future.add_done_callback(lambda _: self._free.release())
                futures.append(future)
            return [future.result() for future in futures]
        except BaseException:
            for future in futures:
                future.cancel()
            raise


def decode_trace(
    source: RecordSource,
    trace: Path,
    processes: DecodingProcesses,
    sizes: PartSizes,
) -> Iterator[MessageRecord]:
    """Return a record for each message, in parts when the trace is large.

    Raises:
        ToolError: tshark failed, or the trace is not complete.
    """
    with processes.area.open_directory() as directory:
        lanes = read_lanes(trace, sizes)
        parts = split_trace(trace, directory, lanes)
        records = processes.decode(source, parts) if parts else None
        if records is None:
            records = source.build_records(
                source.build_reader().read(trace, source.request, directory)
            )
        # A message and its copy can be in two parts, so these steps see the
        # records of all parts.
        yield from add_frame_copies(
            mark_repeated_messages(records), lanes.copies.find
        )


_sources: list[RecordSource] = []


def _keep_source(source: RecordSource) -> None:
    # The process gets it once, and not with each part.
    _sources[:] = [source]


def _read_part(part: TracePart) -> RowSummary:
    (source,) = _sources
    with part.path.with_suffix(_ROWS_SUFFIX).open("wb") as rows:
        summary = source.build_reader(part).write_rows(
            part.path, source.request, rows
        )
    # tshark can end without an error after a part of a damaged file.
    if summary.frame_count != len(part.numbers):
        raise ToolError("tshark did not read each frame of a part")
    return summary


def _build_part(
    part: TracePart, summary: RowSummary, numbers: Mapping[str, str]
) -> Path:
    (source,) = _sources
    target = part.path.with_suffix(_RECORDS_SUFFIX)
    rows_path = part.path.with_suffix(_ROWS_SUFFIX)
    with (
        rows_path.open("rb") as rows,
        target.open("w", encoding="utf-8") as file,
    ):
        pdus = source.build_reader(part).read_pdus(
            part.path, source.request, rows, summary
        )
        for record in source.build_records(_restore(pdus, part, numbers)):
            file.write(f"{record.model_dump_json()}\n")
    # The disk can be small, and other parts still need their files.
    part.path.unlink()
    rows_path.unlink()
    return target


def _restore(
    pdus: Iterable[RawPDU], part: TracePart, numbers: Mapping[str, str]
) -> Iterator[RawPDU]:
    """Give the PDUs the numbers that they have in the whole trace."""
    for pdu in pdus:
        frame = part.find_number(pdu.frame)
        if frame is None:
            continue
        carrier = pdu.carrier
        if CONNECTION_FIELD in carrier:
            values = tuple(numbers[v] for v in carrier[CONNECTION_FIELD])
            carrier = {**carrier, CONNECTION_FIELD: values}
        yield replace(pdu, frame=frame, carrier=carrier)


def _number_connections(
    parts: Sequence[TracePart], summaries: Sequence[RowSummary]
) -> list[dict[str, str]]:
    """Return the numbers of the connections of each part in the whole trace.

    tshark counts the connections by their first frame.
    """
    starts = sorted(
        (part.numbers[frame - 1], int(number), index)
        for index, (part, summary) in enumerate(
            zip(parts, summaries, strict=True)
        )
        for number, frame in summary.connections.items()
    )
    numbers: list[dict[str, str]] = [{} for _ in parts]
    for new, (_, old, index) in enumerate(starts):
        numbers[index][str(old)] = str(new)
    return numbers


def _read_records(files: Iterable[Path]) -> Iterator[MessageRecord]:
    for path in files:
        with path.open(encoding="utf-8") as lines:
            for line in lines:
                yield MessageRecord.from_json(line)
