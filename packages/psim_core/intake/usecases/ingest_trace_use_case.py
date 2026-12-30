"""Stage S1: merge the uploaded files into one trace with a stable ID."""

import hashlib
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Final, NamedTuple

from psim_core.intake.clock_alignment import PointClock, align_clocks
from psim_core.intake.ports.for_merging_captures import (
    ForMergingCaptures,
    PacketMark,
)
from psim_core.model import Trace
from psim_core.model.artifact_paths import get_ingest_report_path
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.identifiers import CapturedFrame, compute_trace_id
from psim_core.model.probe_rules import UserPlaneRule
from psim_core.model.stage_inputs import CapturedFile, IngestInputs
from psim_core.model.trace_reports import IngestedFile, IngestReport
from psim_core.model.vocabulary import TraceClass, TraceStatus
from psim_core.pipeline.stage_result import StageResult
from psim_core.policy.trace_access import check_not_purged
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_traces import ForStoringTraces

# The numbers of a cache key are exact up to 2**53, which is 104 days.
_OFFSET_MAX_NS: Final = 100 * 24 * 3600 * 10**9


class UploadedFile(NamedTuple):
    """A file of a capture session, and the name of its capture point."""

    capture_point: str
    path: Path


class _OrderedFile(NamedTuple):
    """A file at its place in the merge. The fields have the order of C.2.2."""

    capture_point: str
    sha256: str
    path: Path


class IngestTraceUseCase:
    """Put one capture session into the Trace Vault and the catalog.

    This version proposes no Topology Map.
    """

    def __init__(  # noqa: PLR0913, PLR0917 - four ports and two rules
        self,
        captures: ForMergingCaptures,
        traces: ForStoringTraces,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        user_plane: UserPlaneRule,
        message_fields: Sequence[str],
    ) -> None:
        """Take the ports and the rules for the packets.

        Args:
            captures: Programs that read and merge capture files.
            traces: The Trace Vault.
            entries: The catalog.
            artifacts: Place of the report.
            user_plane: Packets that S1 leaves out.
            message_fields: Fields with the number of a message in UDP. They
                tell S1 which packets two capture points have in common.
        """
        self._captures = captures
        self._traces = traces
        self._entries = entries
        self._artifacts = artifacts
        self._user_plane = user_plane
        self._message_fields = tuple(message_fields)

    def execute(
        self,
        uploads: Sequence[UploadedFile],
        trace_class: TraceClass,
        clock_offsets_ns: Mapping[str, int] | None = None,
    ) -> StageResult:
        """Merge the files. The order of the uploads does not count.

        Args:
            uploads: Files of one capture session.
            trace_class: Origin of the trace.
            clock_offsets_ns: How far the clock of a capture point is ahead,
                as a person knows it. S1 estimates the other offsets.

        Returns:
            The `trace_id`.

        Raises:
            InputDataError: A file is not a capture file, holds keys or
                occurs twice, or the files have no packet to keep. Or a
                clock offset has no file or is too large.
            ConflictError: The catalog has the same packets with another
                class or with other capture points, or somebody deleted the
                trace.
            ToolError: A program failed.
        """
        files = _order_files(uploads)
        packets = [self._captures.count_packets(file.path) for file in files]
        clocks = self._align_clocks(files, clock_offsets_ns or {})
        inputs = IngestInputs(
            files=tuple(
                CapturedFile(
                    capture_point=file.capture_point,
                    sha256=file.sha256,
                    clock_offset_ns=clocks[file.capture_point].offset_ns,
                )
                for file in files
            ),
            user_plane_filter=self._user_plane.name,
        )
        paths = [file.path for file in files]
        with self._captures.merge(
            paths,
            [file.clock_offset_ns for file in inputs.files],
            self._user_plane.drop,
        ) as merged:
            totals = _FrameTotals()
            trace_id = compute_trace_id(
                totals.watch(self._captures.read_frames(merged.path))
            )
            if totals.count == 0:
                raise InputDataError("the files have no packet to keep")
            capture_points = tuple(clocks)
            if self._is_complete(trace_id, trace_class, capture_points):
                return StageResult(trace_id, was_cached=True)
            report = IngestReport(
                schema_version=1,
                trace_id=trace_id,
                ingest_key=inputs.compute_key(),
                user_plane_filter=self._user_plane.name,
                files=tuple(
                    _list_files(
                        files, clocks, packets, merged.interface_counts, totals
                    )
                ),
            )
            self._traces.store(trace_id, merged.path, paths)
        self._artifacts.store(
            get_ingest_report_path(trace_id), report.to_json()
        )
        # The stage writes the row last, so it marks a complete result. The
        # vault keeps an older file of the same packets, so read that one.
        self._entries.store_trace(
            Trace(
                trace_id=trace_id,
                trace_class=trace_class,
                status=TraceStatus.INGESTED,
                capture_points=capture_points,
                first_ts=totals.first_ts,
                last_ts=totals.last_ts,
                frame_count=totals.count,
                merged_sha256=_hash_file(self._traces.retrieve(trace_id)),
            )
        )
        return StageResult(trace_id, was_cached=False)

    def _align_clocks(
        self,
        files: Sequence[_OrderedFile],
        declared: Mapping[str, int],
    ) -> dict[str, PointClock]:
        """Return the clock of each capture point, in the order of the merge."""
        points = dict.fromkeys(file.capture_point for file in files)
        unknown = sorted(set(declared).difference(points))
        if unknown:
            raise InputDataError(
                f"the clock offset of {unknown[0]!r} has no file"
            )
        # With one clock, or with all clocks known, there is no question.
        if len(points) == 1 or len(declared) == len(points):
            marks: dict[str, Iterable[PacketMark]] = dict.fromkeys(points, ())
        else:
            marks = {point: self._read_marks(files, point) for point in points}
        clocks = align_clocks(marks, declared)
        for point, clock in clocks.items():
            if abs(clock.offset_ns) > _OFFSET_MAX_NS:
                raise InputDataError(
                    f"the clock of {point!r} is more than 100 days away from "
                    "the others"
                )
        return clocks

    def _read_marks(
        self, files: Sequence[_OrderedFile], point: str
    ) -> Iterator[PacketMark]:
        for file in files:
            if file.capture_point == point:
                yield from self._captures.read_marks(
                    file.path, self._message_fields
                )

    def _is_complete(
        self,
        trace_id: str,
        trace_class: TraceClass,
        capture_points: tuple[str, ...],
    ) -> bool:
        try:
            known = self._entries.retrieve_trace(trace_id)
        except NotFoundError:
            return False
        check_not_purged(known)
        if known.trace_class is not trace_class:
            raise ConflictError(
                f"the catalog has these packets as a {known.trace_class} trace"
            )
        if known.capture_points != capture_points:
            names = ", ".join(known.capture_points)
            raise ConflictError(
                f"the catalog has these packets with the points {names}"
            )
        return self._traces.exists(trace_id) and self._artifacts.exists(
            get_ingest_report_path(trace_id)
        )


class _FrameTotals:
    """Count the frames while they go into the trace ID."""

    def __init__(self) -> None:
        self.kept: Counter[int] = Counter()
        self.cut: Counter[int] = Counter()
        self.first_ts = 0
        self.last_ts = 0

    @property
    def count(self) -> int:
        return self.kept.total()

    def watch(self, frames: Iterable[CapturedFrame]) -> Iterator[CapturedFrame]:
        for frame in frames:
            # The clocks of two points can differ, so compare each time.
            is_first = not self.kept
            self.first_ts = (
                frame.ts_ns if is_first else min(self.first_ts, frame.ts_ns)
            )
            self.last_ts = max(self.last_ts, frame.ts_ns)
            self.kept[frame.interface_id] += 1
            if len(frame.data) < frame.original_length:
                self.cut[frame.interface_id] += 1
            yield frame


def _order_files(uploads: Sequence[UploadedFile]) -> list[_OrderedFile]:
    """Return the files in the order of the merge (C.2.2)."""
    if not uploads:
        raise InputDataError("give one capture file or more")
    files: dict[tuple[str, str], _OrderedFile] = {}
    for upload in uploads:
        file = _OrderedFile(
            upload.capture_point, _hash_file(upload.path), upload.path
        )
        known = files.setdefault((file.capture_point, file.sha256), file)
        if known is not file:
            raise InputDataError(
                f"{upload.path.name} and {known.path.name} are the same "
                f"file of the point {upload.capture_point!r}"
            )
    return [files[key] for key in sorted(files)]


def _list_files(
    files: Sequence[_OrderedFile],
    clocks: Mapping[str, PointClock],
    packets: Sequence[int],
    interface_counts: Sequence[int],
    totals: _FrameTotals,
) -> Iterator[IngestedFile]:
    first_id = 0
    for file, packet_count, interface_count in zip(
        files, packets, interface_counts, strict=True
    ):
        interface_ids = tuple(range(first_id, first_id + interface_count))
        first_id += interface_count
        clock = clocks[file.capture_point]
        yield IngestedFile(
            name=file.path.name,
            capture_point=file.capture_point,
            sha256=file.sha256,
            clock_offset_ns=clock.offset_ns,
            clock_source=clock.source,
            clock_compared_with=clock.compared_with,
            common_packets=clock.common_packets,
            interface_ids=interface_ids,
            packets=packet_count,
            kept_packets=sum(totals.kept[number] for number in interface_ids),
            cut_packets=sum(totals.cut[number] for number in interface_ids),
        )


def _hash_file(path: Path) -> str:
    try:
        with path.open("rb") as file:
            return hashlib.file_digest(file, "sha256").hexdigest()
    except OSError as err:
        raise InputDataError(f"cannot read {path}: {err.strerror}") from err
