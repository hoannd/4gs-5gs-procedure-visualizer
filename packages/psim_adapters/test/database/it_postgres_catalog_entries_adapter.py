from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from sqlalchemy import Engine, func, select

from psim_adapters.postgres.database import build_engine
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.postgres.tables import detection_run
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    TemporaryError,
)
from psim_core.test.catalog_entries_contract import (
    CONTEXT,
    CORRELATION,
    DETECTION,
    INSTANCE,
    CatalogEntriesContract,
    store_instance,
    store_manifest,
)
from psim_core.test.catalog_samples import (
    CONTENT,
    TRACE_ID,
    build_correlation,
    build_detection,
)

pytestmark = pytest.mark.integration


class TestPostgresCatalogEntriesAdapter(CatalogEntriesContract):
    @pytest.fixture
    def entries(self, engine: Engine) -> PostgresCatalogEntriesAdapter:
        return PostgresCatalogEntriesAdapter(engine)

    def test_given_parallel_detections_when_stored_then_one_is_current(
        self, entries: PostgresCatalogEntriesAdapter, engine: Engine
    ) -> None:
        store_instance(entries)
        runs = [build_detection(CORRELATION, f"{n:012d}") for n in range(8)]

        with ThreadPoolExecutor() as pool:
            list(pool.map(lambda run: entries.store_detection(run, []), runs))

        query = select(func.count()).select_from(detection_run)
        with engine.connect() as connection:
            assert connection.scalar(query) == 9
            current = query.where(detection_run.c.is_current)
            assert connection.scalar(current) == 1

    def test_given_same_content_when_stored_in_parallel_then_one_stays(
        self, entries: PostgresCatalogEntriesAdapter
    ) -> None:
        builds = [
            CONTENT.model_copy(
                update={"built_at": CONTENT.built_at + timedelta(seconds=n)}
            )
            for n in range(8)
        ]

        with ThreadPoolExecutor() as pool:
            list(pool.map(entries.store_content_revision, builds))

        assert entries.retrieve_content_revision("c0ffee1") in builds

    def test_given_run_when_other_children_stored_then_conflict(
        self, entries: PostgresCatalogEntriesAdapter
    ) -> None:
        store_instance(entries)

        with pytest.raises(ConflictError):
            entries.store_detection(DETECTION, [])
        with pytest.raises(ConflictError):
            entries.store_correlation(CORRELATION, [])

    def test_given_entity_of_other_run_when_stored_then_refused(
        self, entries: PostgresCatalogEntriesAdapter
    ) -> None:
        store_manifest(entries)

        with pytest.raises(InputDataError):
            entries.store_correlation(build_correlation("4" * 12), [CONTEXT])

    def test_given_missing_parent_instance_when_stored_then_nothing_stays(
        self, entries: PostgresCatalogEntriesAdapter
    ) -> None:
        store_manifest(entries)
        entries.store_correlation(CORRELATION, [CONTEXT])
        orphan = INSTANCE.model_copy(
            update={"parent": f"{INSTANCE.instance_id}99"}
        )

        with pytest.raises(ConflictError) as caught:
            entries.store_detection(DETECTION, [orphan])

        assert INSTANCE.instance_id not in str(caught.value)
        assert not entries.retrieve_instances(DETECTION.detection_rev)


def test_given_no_server_when_read_then_temporary_error() -> None:
    engine = build_engine("postgresql://nobody@127.0.0.1:1/none")

    with pytest.raises(TemporaryError):
        PostgresCatalogEntriesAdapter(engine).retrieve_trace(TRACE_ID)


def test_given_password_when_engine_printed_then_hidden() -> None:
    engine = build_engine("postgresql://user:hidden-value@localhost/none")

    assert "hidden-value" not in repr(engine)
