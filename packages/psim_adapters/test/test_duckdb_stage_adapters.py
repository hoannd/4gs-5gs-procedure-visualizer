from pathlib import Path

import duckdb
import pytest

from psim_adapters.duckdb_instances_adapter import DuckDBInstancesAdapter
from psim_adapters.duckdb_timelines_adapter import DuckDBTimelinesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_core.model import CorrelationRun, DetectionRun
from psim_core.model.artifact_paths import (
    get_correlation_directory,
    get_detection_directory,
)
from psim_core.model.errors import NotFoundError, ToolError
from psim_core.model.link_rules import LinkRuleKind, LinkStrength
from psim_core.model.timeline import TimelineEntry
from psim_core.test.catalog_samples import (
    MANIFEST,
    MANIFEST_ID,
    TRACE_ID,
    build_context,
    build_correlation,
    build_detection,
    build_instance,
)

CORRELATION = build_correlation()
CONTEXT = build_context(CORRELATION)
DETECTION = build_detection(CORRELATION)
REVISION = CORRELATION.correlation_rev
CORRELATION_DIRECTORY = get_correlation_directory(
    TRACE_ID, MANIFEST_ID, REVISION
)
TIMELINE = [
    TimelineEntry(
        message_key="9.0",
        ue_id=CONTEXT.ue_id,
        link=LinkRuleKind.SAME_MESSAGE,
        strength=LinkStrength.STRONG,
    ),
    TimelineEntry(message_key="10.0", ue_id=None, link=None, strength=None),
]


@pytest.fixture
def artifacts(tmp_path: Path) -> FilesystemArtifactsAdapter:
    return FilesystemArtifactsAdapter(tmp_path)


def _read_rows(path: Path) -> list[dict[str, object]]:
    with duckdb.connect() as connection:
        result = connection.execute(
            "SELECT * FROM read_parquet(?)", [str(path)]
        )
        names = [column[0] for column in result.description or ()]
        return [dict(zip(names, row, strict=True)) for row in result.fetchall()]


def test_given_correlation_when_stored_then_timeline_in_order_of_the_trace(
    artifacts: FilesystemArtifactsAdapter, tmp_path: Path
) -> None:
    adapter = DuckDBTimelinesAdapter(artifacts)

    adapter.store(MANIFEST, CORRELATION, [CONTEXT], TIMELINE[::-1])

    assert list(adapter.retrieve(MANIFEST, REVISION)) == TIMELINE
    of_ue = adapter.retrieve(MANIFEST, REVISION, CONTEXT.ue_id)
    assert list(of_ue) == TIMELINE[:1]
    directory = tmp_path / CORRELATION_DIRECTORY
    run = CorrelationRun.from_json(
        (directory / "correlation.json").read_bytes()
    )
    assert run == CORRELATION
    (row,) = _read_rows(directory / "contexts.parquet")
    assert row["ue"] == CONTEXT.ue_id
    assert row["interfaces"] == [{"name": "s1-mme", "messages": 3}]
    assert isinstance(row["identifiers"], list)
    assert len(row["identifiers"]) == len(CONTEXT.identifiers)


def test_given_no_or_broken_timeline_when_read_then_error_without_data(
    artifacts: FilesystemArtifactsAdapter, tmp_path: Path
) -> None:
    adapter = DuckDBTimelinesAdapter(artifacts)
    with pytest.raises(NotFoundError):
        list(adapter.retrieve(MANIFEST, REVISION))
    directory = tmp_path / CORRELATION_DIRECTORY
    directory.mkdir(parents=True)
    (directory / "timeline.parquet").write_bytes(b"secret-value")

    with pytest.raises(ToolError) as caught:
        list(adapter.retrieve(MANIFEST, REVISION))

    assert "secret-value" not in str(caught.value)


def test_given_detection_when_stored_then_table_and_summary(
    artifacts: FilesystemArtifactsAdapter, tmp_path: Path
) -> None:
    instances = [
        build_instance(DETECTION, CONTEXT, number) for number in (10, 9)
    ]

    DuckDBInstancesAdapter(artifacts).store(MANIFEST, DETECTION, instances)

    directory = tmp_path / get_detection_directory(
        TRACE_ID, MANIFEST_ID, DETECTION.detection_rev
    )
    rows = _read_rows(directory / "instances.parquet")
    assert [row["number"] for row in rows] == [9, 10]
    assert rows[0]["instance_id"] == instances[1].instance_id
    assert rows[0]["message_keys"] == [
        {"message_key": "1532.0", "ref": "start"},
        {"message_key": "1540.0", "ref": "end"},
    ]
    run = DetectionRun.from_json((directory / "detection.json").read_bytes())
    assert run == DETECTION
