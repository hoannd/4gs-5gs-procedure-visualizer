from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from procrastinate.schema import SchemaManager
from sqlalchemy import Engine, inspect, text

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


def test_given_locked_package_when_compared_then_queue_schema_is_equal() -> (
    None
):
    config = build_alembic_config("")
    directory = Path(ScriptDirectory.from_config(config).dir)
    copy = directory / "procrastinate_3_12_0.sql"

    _, _, schema = copy.read_text(encoding="utf-8").partition("-- ----------\n")

    assert schema == SchemaManager.get_schema()
