import hashlib
from collections.abc import Sequence
from pathlib import Path

import pytest

from psim_core.intake.usecases.ingest_trace_use_case import (
    IngestTraceUseCase,
    UploadedFile,
)
from psim_core.model.artifact_paths import get_ingest_report_path
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.model.identifiers import CapturedFrame, compute_trace_id
from psim_core.model.trace_reports import ClockSource, IngestReport
from psim_core.model.vocabulary import TraceClass, TraceStatus
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_captures_adapter import FakeCapturesAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.probe_samples import RULES


def _frame(ts_ns: int, data: bytes, length: int = 4) -> CapturedFrame:
    return CapturedFrame(ts_ns, 0, 1, length, data)


FRAMES = {
    "a.pcap": [_frame(30, b"aaaa"), _frame(50, b"a", length=9)],
    "b.pcap": [_frame(20, b"bbbb"), _frame(40, b"BBBB")],
    "empty.pcap": [],
}


class _World:
    """The use case and the stores behind it."""

    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.captures = FakeCapturesAdapter(directory, FRAMES)
        self.traces = _KeepingTraces(directory)
        self.entries = FakeCatalogEntriesAdapter()
        self.artifacts = FakeArtifactsAdapter(directory)
        self.use_case = IngestTraceUseCase(
            self.captures,
            self.traces,
            self.entries,
            self.artifacts,
            RULES.user_plane,
            message_fields=("tunnel.number",),
        )

    def upload(self, point: str, name: str) -> UploadedFile:
        path = self.directory / name
        path.write_text(name)
        return UploadedFile(point, path)


class _KeepingTraces(FakeTracesAdapter):
    """Copy the merged file, because it disappears after the merge."""

    def __init__(self, directory: Path) -> None:
        super().__init__()
        self._directory = directory

    def store(
        self, trace_id: str, merged: Path, originals: Sequence[Path]
    ) -> None:
        copy = self._directory / "vault.pcapng"
        copy.write_bytes(merged.read_bytes())
        super().store(trace_id, copy, originals)


@pytest.fixture
def world(tmp_path: Path) -> _World:
    return _World(tmp_path)


def test_given_two_points_when_ingested_then_trace_is_described(
    world: _World,
) -> None:
    uploads = [world.upload("n2", "a.pcap"), world.upload("n1", "b.pcap")]

    trace_id, was_cached = world.use_case.execute(uploads, TraceClass.LAB)

    # The point n1 comes first, so its frames have the interface 0.
    merged = [
        CapturedFrame(20, 0, 1, 4, b"bbbb"),
        CapturedFrame(30, 1, 1, 4, b"aaaa"),
        CapturedFrame(40, 0, 1, 4, b"BBBB"),
        CapturedFrame(50, 1, 1, 9, b"a"),
    ]
    assert (trace_id, was_cached) == (compute_trace_id(merged), False)
    trace = world.entries.retrieve_trace(trace_id)
    assert (trace.first_ts, trace.last_ts, trace.frame_count) == (20, 50, 4)
    assert trace.capture_points == ("n1", "n2")
    assert trace.status is TraceStatus.INGESTED
    assert trace.merged_sha256 == hashlib.sha256(b"b.pcap a.pcap").hexdigest()
    data = world.artifacts.retrieve(get_ingest_report_path(trace_id))
    report = IngestReport.from_json(data)
    assert [
        (
            file.name,
            file.interface_ids,
            file.packets,
            file.kept_packets,
            file.cut_packets,
        )
        for file in report.files
    ] == [("b.pcap", (0,), 3, 2, 0), ("a.pcap", (1,), 3, 2, 1)]
    assert report.user_plane_filter == "drop-user"
    assert world.captures.drop_filters == ["user"]


def test_given_other_order_when_ingested_then_same_trace_and_cached(
    world: _World,
) -> None:
    uploads = [world.upload("n2", "a.pcap"), world.upload("n1", "b.pcap")]
    first = world.use_case.execute(uploads, TraceClass.LAB)
    files = dict(world.artifacts.files)

    second = world.use_case.execute(uploads[::-1], TraceClass.LAB)

    assert second == (first.identifier, True)
    assert world.artifacts.files == files


def _ingest_with_late_clock(
    world: _World, names: list[str], offsets: dict[str, int]
) -> tuple[str, IngestReport]:
    # The clock of n2 is 1000 ahead, and both points have the packet "both".
    world.captures.frames = {
        "n1.pcap": [_frame(10, b"both"), _frame(30, b"answer")],
        "n2.pcap": [_frame(1010, b"both"), _frame(1020, b"question")],
    }
    uploads = [world.upload(name, f"{name}.pcap") for name in names]
    trace_id = world.use_case.execute(
        uploads, TraceClass.LAB, offsets
    ).identifier
    data = world.artifacts.retrieve(get_ingest_report_path(trace_id))
    return trace_id, IngestReport.from_json(data)


@pytest.mark.parametrize("names", [["n1", "n2"], ["n2", "n1"]])
def test_given_late_clock_when_ingested_then_true_order(
    world: _World, names: list[str]
) -> None:
    trace_id, report = _ingest_with_late_clock(world, names, {})

    assert trace_id == compute_trace_id(
        [
            CapturedFrame(10, 0, 1, 4, b"both"),
            CapturedFrame(10, 1, 1, 4, b"both"),
            CapturedFrame(20, 1, 1, 4, b"question"),
            CapturedFrame(30, 0, 1, 4, b"answer"),
        ]
    )
    first, second = report.files
    assert (first.clock_offset_ns, first.clock_source) == (
        0,
        ClockSource.REFERENCE,
    )
    assert (second.clock_offset_ns, second.clock_source) == (
        1000,
        ClockSource.ESTIMATED,
    )
    assert (second.clock_compared_with, second.common_packets) == ("n1", 1)


def test_given_declared_clock_when_ingested_then_other_is_compared(
    world: _World,
) -> None:
    _, report = _ingest_with_late_clock(world, ["n1", "n2"], {"n2": 1005})

    assert [(f.clock_offset_ns, f.clock_source) for f in report.files] == [
        (5, ClockSource.ESTIMATED),
        (1005, ClockSource.DECLARED),
    ]


@pytest.mark.parametrize("offsets", [{"n9": 1}, {"n1": 2**60}])
def test_given_unusable_offset_when_ingested_then_refused(
    world: _World, offsets: dict[str, int]
) -> None:
    with pytest.raises(InputDataError, match="clock"):
        world.use_case.execute(
            [world.upload("n1", "a.pcap")], TraceClass.LAB, offsets
        )


def test_given_lost_report_when_ingested_again_then_written_again(
    world: _World,
) -> None:
    uploads = [world.upload("n1", "a.pcap")]
    first = world.use_case.execute(uploads, TraceClass.LAB)
    world.artifacts.files.clear()

    assert world.use_case.execute(uploads, TraceClass.LAB) == first
    assert world.artifacts.exists(get_ingest_report_path(first.identifier))


@pytest.mark.parametrize(
    ("point", "trace_class"),
    [("n1", TraceClass.REAL), ("n9", TraceClass.LAB)],
)
def test_given_known_packets_with_other_facts_when_ingested_then_conflict(
    world: _World, point: str, trace_class: TraceClass
) -> None:
    world.use_case.execute([world.upload("n1", "a.pcap")], TraceClass.LAB)

    with pytest.raises(ConflictError):
        world.use_case.execute([world.upload(point, "a.pcap")], trace_class)


def test_given_deleted_trace_when_ingested_then_it_does_not_come_back(
    world: _World,
) -> None:
    uploads = [world.upload("n1", "a.pcap")]
    trace_id = world.use_case.execute(uploads, TraceClass.LAB).identifier
    world.entries.store_trace_status(trace_id, TraceStatus.PURGED)
    world.traces.remove(trace_id)

    with pytest.raises(ConflictError, match="was deleted"):
        world.use_case.execute(uploads, TraceClass.LAB)

    assert not world.traces.exists(trace_id)


@pytest.mark.parametrize(
    "names",
    [
        pytest.param([], id="no_file"),
        pytest.param(["a.pcap", "a.pcap"], id="same_file_twice"),
        pytest.param(["empty.pcap"], id="no_packet"),
    ],
)
def test_given_unusable_uploads_when_ingested_then_nothing_is_stored(
    world: _World, names: list[str]
) -> None:
    uploads = [world.upload("n1", name) for name in names]

    with pytest.raises(InputDataError):
        world.use_case.execute(uploads, TraceClass.LAB)

    assert world.artifacts.files == {}


def test_given_missing_file_when_ingested_then_refused(world: _World) -> None:
    upload = UploadedFile("n1", world.directory / "missing.pcap")

    with pytest.raises(InputDataError, match="cannot read"):
        world.use_case.execute([upload], TraceClass.LAB)
