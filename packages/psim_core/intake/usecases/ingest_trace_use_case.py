"""Stage S1: merge the uploaded files into one trace with a stable ID."""

import hashlib
from collections import Counter
from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path
from typing import NamedTuple

from psim_core.intake.ports.for_merging_captures import ForMergingCaptures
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
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_traces import ForStoringTraces


class UploadedFile(NamedTuple):
    """A file of a capture session, and the name of its capture point."""

    capture_point: str
    path: Path


class IngestTraceUseCase:
    """Put one capture session into the Trace Vault and the catalog.

    This version does not correct the clocks of the capture points, and it
    proposes no Topology Map.
    """

    def __init__(
        self,
        captures: ForMergingCaptures,
        traces: ForStoringTraces,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        user_plane: UserPlaneRule,
    ) -> None:
        """Take the ports and the rule for the packets of the users."""
        self._captures = captures
        self._traces = traces
        self._entries = entries
        self._artifacts = artifacts
        self._user_plane = user_plane

    def execute(
        self, uploads: Sequence[UploadedFile], trace_class: TraceClass
    ) -> StageResult:
        """Merge the files. The order of the uploads does not count.

        Returns:
            The `trace_id`.

        Raises:
            InputDataError: A file is not a capture file, holds keys or
                occurs twice, or the files have no packet to keep.
            ConflictError: The catalog has the same packets with another
                class or with other capture points.
            ToolError: A program failed.
        """
        inputs, paths = self._read_inputs(uploads)
        packets = [self._captures.count_packets(path) for path in paths]
        with self._captures.merge(paths, self._user_plane.drop) as merged:
            totals = _FrameTotals()
            trace_id = compute_trace_id(
                totals.watch(self._captures.read_frames(merged.path))
            )
            if totals.count == 0:
                raise InputDataError("the files have no packet to keep")
            capture_points = tuple(
                dict.fromkeys(file.capture_point for file in inputs.files)
            )
            if self._is_complete(trace_id, trace_class, capture_points):
                return StageResult(trace_id, was_cached=True)
            report = IngestReport(
                schema_version=1,
                trace_id=trace_id,
                ingest_key=inputs.compute_key(),
                user_plane_filter=self._user_plane.name,
                files=tuple(
                    _list_files(
                        inputs, paths, packets, merged.interface_counts, totals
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

    def _read_inputs(
        self, uploads: Sequence[UploadedFile]
    ) -> tuple[IngestInputs, list[Path]]:
        """Return the files in the order of the merge, with their paths."""
        if not uploads:
            raise InputDataError("give one capture file or more")
        paths: dict[tuple[str, str], Path] = {}
        for upload in uploads:
            key = (upload.capture_point, _hash_file(upload.path))
            if key in paths:
                raise InputDataError(
                    f"{upload.path.name} and {paths[key].name} are the same "
                    f"file of the point {upload.capture_point!r}"
                )
            paths[key] = upload.path
        unordered = IngestInputs(
            files=tuple(
                CapturedFile(
                    capture_point=point, sha256=sha256, clock_offset_ns=0
                )
                for point, sha256 in paths
            ),
            user_plane_filter=self._user_plane.name,
        )
        files = unordered.list_files()
        return unordered.model_copy(update={"files": files}), [
            paths[file.capture_point, file.sha256] for file in files
        ]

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


def _list_files(
    inputs: IngestInputs,
    paths: Sequence[Path],
    packets: Sequence[int],
    interface_counts: Sequence[int],
    totals: _FrameTotals,
) -> Iterator[IngestedFile]:
    first_id = 0
    for file, path, packet_count, interface_count in zip(
        inputs.files, paths, packets, interface_counts, strict=True
    ):
        interface_ids = tuple(range(first_id, first_id + interface_count))
        first_id += interface_count
        yield IngestedFile(
            name=path.name,
            capture_point=file.capture_point,
            sha256=file.sha256,
            clock_offset_ns=file.clock_offset_ns,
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
