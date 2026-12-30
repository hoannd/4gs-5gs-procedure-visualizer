"""Write small Parquet files that are equal for equal rows (SAD C.5.6)."""

import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Final

import duckdb

from psim_core.model.errors import ToolError

TEXT: Final = "VARCHAR"
_SORT_MEMORY: Final = "1GiB"


def write_parquet(
    target: Path,
    columns: Mapping[str, str],
    rows: Iterable[Mapping[str, Any]],
    order: str,
    metadata: Mapping[str, object],
) -> int:
    """Write the rows into a new file and return their number.

    Args:
        target: The new file. Its directory also gets temporary files, which
            are larger than the new one.
        columns: DuckDB type of each column, by its name.
        rows: Values that JSON can hold, by the name of the column.
        order: Columns that give the order of the rows, such as `frame, sub`.
        metadata: Short values without quotes, such as identifiers.

    Raises:
        ToolError: DuckDB failed. The text has no value of a row.
    """
    count = 0
    with TemporaryDirectory(prefix=".rows-", dir=target.parent) as temporary:
        source = Path(temporary, "rows.jsonl")
        with source.open("w", encoding="utf-8") as file:
            for row in rows:
                file.write(f"{json.dumps(row)}\n")
                count += 1
        _copy(source, target, columns, order, metadata)
    return count


def _copy(
    source: Path,
    target: Path,
    columns: Mapping[str, str],
    order: str,
    metadata: Mapping[str, object],
) -> None:
    types = ", ".join(f"'{name}': '{kind}'" for name, kind in columns.items())
    notes = ", ".join(f"{name}: '{value}'" for name, value in metadata.items())
    # COPY takes no parameters. The values are constants of the callers,
    # identifiers with a fixed form, and the path of a temporary directory.
    quoted = str(target).replace("'", "''")
    query = f"""
        COPY (
            SELECT * FROM read_json($rows, format = 'newline_delimited',
                                    columns = {{{types}}})
            ORDER BY {order}
        ) TO '{quoted}' (
            FORMAT parquet, COMPRESSION zstd, KV_METADATA {{{notes}}}
        )
    """  # noqa: S608 - see the comment
    # DuckDB can use a part of the disk to sort more rows than fit.
    limits = {
        "memory_limit": _SORT_MEMORY,
        "temp_directory": str(source.parent),
    }
    with connect(limits) as connection:
        try:
            connection.execute(query, {"rows": str(source)})
        except duckdb.Error as err:
            raise hide_text(f"write {target.name}", err) from None


def hide_text(action: str, err: duckdb.Error) -> ToolError:
    """Return an error without the text of DuckDB, which can show a value."""
    return ToolError(f"cannot {action}: {type(err).__name__}")


def connect(
    limits: Mapping[str, str] | None = None,
) -> duckdb.DuckDBPyConnection:
    """Open DuckDB for one query.

    The worker has no Internet, and the result must not depend on threads.

    Args:
        limits: More settings of DuckDB, for its memory and its files.
    """
    return duckdb.connect(
        config={
            **(limits or {}),
            "autoinstall_known_extensions": "false",
            "autoload_known_extensions": "false",
            "threads": "1",
        }
    )
