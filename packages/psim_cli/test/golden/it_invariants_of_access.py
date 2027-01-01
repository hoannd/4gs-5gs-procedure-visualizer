"""The rows Quyền and Audit of table G3-2, on the real audit log."""

from collections.abc import Callable, Iterator
from functools import partial
from pathlib import Path
from typing import Final, NamedTuple

import pytest
from sqlalchemy import Engine

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.pipeline_factory import build_access_guard
from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_audit_events_adapter import (
    PostgresAuditEventsAdapter,
)
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.system_time_adapter import SystemTimeAdapter
from psim_adapters.test.database.temporary_database import create_database
from psim_cli.test.golden.golden_run import (
    CONTENT_REV,
    GOLDEN,
    LEVEL_OF_INSTANCES,
    GoldenRun,
    run_pipeline,
    run_psim,
)
from psim_core.access.audit_chain import check_chain
from psim_core.binding.usecases.queue_binding_use_case import (
    QueueBindingUseCase,
)
from psim_core.correlation.usecases.queue_correlation_use_case import (
    QueueCorrelationUseCase,
)
from psim_core.decoding.usecases.queue_decipher_use_case import (
    QueueDecipherUseCase,
)
from psim_core.decoding.usecases.save_topology_use_case import (
    SaveTopologyUseCase,
)
from psim_core.detection.usecases.queue_detection_use_case import (
    QueueDetectionUseCase,
)
from psim_core.intake.usecases.cancel_job_use_case import CancelJobUseCase
from psim_core.intake.usecases.record_uploader_use_case import (
    RecordUploaderUseCase,
)
from psim_core.model import TopologyMap
from psim_core.model.access import Action, TraceAccess
from psim_core.model.artifact_paths import MANIFEST_FILE, PACK_FILE
from psim_core.model.audit import AuditEvent, AuditObject, Caller
from psim_core.model.errors import AccessDeniedError
from psim_core.model.identifiers import TraceId
from psim_core.model.jobs import Identity, Requester
from psim_core.model.vocabulary import (
    ActorMethod,
    AuditObjectKind,
    AuditResult,
    ReviewCheck,
    Role,
    TraceClass,
)
from psim_core.publication.usecases.read_pack_file_use_case import (
    ReadPackFileUseCase,
)
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter
from psim_core.test.role_matrix import COLUMNS, ROWS, TABLE
from psim_core.test.sad_contract import load_sad_table

pytestmark = pytest.mark.integration

KEY_LOG: Final = GOLDEN / "long/5g/sbi-tls/keys/sslkeylog.txt"
VARIANT: Final = "4g/3a"
REVISION: Final = f"--content-rev={CONTENT_REV}"
CUSTODIAN: Final = "--by=custodian01"
REVIEWER: Final = "--by=reviewer02"
ADMIN: Final = "--by=admin03"
CLAIM: Final = "claim_reviewer_role"
# People write no comments before R2, and nothing else of this group is there.
LATER_GROUPS: Final = {"Chú thích"}


@pytest.fixture
def engine(server_url: str) -> Iterator[Engine]:
    for url in create_database(server_url):
        migrate_database(url)
        engine = build_engine(url)
        yield engine
        engine.dispose()


def _build_caller(name: str, *roles: Role) -> Caller:
    return Caller(
        identity=Identity(
            subject=name,
            name=name,
            roles=frozenset(roles),
            raw_permission=True,
        ),
        method=ActorMethod.CLI,
    )


@pytest.mark.invariant("Quyền")
def test_given_each_cell_when_called_then_allowed_or_refused_with_event(
    engine: Engine,
) -> None:
    """Each use case asks this guard, and so does each way into PSIM.

    `apps/api/test/test_api.py` calls each endpoint without the right.
    """
    guard = build_access_guard(engine)
    log = PostgresAuditEventsAdapter(engine)
    # The person is on both lists, so only the role decides.
    people = frozenset({"alice"})
    access = TraceAccess(
        trace_id=TraceId(TRACE_ID),
        trace_class=TraceClass.REAL,
        custodians=people,
        reviewers=people,
    )
    target = AuditObject(kind=AuditObjectKind.TRACE, object_id=TRACE_ID)
    refused = []
    allowed = set()
    for row, actions in ROWS.items():
        for action in actions:
            for column, role in COLUMNS.items():
                caller = _build_caller("alice", role)
                if TABLE[row][column].startswith("Có"):
                    requester = guard.check(caller, action, target, access)
                    assert requester.role is role
                    allowed.add(action)
                else:
                    with pytest.raises(AccessDeniedError):
                        guard.check(caller, action, target, access)
                    refused.append(action.value)

    assert allowed == {item for actions in ROWS.values() for item in actions}
    events = list(log.retrieve_all())
    # One event for each refusal, in the same order, and no other event.
    assert [event.content["action"] for event in events] == refused
    assert {
        (event.content["actor"], event.content["result"]) for event in events
    } == {("alice", AuditResult.DENIED.value)}
    assert check_chain(events).breaks == ()


class _Operation(NamedTuple):
    """Something that a person does, and its group in table E5-6."""

    group: str
    run: Callable[[], object]
    actions: tuple[str, ...]


class _People:
    """Do each operation of table E5-6 on one golden trace."""

    def __init__(self, run: GoldenRun, engine: Engine, place: Path) -> None:
        self._run = run
        self._place = place
        self._entries = PostgresCatalogEntriesAdapter(engine)
        self._artifacts = FilesystemArtifactsAdapter(run.data_dir)
        self._jobs = FakeJobsAdapter()
        self._guard = build_access_guard(engine)
        self._time = SystemTimeAdapter()
        self._custodian = _build_caller("custodian01", Role.TRACE_CUSTODIAN)
        (path,) = run.data_dir.glob(f"evidence/*/*/{MANIFEST_FILE}")
        self._manifest_id = path.parent.name
        self._trace_id = path.parent.parent.name
        self._topology = TopologyMap.from_json(
            path.with_name("topology.json").read_bytes()
        )
        (self._instance,) = (
            item for item in run.instances or () if item.variant_key == VARIANT
        )
        self._new_instance = ""
        self._packs: list[str] = []

    def list_operations(self) -> Iterator[_Operation]:
        """Return the operations in an order that works."""
        started = (Action.RUN_PIPELINE.value,)
        queue = (self._jobs, self._entries, self._guard)
        yield _Operation("Trace", self._upload, ("upload_trace",))
        yield _Operation("Key", self._add_key, ("manage_keys",))
        yield _Operation(
            "Topology",
            lambda: SaveTopologyUseCase(
                self._entries, self._guard, self._time
            ).execute(self._topology, self._custodian),
            ("save_topology",),
        )
        for group, keys in (("Giải mã", ()), ("Key", ("k-9",))):
            yield _Operation(
                group,
                partial(
                    QueueDecipherUseCase(*queue).execute,
                    self._topology,
                    keys,
                    (),
                    self._custodian,
                ),
                started,
            )
        for use_case in (QueueCorrelationUseCase, QueueDetectionUseCase):
            yield _Operation(
                "Tương quan, phát hiện",
                partial(
                    use_case(*queue).execute,
                    self._manifest_id,
                    self._custodian,
                ),
                started,
            )
        yield _Operation(
            "Giải mã",
            lambda: CancelJobUseCase(*queue).execute(
                min(self._jobs.jobs), self._custodian
            ),
            ("cancel_job",),
        )
        yield _Operation(
            "Nội dung",
            lambda: self._psim("content", "activate", CONTENT_REV, ADMIN),
            ("activate_content",),
        )
        yield _Operation("Binding", self._queue_binding, started)
        yield _Operation("Binding", self._add_instance, ("create_instance",))
        yield from self._list_decisions()
        yield from self._list_admin_operations()

    def _list_decisions(self) -> Iterator[_Operation]:
        first = self._instance.instance_id
        submitted = ("submit_review",)
        yield _Operation("Review", lambda: self._submit(first), submitted)
        # The first decision makes this account the reviewer.
        yield _Operation(
            "Reviewer", lambda: self._return(first), (CLAIM, "return_review")
        )
        yield _Operation("Review", lambda: self._submit(first), submitted)
        yield _Operation(
            "Review",
            lambda: self._approve(
                first, "--privacy-profile=raw", "--reason=a test of the lab"
            ),
            ("choose_raw_profile", "approve_pack"),
        )
        yield _Operation("Truy cập", self._open_raw_pack, ("view_raw_pack",))
        yield _Operation(
            "Review", lambda: self._return(first), ("return_review",)
        )
        # The second one is the instance that a person added.
        for instance_id in (first, self._new_instance):
            yield _Operation(
                "Review",
                partial(self._submit, instance_id),
                submitted,
            )
            yield _Operation(
                "Review",
                partial(self._approve, instance_id),
                ("approve_pack",),
            )
            yield _Operation(
                "Pack",
                lambda: self._psim("publish", self._packs[-1], REVIEWER),
                ("publish_pack",),
            )
        for command, action in (
            ("set-default", "set_default_pack"),
            ("export", "export_packs"),
            ("withdraw", "withdraw_pack"),
        ):
            yield _Operation(
                "Pack",
                partial(self._change_pack, command),
                (action,),
            )

    def _list_admin_operations(self) -> Iterator[_Operation]:
        yield _Operation(
            "Reviewer",
            lambda: self._psim(
                "reviewer", "change", "reviewer09", "--reason=a test", ADMIN
            ),
            ("change_reviewer",),
        )
        yield _Operation(
            "Vận hành", self._back_up, ("back_up_data", "close_backup")
        )
        yield _Operation("Vận hành", self._restore, ("restore_data",))
        yield _Operation(
            "Trace",
            lambda: self._psim(
                "trace", "purge", self._trace_id, "--yes", "--reason=x", ADMIN
            ),
            ("purge_trace",),
        )

    def _psim(self, *arguments: str) -> str:
        return run_psim(self._run.environment, *arguments)

    def _upload(self) -> None:
        RecordUploaderUseCase(self._entries, self._guard, self._time).execute(
            self._trace_id,
            Requester(
                subject="custodian01",
                role=Role.TRACE_CUSTODIAN,
                method=ActorMethod.OIDC,
            ),
            1,
        )

    def _add_key(self) -> None:
        self._psim(
            "key",
            "add-tls",
            self._trace_id,
            str(KEY_LOG),
            "--key-id=k-9",
            "--added-by=custodian01",
        )

    def _queue_binding(self) -> None:
        QueueBindingUseCase(
            self._jobs,
            FilesystemContentAdapter(self._run.data_dir),
            self._entries,
            self._artifacts,
            self._guard,
        ).execute(self._instance.instance_id, CONTENT_REV, self._custodian)

    def _add_instance(self) -> None:
        item = self._instance
        # Another start makes it another run, so its pack replaces no pack.
        self._new_instance = self._psim(
            "instance",
            "add",
            item.ue_id,
            f"--variant={VARIANT}",
            f"--start={item.t_start - 1}",
            f"--end={item.t_end}",
            CUSTODIAN,
        )

    def _submit(self, instance_id: str) -> None:
        # These two are steps of the program, and make no event.
        self._psim("bind", instance_id, REVISION)
        self._psim("detail", instance_id)
        self._psim("review", "submit", instance_id, REVISION, CUSTODIAN)

    def _return(self, instance_id: str) -> None:
        self._psim(
            "review", "return", instance_id, REVISION, "--comment=x", REVIEWER
        )

    def _approve(self, instance_id: str, *options: str) -> None:
        self._packs.append(
            self._psim(
                "review",
                "approve",
                instance_id,
                REVISION,
                *(f"--check={check}" for check in ReviewCheck),
                *options,
                REVIEWER,
            )
        )

    def _open_raw_pack(self) -> None:
        ReadPackFileUseCase(
            self._entries, self._artifacts, self._guard
        ).execute(
            self._packs[-1],
            PACK_FILE,
            _build_caller("reviewer02", Role.REVIEWER),
        )

    def _change_pack(self, command: str) -> None:
        pack_id = self._packs[-1]
        arguments = [pack_id]
        if command == "export":
            site = self._place / "app/site"
            site.mkdir(parents=True)
            (site / "index.html").write_text("<!doctype html>")
            arguments = [
                str(self._place / "copy.zip"),
                f"--app-dir={site.parent}",
                f"--pack={pack_id}",
            ]
        if command == "withdraw":
            arguments.append("--reason=x")
        self._psim("pack", command, *arguments, REVIEWER)

    def _back_up(self) -> None:
        waiting = self._place / "backup/waiting"
        waiting.mkdir(parents=True)
        # `it_backup_command.py` has the real dump of PostgreSQL.
        (waiting / "psim.dump").write_text("the dump")
        (waiting / "audit-anchor").write_text("")
        self._psim("backup", str(waiting.parent), ADMIN)

    def _restore(self) -> None:
        backup = self._place / "backup"
        (directory,) = (backup / "backups").iterdir()
        self._psim(
            "restore", "check", str(backup), f"--backup={directory.name}", ADMIN
        )


@pytest.mark.invariant("Audit")
def test_given_each_operation_when_done_then_one_event_and_whole_chain(
    tmp_path: Path, server_url: str, content: Path
) -> None:
    for run in run_pipeline(
        GOLDEN / "lab" / VARIANT,
        tmp_path / "data",
        server_url,
        last_level=LEVEL_OF_INSTANCES,
        bound_variants=(VARIANT,),
        content=content,
    ):
        engine = build_engine(run.environment["PSIM_DATABASE_URL"])
        try:
            _check_operations(run, engine, tmp_path)
        finally:
            engine.dispose()


def _check_operations(run: GoldenRun, engine: Engine, place: Path) -> None:
    log = PostgresAuditEventsAdapter(engine)
    groups = set()
    known: list[AuditEvent] = list(log.retrieve_all())
    # The stages of the program are no operations of a person.
    assert known == []
    for operation in _People(run, engine, place).list_operations():
        operation.run()

        events = list(log.retrieve_all())
        assert events[: len(known)] == known
        new = [event.content for event in events[len(known) :]]
        assert [item["action"] for item in new] == list(operation.actions)
        assert {item["result"] for item in new} == {AuditResult.OK.value}
        groups.add(operation.group)
        known = events

    assert groups | LATER_GROUPS == {
        row["Nhóm"] for row in load_sad_table("E05", "Bảng E5-6")
    }
    assert check_chain(known).breaks == ()
    answer = run_psim(run.environment, "audit", "verify")
    assert answer == f"{known[-1].seq}:{known[-1].hash}"
