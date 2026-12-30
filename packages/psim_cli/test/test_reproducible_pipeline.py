"""Run the finished stages twice and compare the files byte by byte.

The stores are the real ones on a disk. The decoders are fakes, because the
pipeline must give equal files for equal answers of the decoders.
"""

from datetime import timedelta
from pathlib import Path

from psim_adapters.duckdb_instances_adapter import DuckDBInstancesAdapter
from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.duckdb_timelines_adapter import DuckDBTimelinesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.wireshark.pcapng_derived_traces_adapter import (
    PcapngDerivedTracesAdapter,
)
from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.decoding.usecases.run_index_pass_use_case import (
    RunIndexPassUseCase,
)
from psim_core.intake.usecases.ingest_trace_use_case import (
    IngestTraceUseCase,
    UploadedFile,
)
from psim_core.model import DecodeManifest, EvidencePack, RunRecord
from psim_core.model.artifact_paths import RUN_FILE, get_manifest_directory
from psim_core.model.identifiers import CapturedFrame, shorten_trace_id
from psim_core.model.vocabulary import TraceClass
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.test.catalog_samples import CREATED_AT
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    OUTER,
    EvidenceStages,
    build_request,
    store_content,
)
from psim_core.test.fake_captures_adapter import FakeCapturesAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_keys_adapter import FakeKeysAdapter
from psim_core.test.fake_message_records_adapter import (
    FakeMessageRecordsAdapter,
)
from psim_core.test.fake_probe_frames_adapter import FakeProbeFramesAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.pipeline_samples import INPUTS
from psim_core.test.probe_samples import NODE_RULES, RULES, build_frame
from psim_core.test.reproducibility import list_differences, list_files
from psim_core.test.signalling_samples import build_release, build_topology

BOUND_KEYS = [f"{frame}.0" for frame in range(1, 6)]
PACK_ROOTS = ("packs", "publish/evidence")
MERGED = CapturedFrame(1796117400123456000, 0, 1, 60, b"the packet")


def _run_stages(data_dir: Path, uploads: list[Path], day: int) -> str:
    """Run S1 to S9 for one release."""
    traces = FilesystemTracesAdapter(data_dir / "vault")
    entries = FakeCatalogEntriesAdapter()
    artifacts = FilesystemArtifactsAdapter(data_dir)
    time = FakeTimeAdapter(CREATED_AT + timedelta(days=day))
    recorder = RunRecorder(artifacts, time, f"image-{day}")

    trace_id = (
        IngestTraceUseCase(
            FakeCapturesAdapter(
                data_dir.parent, {path.name: [MERGED] for path in uploads}
            ),
            traces,
            entries,
            artifacts,
            RULES.user_plane,
            message_fields=("tunnel.number",),
        )
        .execute(
            [UploadedFile("core", path) for path in uploads], TraceClass.LAB
        )
        .identifier
    )
    topology = build_topology().model_copy(update={"trace": trace_id})
    inputs = INPUTS.model_copy(
        update={"trace_id": trace_id, "topology_rev": topology.compute_rev()}
    )
    decoder = FakeProbeFramesAdapter(
        [build_frame(1, stream=0, fields={"web.type": "1"})]
    )
    ProbeTraceUseCase(
        decoder,
        traces,
        artifacts,
        FakeKeysAdapter(),
        RULES,
        NODE_RULES,
        INPUTS.tools.wireshark,
    ).execute(trace_id)
    manifest_id = (
        DecipherTraceUseCase(
            decoder,
            PcapngDerivedTracesAdapter(TemporaryArea(data_dir / "temporary")),
            traces,
            entries,
            artifacts,
            time,
            recorder,
            RULES,
        )
        .execute(inputs, topology, f"custodian{day}")
        .identifier
    )
    RunIndexPassUseCase(
        FakeMessageRecordsAdapter(build_release()),
        DuckDBMessagesAdapter(artifacts),
        entries,
        artifacts,
        recorder,
    ).execute(manifest_id)
    store_content(artifacts)
    stages = EvidenceStages(
        index=DuckDBMessagesAdapter(artifacts),
        timelines=DuckDBTimelinesAdapter(artifacts),
        instances=DuckDBInstancesAdapter(artifacts),
        content=FilesystemContentAdapter(data_dir),
        entries=entries,
        artifacts=artifacts,
        time=time,
        image=f"image-{day}",
    )
    stages.publish.execute(build_request(stages.prepare_pack(manifest_id)))
    return manifest_id


def test_given_same_inputs_when_run_twice_then_files_are_equal(
    tmp_path: Path,
) -> None:
    uploads = [tmp_path / "a.pcap", tmp_path / "b.pcap"]
    for path in uploads:
        path.write_text(path.name)
    first, second = tmp_path / "first", tmp_path / "second"

    manifest_id = _run_stages(first, uploads, day=1)
    # The order in which a person gives the files does not count.
    assert _run_stages(second, uploads[::-1], day=2) == manifest_id

    (evidence,) = (first / "evidence").iterdir()
    trace_id = evidence.name
    pack = f"ep-{shorten_trace_id(trace_id)}-1"
    # Only the time of the approval is different. All other files are equal.
    summaries = [f"{root}/{pack}/pack.json" for root in PACK_ROOTS]
    assert list_differences(first, second) == summaries
    for name in summaries:
        left, right = (
            EvidencePack.from_json((data_dir / name).read_bytes())
            for data_dir in (first, second)
        )
        assert left.approved_at != right.approved_at
        same_time = {"approved_at": right.approved_at}
        assert left.model_copy(update=same_time) == right
    (probe,) = (evidence / "probe").iterdir()
    (draft,) = (probe / "topology").iterdir()
    directory = get_manifest_directory(trace_id, manifest_id)
    messages = [f"messages/{key}.json" for key in (*BOUND_KEYS, OUTER)]
    (correlation,) = (first / directory / "correlate").iterdir()
    (detection,) = (first / directory / "detect").iterdir()
    assert set(list_files(first)) == {
        f"vault/{trace_id}/merged.pcapng",
        f"vault/{trace_id}/original/a.pcap",
        f"vault/{trace_id}/original/b.pcap",
        f"evidence/{trace_id}/ingest-report.json",
        f"evidence/{trace_id}/probe/{probe.name}/probe-report.json",
        f"evidence/{trace_id}/probe/{probe.name}/topology/{draft.name}"
        "/topology-draft.json",
        f"vault/{trace_id}/derived/{manifest_id}.pcapng",
        f"{directory}/manifest.json",
        f"{directory}/topology.json",
        f"{directory}/decipher-report.json",
        f"{directory}/nas-notes.json",
        f"{directory}/decode-report.json",
        f"{directory}/index/part-0000.parquet",
        f"{directory}/correlate/{correlation.name}/contexts.parquet",
        f"{directory}/correlate/{correlation.name}/correlation.json",
        f"{directory}/correlate/{correlation.name}/timeline.parquet",
        f"{directory}/detect/{detection.name}/detection.json",
        f"{directory}/detect/{detection.name}/instances.parquet",
        *(f"{directory}/{name}" for name in messages),
        *(
            f"{root}/{pack}/{name}"
            for root in PACK_ROOTS
            for name in ("pack.json", "bindings.json", *messages)
        ),
        ".locks/publish",
        "publish/current.json",
        "publish/evidence/index.json",
        f"publish/scenario/{CONTENT_REV}/index.json",
        f"publish/scenario/{CONTENT_REV}/4g/3a.json",
        f"publish/scenario/{CONTENT_REV}/4g/3b.json",
        f"publish/spec/{CONTENT_REV}/index.json",
    }
    # The notes of the two runs are different, so the comparison is real.
    notes = [
        RunRecord.from_json((data_dir / directory / RUN_FILE).read_bytes())
        for data_dir in (first, second)
    ]
    assert notes[0].created_at != notes[1].created_at
    assert notes[0].image != notes[1].image
    # Reading the file calculates the hash again.
    stored = DecodeManifest.from_json(
        (first / directory / "manifest.json").read_bytes()
    )
    assert stored.manifest_id == manifest_id


def test_given_changed_or_lost_file_when_compared_then_file_is_named(
    tmp_path: Path,
) -> None:
    for name in ("first", "second"):
        (tmp_path / name).mkdir()
        for file in ("a.json", "b.json", "run.json"):
            (tmp_path / name / file).write_text(file)
    (tmp_path / "second" / "a.json").write_text("changed")
    (tmp_path / "second" / "b.json").unlink()
    (tmp_path / "second" / "run.json").write_text("another time")

    assert list_differences(tmp_path / "first", tmp_path / "second") == [
        "a.json",
        "b.json",
    ]
