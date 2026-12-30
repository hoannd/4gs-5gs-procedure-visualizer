"""Message Index as Parquet files, written and read by DuckDB (SAD C.5.6)."""

from collections.abc import Iterable, Iterator
from typing import Any, Final

import duckdb

from psim_adapters.parquet_file import (
    TEXT,
    connect,
    hide_text,
    write_parquet,
)
from psim_core.model import DecodeManifest, MessageKey, MessageRecord
from psim_core.model.artifact_paths import get_index_directory
from psim_core.model.errors import NotFoundError
from psim_core.model.identifiers import parse_message_key
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts

_SCHEMA_VERSION: Final = 1
_PART: Final = "part-0000.parquet"
_BATCH_SIZE: Final = 1024
_COLUMNS: Final = {
    "frame": "UINTEGER",
    "sub": "USMALLINT",
    "parent_sub": "USMALLINT",
    "parent_frame": "UINTEGER",
    "ts": "BIGINT",
    "capture_point": "USMALLINT",
    "src_ip": TEXT,
    "dst_ip": TEXT,
    "src_port": "USMALLINT",
    "dst_port": "USMALLINT",
    "transport": TEXT,
    "conn_id": TEXT,
    "src_node": TEXT,
    "dst_node": TEXT,
    "interface": TEXT,
    "protocol": TEXT,
    "msg_type": TEXT,
    "msg_name": TEXT,
    "msg_code": TEXT,
    "kind": TEXT,
    "ids": "STRUCT(kind VARCHAR, value VARCHAR, role VARCHAR, scope VARCHAR)[]",
    "txn": TEXT,
    "cause": TEXT,
    "cause_class": TEXT,
    "attrs": "STRUCT(name VARCHAR, value VARCHAR)[]",
    "cipher_state": TEXT,
    "cipher_reason": TEXT,
    "decode_quality": TEXT,
    "flags": "VARCHAR[]",
    "dup_of": TEXT,
    "retrans_of": TEXT,
    "body_frame": "UINTEGER",
    "body_sub": "USMALLINT",
    "len": "UINTEGER",
}
_ORDER: Final = "frame, sub"


class DuckDBMessagesAdapter:
    """Adapter of ForIndexingMessages."""

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        """Take the store that has the directory of each index."""
        self._artifacts = artifacts

    def store(
        self, manifest: DecodeManifest, records: Iterable[MessageRecord]
    ) -> int:
        """Write the index in one operation and return its size."""
        with self._artifacts.store_directory(
            _get_directory(manifest)
        ) as directory:
            return write_parquet(
                directory / _PART,
                _COLUMNS,
                map(_build_row, records),
                _ORDER,
                {
                    "schema_version": _SCHEMA_VERSION,
                    "manifest_id": manifest.manifest_id,
                    "adapter_rev": manifest.inputs.adapter_rev,
                },
            )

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
        return _iterate_records(f"{query} ORDER BY {_ORDER}", parameters)


def _get_directory(manifest: DecodeManifest) -> Any:
    return get_index_directory(manifest.inputs.trace_id, manifest.manifest_id)


def _build_row(record: MessageRecord) -> dict[str, Any]:
    row = record.model_dump(mode="json")
    row["attrs"] = [
        {"name": name, "value": value} for name, value in row["attrs"].items()
    ]
    return row


def _iterate_records(
    query: str, parameters: dict[str, Any]
) -> Iterator[MessageRecord]:
    with connect() as connection:
        try:
            result = connection.execute(query, parameters)
            while rows := result.fetchmany(_BATCH_SIZE):
                for row in rows:
                    yield _build_record(dict(zip(_COLUMNS, row, strict=True)))
        except duckdb.Error as err:
            raise hide_text("read the Message Index", err) from None


def _build_record(row: dict[str, Any]) -> MessageRecord:
    row["attrs"] = {item["name"]: item["value"] for item in row["attrs"]}
    # No value and an absent field are the same in a column.
    return MessageRecord.from_document(
        {name: value for name, value in row.items() if value is not None}
    )
