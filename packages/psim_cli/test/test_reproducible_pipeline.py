"""Run the finished stages twice and compare the files byte by byte.

The stores are the real ones on a disk. The decoders are fakes, because the
pipeline must give equal files for equal answers of the decoders.
"""

from datetime import timedelta
from pathlib import Path

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.decoding.usecases.run_detail_pass_use_case import (
    RunDetailPassUseCase,
)
from psim_core.decoding.usecases.run_index_pass_use_case import (
    RunIndexPassUseCase,
)
from psim_core.model import CorrelationRun, DecodeManifest, RunRecord
from psim_core.model.artifact_paths import RUN_FILE, get_manifest_directory
from psim_core.model.run_records import CorrelationCounts, CorrelationInputs
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.test.catalog_samples import (
    CONTENT,
    CREATED_AT,
    TRACE,
    TRACE_ID,
    build_binding,
    build_context,
    build_detection,
    build_instance,
)
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_message_details_adapter import (
    FakeMessageDetailsAdapter,
)
from psim_core.test.fake_message_records_adapter import (
    FakeMessageRecordsAdapter,
)
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.pipeline_samples import INPUTS, TOPOLOGY, build_records
from psim_core.test.reproducibility import list_differences, list_files


def _run_stages(data_dir: Path, merged: Path, day: int) -> str:
    """Run S3, S4 and S8. The rows of S5 to S7 come from the samples."""
    traces = FilesystemTracesAdapter(data_dir / "vault")
    traces.store(TRACE_ID, merged, [merged])
    entries = FakeCatalogEntriesAdapter()
    entries.store_trace(TRACE)
    artifacts = FilesystemArtifactsAdapter(data_dir)
    time = FakeTimeAdapter(CREATED_AT + timedelta(days=day))
    recorder = RunRecorder(artifacts, time, f"image-{day}")

    manifest_id = (
        DecipherTraceUseCase(traces, entries, artifacts, time, recorder)
        .execute(INPUTS, TOPOLOGY, f"custodian{day}")
        .identifier
    )
    RunIndexPassUseCase(
        FakeMessageRecordsAdapter(build_records()),
        FakeMessagesAdapter(artifacts),
        entries,
        artifacts,
        recorder,
    ).execute(manifest_id)
    instance_id = _store_samples(entries, manifest_id)
    RunDetailPassUseCase(
        FakeMessageDetailsAdapter(), entries, artifacts
    ).execute(instance_id)
    return manifest_id


def _store_samples(entries: FakeCatalogEntriesAdapter, manifest_id: str) -> str:
    correlation = CorrelationRun.from_inputs(
        CorrelationInputs(
            manifest_id=manifest_id,
            link_rules_rev="1" * 12,
            engine_rev=1,
            manual_links=(),
        ),
        CorrelationCounts(
            contexts=1, orphan_messages=0, correlation_conflicts=0
        ),
    )
    context = build_context(correlation)
    detection = build_detection(correlation)
    instance = build_instance(detection, context)
    entries.store_correlation(correlation, [context])
    entries.store_detection(detection, [instance])
    entries.store_content_revision(CONTENT)
    entries.store_bindings([build_binding(instance)])
    return instance.instance_id


def test_given_same_inputs_when_run_twice_then_files_are_equal(
    tmp_path: Path,
) -> None:
    merged = tmp_path / "merged.pcapng"
    merged.write_bytes(b"the packets")
    first, second = tmp_path / "first", tmp_path / "second"

    manifest_id = _run_stages(first, merged, day=1)
    assert _run_stages(second, merged, day=2) == manifest_id

    assert list_differences(first, second) == []
    directory = get_manifest_directory(TRACE_ID, manifest_id)
    assert set(list_files(first)) == {
        f"vault/{TRACE_ID}/merged.pcapng",
        f"vault/{TRACE_ID}/original/merged.pcapng",
        f"vault/{TRACE_ID}/derived/{manifest_id}.pcapng",
        f"{directory}/manifest.json",
        f"{directory}/topology.json",
        f"{directory}/decipher-report.json",
        f"{directory}/decode-report.json",
        f"{directory}/index/part-0000.json",
        f"{directory}/index/part-0001.json",
        f"{directory}/index/part-0002.json",
        f"{directory}/messages/1532.0.json",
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
