from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from procrastinate.schema import SchemaManager
from sqlalchemy import Connection, Engine, inspect, text

from psim_adapters.postgres.database import (
    build_alembic_config,
    build_engine,
    is_catalog_object,
    migrate_database,
)
from psim_adapters.postgres.tables import metadata

pytestmark = pytest.mark.integration

CONSTRAINTS = text(
    "SELECT conrelid::regclass::text, conname, pg_get_constraintdef(oid) "
    "FROM pg_constraint WHERE connamespace = 'public'::regnamespace "
    "AND conrelid::regclass::text = ANY(:tables)"
)
# The name of each table in table B5-7 of the SAD.
SAD_TABLES = {
    "trace",
    "decode_manifest",
    "key_ref",
    "correlation_run",
    "detection_run",
    "ue_context",
    "procedure_instance",
    "binding",
    "binding_message",
    "annotation",
    "evidence_pack",
    "content_revision",
    "audit_event",
    "job_outcome",
}


def _read_constraints(engine: Engine) -> set[tuple[str, ...]]:
    with engine.connect() as connection:
        rows = connection.execute(
            CONSTRAINTS, {"tables": list(metadata.tables)}
        )
        return {tuple(row) for row in rows}


def test_given_empty_database_when_migrated_then_all_tables_exist(
    empty_database_url: str,
) -> None:
    engine = build_engine(empty_database_url)
    assert not inspect(engine).get_table_names()

    migrate_database(empty_database_url)
    migrate_database(empty_database_url)

    names = set(inspect(engine).get_table_names())
    engine.dispose()
    assert names >= SAD_TABLES | {"ue_identifier", "procrastinate_jobs"}


def test_given_migrated_database_when_compared_then_equals_the_model(
    engine: Engine, empty_database_url: str
) -> None:
    with engine.connect() as connection:
        context = MigrationContext.configure(
            connection, opts={"include_name": is_catalog_object}
        )
        assert compare_metadata(context, metadata) == []

    # Alembic does not compare the check constraints.
    other = build_engine(empty_database_url)
    metadata.create_all(other)
    expected = _read_constraints(other)
    other.dispose()
    assert _read_constraints(engine) == expected


def test_given_migrations_when_listed_then_one_line_without_way_back(
    database_url: str,
) -> None:
    config = build_alembic_config(database_url)
    scripts = ScriptDirectory.from_config(config)

    assert len(scripts.get_heads()) == 1
    with pytest.raises(AttributeError, match="downgrade"):
        command.downgrade(config, "-1")


def test_given_pack_of_older_version_when_migrated_then_it_has_its_trace(
    empty_database_url: str,
) -> None:
    command.upgrade(build_alembic_config(empty_database_url), "0009")
    engine = build_engine(empty_database_url)
    # The columns as they are in 0009, so without `tables.py`.
    rows: dict[str, dict[str, object]] = {
        "trace": {
            "trace_id": "t1",
            "trace_class": "lab",
            "status": "ingested",
            "capture_points": "[]",
            "first_ts": 1,
            "last_ts": 2,
            "frame_count": 1,
            "merged_sha256": "0",
        },
        "decode_manifest": {
            "manifest_id": "m1",
            "trace_id": "t1",
            "document": "{}",
            "created_by": "custodian01",
            "created_at": "2026-12-30T00:00:00Z",
        },
    }
    with engine.begin() as connection:
        # A pack needs seven more tables. The migration reads only one.
        connection.execute(text("SET session_replication_role = replica"))
        for table, values in rows.items():
            _insert(connection, table, values)
        _insert(
            connection,
            "evidence_pack",
            {
                "pack_id": "ep-1",
                "instance_id": "i1",
                "content_rev": "c0ffee1",
                "manifest_id": "m1",
                "schema_version": 1,
                "privacy_profile": "raw",
                "status": "published",
                "prepared_by": "custodian01",
                "approved_by": "reviewer02",
                "approved_at": "2026-12-30T00:00:00Z",
            },
        )

    migrate_database(empty_database_url)

    with engine.connect() as connection:
        query = text("SELECT trace_id FROM evidence_pack")
        assert connection.scalar(query) == "t1"
    engine.dispose()


def _insert(
    connection: Connection, table: str, values: dict[str, object]
) -> None:
    names = ", ".join(values)
    places = ", ".join(f":{name}" for name in values)
    statement = f"INSERT INTO {table} ({names}) VALUES ({places})"  # noqa: S608 - names of this test
    connection.execute(text(statement), values)


def test_given_locked_package_when_compared_then_queue_schema_is_equal() -> (
    None
):
    config = build_alembic_config("")
    directory = Path(ScriptDirectory.from_config(config).dir)
    copy = directory / "procrastinate_3_12_0.sql"

    _, _, schema = copy.read_text(encoding="utf-8").partition("-- ----------\n")

    assert schema == SchemaManager.get_schema()
