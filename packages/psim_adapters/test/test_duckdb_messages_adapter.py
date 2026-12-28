from pathlib import Path

import duckdb
import pytest

from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_core.model import MessageRecord
from psim_core.model.artifact_paths import get_index_directory
from psim_core.model.errors import NotFoundError, ToolError
from psim_core.test.pipeline_samples import PLAIN_MANIFEST, build_records

INDEX = get_index_directory(
    PLAIN_MANIFEST.inputs.trace_id, PLAIN_MANIFEST.manifest_id
)
PART = "part-0000.parquet"


@pytest.fixture
def adapter(tmp_path: Path) -> DuckDBMessagesAdapter:
    return DuckDBMessagesAdapter(FilesystemArtifactsAdapter(tmp_path))


def test_given_records_when_stored_then_same_records_in_trace_order(
    adapter: DuckDBMessagesAdapter,
) -> None:
    first, second, third = build_records()
    first = first.model_copy(
        update={
            "parent_frame": 1500,
            "body_sub": 2,
            "attrs": {"b": "1", "a": ""},
        }
    )

    count = adapter.store(PLAIN_MANIFEST, [third, second, first])

    assert count == 3
    assert list(adapter.retrieve(PLAIN_MANIFEST)) == [first, second, third]


def test_given_keys_when_retrieved_then_only_those_records(
    adapter: DuckDBMessagesAdapter,
) -> None:
    adapter.store(PLAIN_MANIFEST, build_records())

    found = adapter.retrieve(PLAIN_MANIFEST, ["1540.0", "1532.1", "9.9"])

    assert [record.key for record in found] == ["1532.1", "1540.0"]
    assert list(adapter.retrieve(PLAIN_MANIFEST, [])) == []


def test_given_every_field_of_the_record_when_stored_then_a_column(
    adapter: DuckDBMessagesAdapter, tmp_path: Path
) -> None:
    adapter.store(PLAIN_MANIFEST, build_records())

    file = str(tmp_path / INDEX / PART)
    with duckdb.connect() as connection:
        columns = connection.execute(
            "SELECT * FROM read_parquet(?) LIMIT 0", [file]
        ).description
        metadata = connection.execute(
            "SELECT decode(key), decode(value) FROM parquet_kv_metadata(?)",
            [file],
        ).fetchall()
    assert columns
    assert {column[0] for column in columns} == set(MessageRecord.model_fields)
    assert {
        "schema_version": "1",
        "manifest_id": PLAIN_MANIFEST.manifest_id,
    }.items() <= dict(metadata).items()


def test_given_empty_trace_when_stored_then_empty_index(
    adapter: DuckDBMessagesAdapter,
) -> None:
    assert adapter.store(PLAIN_MANIFEST, []) == 0
    assert list(adapter.retrieve(PLAIN_MANIFEST)) == []


def test_given_missing_or_broken_file_when_read_then_error_without_data(
    adapter: DuckDBMessagesAdapter, tmp_path: Path
) -> None:
    with pytest.raises(NotFoundError):
        list(adapter.retrieve(PLAIN_MANIFEST))
    directory = tmp_path / INDEX
    directory.mkdir(parents=True)
    with pytest.raises(NotFoundError):
        list(adapter.retrieve(PLAIN_MANIFEST))
    (directory / PART).write_bytes(b"secret-value")

    with pytest.raises(ToolError) as caught:
        list(adapter.retrieve(PLAIN_MANIFEST))

    assert "secret-value" not in str(caught.value)
