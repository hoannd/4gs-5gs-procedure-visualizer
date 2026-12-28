"""Message Index as Parquet files, written and read by DuckDB (SAD C.5.6)."""

import json
from collections.abc import Iterable, Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Final

import duckdb

from psim_core.model import DecodeManifest, MessageKey, MessageRecord
from psim_core.model.artifact_paths import get_index_directory
from psim_core.model.errors import NotFoundError, ToolError
from psim_core.model.identifiers import parse_message_key
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts

_SCHEMA_VERSION: Final = 1
_PART: Final = "part-0000.parquet"
_BATCH_SIZE: Final = 1024
_TEXT: Final = "VARCHAR"
_COLUMNS: Final = {
    "frame": "UINTEGER",
    "sub": "USMALLINT",
    "parent_sub": "USMALLINT",
    "parent_frame": "UINTEGER",
    "ts": "BIGINT",
    "capture_point": "USMALLINT",
    "src_ip": _TEXT,
    "dst_ip": _TEXT,
    "src_port": "USMALLINT",
    "dst_port": "USMALLINT",
    "transport": _TEXT,
    "conn_id": _TEXT,
    "src_node": _TEXT,
    "dst_node": _TEXT,
    "interface": _TEXT,
    "protocol": _TEXT,
    "msg_type": _TEXT,
    "msg_name": _TEXT,
    "msg_code": _TEXT,
    "kind": _TEXT,
    "ids": "STRUCT(kind VARCHAR, value VARCHAR, role VARCHAR, scope VARCHAR)[]",
    "txn": _TEXT,
    "cause": _TEXT,
    "cause_class": _TEXT,
    "attrs": "STRUCT(name VARCHAR, value VARCHAR)[]",
    "cipher_state": _TEXT,
    "decode_quality": _TEXT,
    "flags": "VARCHAR[]",
    "dup_of": _TEXT,
    "retrans_of": _TEXT,
    "body_frame": "UINTEGER",
    "body_sub": "USMALLINT",
    "len": "UINTEGER",
}
_ORDER: Final = "ORDER BY frame, sub"


class DuckDBMessagesAdapter:
    """Adapter of ForIndexingMessages."""

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        """Take the store that has the directory of each index."""
        self._artifacts = artifacts

    def store(
        self, manifest: DecodeManifest, records: Iterable[MessageRecord]
    ) -> int:
        """Write the index in one operation and return its size."""
        count = 0
        with TemporaryDirectory(prefix="psim-index-") as temporary:
            rows = Path(temporary, "rows.jsonl")
            with rows.open("w", encoding="utf-8") as file:
                for record in records:
                    file.write(f"{json.dumps(_build_row(record))}\n")
                    count += 1
            with self._artifacts.store_directory(
                _get_directory(manifest)
            ) as directory:
                _write_part(rows, directory / _PART, manifest)
        return count

    def retrieve(
        self,
        manifest: DecodeManifest,
        keys: Iterable[MessageKey] | None = None,
    ) -> Iterator[MessageRecord]:
        """Return the records in the order of the trace."""
        directory = self._artifacts.retrieve_directory(_get_directory(manifest))
        files = sorted(map(str, directory.glob("part-*.parquet")))
        if not files:
            raise NotFoundError("the Message Index has no file")
        columns = ", ".join(_COLUMNS)
        query = f"SELECT {columns} FROM read_parquet($files)"  # noqa: S608 - fixed names
        parameters: dict[str, Any] = {"files": files}
        if keys is not None:
            wanted = [parse_message_key(key) for key in keys]
            parameters["frames"] = [frame for frame, _ in wanted]
            parameters["subs"] = [sub for _, sub in wanted]
            query += (
                " WHERE (frame, sub) IN (SELECT unnest($frames::UINTEGER[]), "
                "unnest($subs::USMALLINT[]))"
            )
        return _iterate_records(f"{query} {_ORDER}", parameters)


def _get_directory(manifest: DecodeManifest) -> Any:
    return get_index_directory(manifest.inputs.trace_id, manifest.manifest_id)


def _build_row(record: MessageRecord) -> dict[str, Any]:
    row = record.model_dump(mode="json")
    row["attrs"] = [
        {"name": name, "value": value} for name, value in row["attrs"].items()
    ]
    return row


def _write_part(rows: Path, target: Path, manifest: DecodeManifest) -> None:
    columns = ", ".join(
        f"'{name}': '{kind}'" for name, kind in _COLUMNS.items()
    )
    metadata = ", ".join(
        f"{name}: '{value}'"
        for name, value in {
            "schema_version": _SCHEMA_VERSION,
            "manifest_id": manifest.manifest_id,
            "adapter_rev": manifest.inputs.adapter_rev,
        }.items()
    )
    # COPY takes no parameters. The values are the constants above, two
    # identifiers with a fixed form, and the path of a temporary directory.
    quoted = str(target).replace("'", "''")
    query = f"""
        COPY (
            SELECT * FROM read_json($rows, format = 'newline_delimited',
                                    columns = {{{columns}}})
            {_ORDER}
        ) TO '{quoted}' (
            FORMAT parquet, COMPRESSION zstd, KV_METADATA {{{metadata}}}
        )
    """  # noqa: S608 - see the comment
    with _connect() as connection:
        try:
            connection.execute(query, {"rows": str(rows)})
        except duckdb.Error as err:
            raise _hide_text("write", err) from None


def _iterate_records(
    query: str, parameters: dict[str, Any]
) -> Iterator[MessageRecord]:
    with _connect() as connection:
        try:
            result = connection.execute(query, parameters)
            while rows := result.fetchmany(_BATCH_SIZE):
                for row in rows:
                    yield _build_record(dict(zip(_COLUMNS, row, strict=True)))
        except duckdb.Error as err:
            raise _hide_text("read", err) from None


def _build_record(row: dict[str, Any]) -> MessageRecord:
    row["attrs"] = {item["name"]: item["value"] for item in row["attrs"]}
    # No value and an absent field are the same in a column.
    return MessageRecord.from_document(
        {name: value for name, value in row.items() if value is not None}
    )


def _hide_text(action: str, err: duckdb.Error) -> ToolError:
    # The text of DuckDB can show a value of a row.
    return ToolError(f"cannot {action} the Message Index: {type(err).__name__}")


def _connect() -> duckdb.DuckDBPyConnection:
    # The worker has no Internet, and the result must not depend on threads.
    return duckdb.connect(
        config={
            "autoinstall_known_extensions": "false",
            "autoload_known_extensions": "false",
            "threads": "1",
        }
    )
