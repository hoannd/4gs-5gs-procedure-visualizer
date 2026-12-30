"""Delete a trace with the command, on real files, catalog and queue."""

import json
import os
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, Final

import pytest
from sqlalchemy import Connection, Engine, insert, select, text
from typer.testing import CliRunner, Result

from psim_adapters.filesystem.atomic_store import AtomicStore
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_keys_adapter import (
    FilesystemKeysAdapter,
)
from psim_adapters.filesystem.filesystem_pseudonym_secrets_adapter import (
    FilesystemPseudonymSecretsAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.pipeline_factory import (
    KEYS_DIRECTORY,
    PSEUDONYMS_DIRECTORY,
)
from psim_adapters.postgres import tables
from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_audit_events_adapter import (
    PostgresAuditEventsAdapter,
)
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.postgres.postgres_reviewer_adapter import (
    PostgresReviewerAdapter,
)
from psim_adapters.procrastinate_jobs_adapter import (
    ProcrastinateJobsAdapter,
    open_jobs_adapter,
)
from psim_adapters.test.database.temporary_database import create_database
from psim_cli.main import app
from psim_core.model.access import TracePerson
from psim_core.model.artifact_paths import get_ingest_report_path
from psim_core.model.catalog import SavedTopology
from psim_core.model.decode_manifest import KeyReference
from psim_core.model.errors import ConflictError, PsimError
from psim_core.model.jobs import JobId, JobOutcome, JobRequest
from psim_core.model.review import ReviewPerson
from psim_core.model.trace_reports import ProbeReference
from psim_core.model.vocabulary import (
    KeyKind,
    PrivacyProfile,
    Role,
    Stage,
    TraceClass,
)
from psim_core.publication.publication_pointers import PublicationPointers
from psim_core.test.catalog_samples import CREATED_AT
from psim_core.test.evidence_stages import (
    build_fake_stages,
    store_content,
)
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST
from psim_core.test.signalling_samples import build_topology

pytestmark = pytest.mark.integration

TRACE_ID: Final = INPUTS.trace_id
MANIFEST_ID: Final = PLAIN_MANIFEST.manifest_id
REVISIONS: Final = ("c0ffee111111", "c0ffee222222", "c0ffee333333")
VARIANT: Final = "4g/3a"
KEY_ID: Final = "k-1"
# S1 has no trace in its request.
INGEST_JOB: Final = JobId(900)
# More than the command has, so that a mistake does not run for ever.
STEPS_MAX: Final = 60
# What stays of a trace. Everything else is empty.
TABLES_LEFT: Final = {
    "trace",
    "evidence_pack",
    "audit_event",
    "content_revision",
    "reviewer_account",
}


class StoppedError(Exception):
    """The program stops here."""


class Stopper:
    """Count the steps that delete or change something, and stop at one."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self._left: int | None = None
        for owner, name in (
            (AtomicStore, "remove"),
            (AtomicStore, "write_file"),
            (PostgresAuditEventsAdapter, "store"),
            (PostgresCatalogEntriesAdapter, "store_pack_status"),
            (PostgresCatalogEntriesAdapter, "remove_job_outcome"),
            (PostgresCatalogEntriesAdapter, "purge_trace"),
            (ProcrastinateJobsAdapter, "cancel"),
            (ProcrastinateJobsAdapter, "remove"),
        ):
            monkeypatch.setattr(owner, name, self._wrap(getattr(owner, name)))

    def _wrap(self, method: Callable[..., Any]) -> Callable[..., Any]:
        def run(*args: Any, **options: Any) -> Any:
            if self._left == 0:
                raise StoppedError
            if self._left is not None:
                self._left -= 1
            return method(*args, **options)

        return run

    def purge(self, steps: int) -> bool:
        """Do a number of steps. Return True when that was the command."""
        self._left = steps
        try:
            result = _purge()
        finally:
            self._left = None
        if result.exception is None:
            return True
        assert isinstance(result.exception, StoppedError), result.output
        return False


@pytest.fixture(scope="module")
def server_url() -> str:
    url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not url:
        pytest.fail("start these tests with `make test-database`")
    return url


class _World:
    def __init__(self, data: Path, url: str) -> None:
        self.data = data
        self.url = url
        self.engine = build_engine(url)
        # A published pack with false values, and one with real values.
        self.kept = self.raw = ""

    def fill(self) -> None:
        """Give the trace a row in each table, and a file of each kind."""
        artifacts = FilesystemArtifactsAdapter(self.data)
        entries = PostgresCatalogEntriesAdapter(self.engine)
        stages = build_fake_stages(self.data, artifacts, entries)
        stages.secrets = FilesystemPseudonymSecretsAdapter(
            self.data / PSEUDONYMS_DIRECTORY
        )
        upload = self.data / "upload.pcapng"
        upload.write_bytes(b"packets")
        traces = FilesystemTracesAdapter(self.data / "vault")
        traces.store(TRACE_ID, upload, [upload])
        traces.store_derived(TRACE_ID, MANIFEST_ID, upload)
        upload.unlink()
        artifacts.store(get_ingest_report_path(TRACE_ID), b"{}")
        FilesystemKeysAdapter(self.data / KEYS_DIRECTORY).store(KEY_ID, b"key")
        entries.store_key_reference(
            KeyReference(
                key_id=KEY_ID,
                kind=KeyKind.TLS_KEYLOG,
                scope={"trace": TRACE_ID},
            )
        )

        packs = []
        instance_id = stages.find_instance(MANIFEST_ID)
        for revision in REVISIONS:
            store_content(artifacts, revision)
            stages.prepare_pack(MANIFEST_ID, revision)
            packs.append(stages.approve_pack(instance_id, content_rev=revision))
            # The third pack waits for its publication.
            if len(packs) < len(REVISIONS):
                stages.publish_pack(packs[-1])
        kept, raw, _ = packs
        self._make_raw(artifacts, raw)

        entries.store_trace_person(
            TRACE_ID,
            TracePerson(
                subject="custodian01",
                role=Role.TRACE_CUSTODIAN,
                since=CREATED_AT,
            ),
        )
        entries.store_probe_reference(
            TRACE_ID, ProbeReference(probe_key="4" * 12, draft_key="5" * 12)
        )
        entries.store_topology(
            SavedTopology(
                topology=build_topology(),
                saved_by="custodian01",
                saved_at=CREATED_AT,
            )
        )
        self._store_other_rows(instance_id)
        with open_jobs_adapter(self.url) as jobs:
            job_id = jobs.enqueue(
                JobRequest(stage=Stage.PROBE, trace_id=TRACE_ID)
            )
        entries.store_job_outcome(JobOutcome(job_id=job_id, result="x"))
        entries.store_job_outcome(
            JobOutcome(job_id=INGEST_JOB, result=TRACE_ID)
        )
        self.kept, self.raw = kept, raw

    def _store_other_rows(self, instance_id: str) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                insert(tables.decode_manifest_key).values(
                    manifest_id=MANIFEST_ID, key_id=KEY_ID
                )
            )
            # Nothing writes this table yet.
            connection.execute(
                insert(tables.annotation).values(
                    instance_id=instance_id,
                    target="s1",
                    body="x",
                    origin="human",
                    status="draft",
                    evidence_keys=[],
                    author="custodian01",
                    created_at=CREATED_AT,
                )
            )
        # An account of the installation, not data of the trace.
        PostgresReviewerAdapter(self.engine).store(
            ReviewPerson(subject="reviewer02"), CREATED_AT
        )

    def _make_raw(
        self, artifacts: FilesystemArtifactsAdapter, pack_id: str
    ) -> None:
        """Change a pack into one of the version 0.1.0."""
        pointers = PublicationPointers(artifacts)
        index = pointers.read_index()
        assert index
        variant = index.variants[VARIANT]
        changed = variant.model_copy(
            update={
                "packs": tuple(
                    item.model_copy(
                        update={"privacy_profile": PrivacyProfile.RAW}
                    )
                    if item.pack_id == pack_id
                    else item
                    for item in variant.packs
                )
            }
        )
        pointers.move(
            index.model_copy(
                update={"variants": {**index.variants, VARIANT: changed}}
            ),
            REVISIONS[0],
        )
        with self.engine.begin() as connection:
            connection.execute(
                tables.evidence_pack.update()
                .where(tables.evidence_pack.c.pack_id == pack_id)
                .values(privacy_profile=PrivacyProfile.RAW)
            )

    def count_rows(self) -> dict[str, int]:
        with self.engine.connect() as connection:
            return {
                name: _count(connection, name)
                for name in tables.metadata.tables
            }

    def list_files(self) -> list[str]:
        """List the files, without the lock files that have no data."""
        return sorted(
            str(path.relative_to(self.data))
            for path in self.data.rglob("*")
            if path.is_file() and ".locks" not in path.parts
        )

    def check_only_kept_pack_left(self) -> None:
        rows = self.count_rows()
        assert {name for name, count in rows.items() if count} == TABLES_LEFT
        assert (rows["trace"], rows["evidence_pack"]) == (1, 1)
        with self.engine.connect() as connection:
            assert connection.scalar(select(tables.trace.c.status)) == "purged"
            pack = connection.execute(select(tables.evidence_pack)).one()
            assert _count(connection, "procrastinate_jobs") == 0
        assert (pack.pack_id, pack.status) == (self.kept, "published")
        assert pack.supersedes is None

        # The builds of the content are not data of a trace.
        others = [
            name
            for name in self.list_files()
            if f"/{self.kept}/" not in name
            and not name.startswith(("publish/scenario/", "publish/spec/"))
        ]
        assert others == ["publish/current.json", "publish/evidence/index.json"]
        text_of_index = (
            self.data / "publish" / "evidence" / "index.json"
        ).read_text(encoding="utf-8")
        assert self.kept in text_of_index
        assert self.raw not in text_of_index


@pytest.fixture
def build_world(
    tmp_path: Path, server_url: str, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Callable[[], _World]]:
    opened: list[tuple[_World, Iterator[str]]] = []

    def build() -> _World:
        source = iter(create_database(server_url))
        url = next(source)
        migrate_database(url)
        data = tmp_path / str(len(opened))
        data.mkdir()
        world = _World(data, url)
        opened.append((world, source))
        world.fill()
        monkeypatch.setenv("PSIM_DATABASE_URL", url)
        monkeypatch.setenv("PSIM_DATA_DIR", str(data))
        return world

    yield build
    for world, source in opened:
        world.engine.dispose()
        next(source, None)


def _count(connection: Connection, table: str) -> int:
    query = text(f"SELECT count(*) FROM {table}")  # noqa: S608 - names of the model
    return int(connection.execute(query).scalar_one())


def _purge(*options: str) -> Result:
    return CliRunner().invoke(
        app,
        (
            "trace",
            "purge",
            TRACE_ID,
            "--reason=the project ended",
            "--by=custodian01",
            *(options or ("--yes",)),
        ),
    )


def _list_purge_events(engine: Engine) -> list[Any]:
    events = PostgresAuditEventsAdapter(engine).retrieve_all()
    return [
        event.content
        for event in events
        if event.content["action"] == "purge_trace"
    ]


def test_given_trace_in_each_table_when_purged_then_only_pack_and_audit_left(
    build_world: Callable[[], _World],
) -> None:
    world = build_world()
    # A new table fails here. Fill it above, and delete its rows in
    # `trace_rows.py`.
    empty = {name for name, count in world.count_rows().items() if not count}
    assert empty <= {"audit_event"}

    result = _purge()

    assert result.exit_code == 0, result.output
    assert result.stdout.strip() == TRACE_ID
    world.check_only_kept_pack_left()
    (event,) = _list_purge_events(world.engine)
    assert (event["actor"], event["actor_role"]) == (
        "custodian01",
        "trace_custodian",
    )
    assert event["details"] == {
        "trace_class": TraceClass.LAB,
        "keys": 1,
        "removed_packs": 2,
        "kept_packs": 1,
    }

    # A second run is no error, and the log gets no event.
    files = world.list_files()
    result = _purge()
    assert (result.exit_code, result.stdout.strip()) == (0, TRACE_ID)
    assert "deleted already" in result.stderr
    assert world.list_files() == files
    assert len(_list_purge_events(world.engine)) == 1
    assert CliRunner().invoke(app, ("audit", "verify")).exit_code == 0


def test_given_purge_when_stopped_at_any_step_then_same_command_continues(
    build_world: Callable[[], _World], monkeypatch: pytest.MonkeyPatch
) -> None:
    stopper = Stopper(monkeypatch)
    steps, is_complete = 0, False
    while not is_complete:
        assert steps < STEPS_MAX
        world = build_world()

        is_complete = stopper.purge(steps)

        if not is_complete:
            with world.engine.connect() as connection:
                status = connection.scalar(select(tables.trace.c.status))
            assert status != "purged"
        assert _purge().exit_code == 0
        world.check_only_kept_pack_left()
        assert _purge().exit_code == 0
        world.check_only_kept_pack_left()
        steps += 1
    # The audit log, the raw pack, the secrets, the files and the rows.
    assert steps > 10


def test_given_no_answer_when_purged_then_everything_stays(
    build_world: Callable[[], _World],
) -> None:
    world = build_world()
    before = (world.count_rows(), world.list_files())

    result = _purge("--by=custodian01")

    assert result.exit_code == 1
    assert f"packs that go: {world.raw}" in result.stderr
    assert f"packs that stay: {world.kept}" in result.stderr
    assert (world.count_rows(), world.list_files()) == before


def test_given_purged_trace_when_worked_on_then_refused(
    build_world: Callable[[], _World], tmp_path: Path
) -> None:
    world = build_world()
    assert _purge().exit_code == 0
    key_log = tmp_path / "keys.log"
    key_log.write_text(json.dumps("x"), encoding="utf-8")

    for arguments in (
        ("key", "add-tls", TRACE_ID, str(key_log), "--key-id=k-2"),
        ("key", "renew-pseudonyms", TRACE_ID, "--reason=x"),
    ):
        result = CliRunner().invoke(app, arguments)
        assert isinstance(result.exception, PsimError), result.output
        assert isinstance(result.exception, ConflictError)
    world.check_only_kept_pack_left()
