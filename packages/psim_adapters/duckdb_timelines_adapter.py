"""UE Contexts and UE Timeline as Parquet files (SAD C.6.6)."""

from collections.abc import Iterable, Iterator, Sequence
from pathlib import PurePosixPath
from typing import Any, Final

import duckdb

from psim_adapters.parquet_file import (
    TEXT,
    connect,
    hide_text,
    write_parquet,
)
from psim_core.model import CorrelationRun, DecodeManifest, UEContext
from psim_core.model.artifact_paths import (
    CORRELATION_FILE,
    get_correlation_directory,
)
from psim_core.model.identifiers import format_message_key, parse_message_key
from psim_core.model.timeline import TimelineEntry
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts

_SCHEMA_VERSION: Final = 1
_CONTEXTS_FILE: Final = "contexts.parquet"
_TIMELINE_FILE: Final = "timeline.parquet"
_CONTEXT_COLUMNS: Final = {
    "ue": TEXT,
    "identifiers": (
        "STRUCT(kind VARCHAR, value VARCHAR, scope VARCHAR, "
        "valid_from BIGINT, valid_to BIGINT, evidence_key VARCHAR)[]"
    ),
    "first_ts": "BIGINT",
    "last_ts": "BIGINT",
    "interfaces": "STRUCT(name VARCHAR, messages UINTEGER)[]",
    "merged_from": "VARCHAR[]",
    "conflicts": "VARCHAR[]",
}
_TIMELINE_COLUMNS: Final = {
    "frame": "UINTEGER",
    "sub": "USMALLINT",
    "ue": TEXT,
    "link": TEXT,
    "strength": TEXT,
}


class DuckDBTimelinesAdapter:
    """Adapter of ForStoringTimelines."""

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        """Take the store that has the directory of each correlation."""
        self._artifacts = artifacts

    def store(
        self,
        manifest: DecodeManifest,
        run: CorrelationRun,
        contexts: Sequence[UEContext],
        timeline: Iterable[TimelineEntry],
    ) -> None:
        """Write the two tables and `correlation.json` in one operation."""
        metadata = {
            "schema_version": _SCHEMA_VERSION,
            "correlation_rev": run.correlation_rev,
        }
        path = _get_directory(manifest, run.correlation_rev)
        with self._artifacts.store_directory(path) as directory:
            write_parquet(
                directory / _CONTEXTS_FILE,
                _CONTEXT_COLUMNS,
                map(_build_context_row, contexts),
                "ue",
                metadata,
            )
            write_parquet(
                directory / _TIMELINE_FILE,
                _TIMELINE_COLUMNS,
                map(_build_entry_row, timeline),
                "frame, sub",
                metadata,
            )
            (directory / CORRELATION_FILE).write_bytes(run.to_json())

    def retrieve(
        self,
        manifest: DecodeManifest,
        correlation_rev: str,
        ue_id: str | None = None,
    ) -> Iterator[TimelineEntry]:
        """Return the timeline in the order of the message keys."""
        directory = self._artifacts.retrieve_directory(
            _get_directory(manifest, correlation_rev)
        )
        columns = ", ".join(_TIMELINE_COLUMNS)
        query = (
            f"SELECT {columns} FROM read_parquet($file) "  # noqa: S608 - fixed names
            "WHERE $ue IS NULL OR ue = $ue ORDER BY frame, sub"
        )
        with connect() as connection:
            try:
                rows = connection.execute(
                    query,
                    {"file": str(directory / _TIMELINE_FILE), "ue": ue_id},
                ).fetchall()
            except duckdb.Error as err:
                raise hide_text("read the UE Timeline", err) from None
        for frame, sub, owner, link, strength in rows:
            yield TimelineEntry.from_document(
                {
                    "message_key": format_message_key(frame, sub),
                    "ue_id": owner,
                    "link": link,
                    "strength": strength,
                }
            )


def _get_directory(
    manifest: DecodeManifest, correlation_rev: str
) -> PurePosixPath:
    return get_correlation_directory(
        manifest.inputs.trace_id, manifest.manifest_id, correlation_rev
    )


def _build_context_row(context: UEContext) -> dict[str, Any]:
    row = context.model_dump(
        mode="json", exclude={"ue_id", "correlation_rev", "interfaces"}
    )
    interfaces = [
        {"name": name, "messages": count}
        for name, count in context.interfaces.items()
    ]
    return row | {"ue": context.ue_id, "interfaces": interfaces}


def _build_entry_row(entry: TimelineEntry) -> dict[str, Any]:
    frame, sub = parse_message_key(entry.message_key)
    return {
        "frame": frame,
        "sub": sub,
        "ue": entry.ue_id,
        "link": entry.link,
        "strength": entry.strength,
    }
