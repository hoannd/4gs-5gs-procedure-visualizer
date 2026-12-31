"""Rules of the deletion of a trace."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from psim_core.model.access import TracePerson
from psim_core.model.artifact_paths import (
    get_ingest_report_path,
    get_pack_directory,
    get_published_pack_directory,
)
from psim_core.model.decode_manifest import KeyReference
from psim_core.model.errors import (
    AccessDeniedError,
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.jobs import JobId, JobOutcome, JobRequest
from psim_core.model.vocabulary import (
    AuditResult,
    JobState,
    KeyKind,
    PackStatus,
    PrivacyProfile,
    Role,
    Stage,
    TraceStatus,
)
from psim_core.publication.publication_pointers import PublicationPointers
from psim_core.publication.usecases.purge_trace_use_case import (
    PurgePorts,
    PurgeTraceUseCase,
)
from psim_core.test.catalog_samples import CREATED_AT
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    CUSTODIAN,
    REVIEWER,
    EvidenceStages,
    build_fake_stages,
    build_person,
    store_content,
)
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter
from psim_core.test.fake_keys_adapter import FakeKeysAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST

TRACE_ID = INPUTS.trace_id
MANIFEST_ID = PLAIN_MANIFEST.manifest_id
VARIANT = "4g/3a"
REASON = "the project ended"
ADMIN = build_person("admin03", Role.TRACE_CUSTODIAN, Role.ADMIN)
PROBE = JobRequest(stage=Stage.PROBE, trace_id=TRACE_ID)


@dataclass
class _World:
    stages: EvidenceStages
    traces: FakeTracesAdapter = field(default_factory=FakeTracesAdapter)
    keys: FakeKeysAdapter = field(default_factory=FakeKeysAdapter)
    jobs: FakeJobsAdapter = field(default_factory=FakeJobsAdapter)

    @property
    def use_case(self) -> PurgeTraceUseCase:
        return PurgeTraceUseCase(
            PurgePorts(
                traces=self.traces,
                keys=self.keys,
                secrets=self.stages.secrets,
                artifacts=self.stages.artifacts,
                entries=self.stages.entries,
                jobs=self.jobs,
            ),
            self.stages.guard,
        )

    @property
    def status(self) -> TraceStatus:
        return self.stages.entries.retrieve_trace(TRACE_ID).status

    @property
    def purge_events(self) -> list[dict[str, Any]]:
        events = self.stages.events
        assert isinstance(events, FakeAuditEventsAdapter)
        return [
            dict(event.content)
            for event in events.events
            if event.content["action"] == "purge_trace"
        ]

    def approve(self, content_rev: str = CONTENT_REV) -> str:
        store_content(self.stages.artifacts, content_rev)
        instance_id = self.stages.prepare_pack(MANIFEST_ID, content_rev)
        return self.stages.approve_pack(instance_id, content_rev=content_rev)

    def publish(self, content_rev: str = CONTENT_REV) -> str:
        pack_id = self.approve(content_rev)
        return self.stages.publish_pack(pack_id).identifier

    def make_raw(self, pack_id: str) -> None:
        """Change a pack into one of the version 0.1.0."""
        raw = {"privacy_profile": PrivacyProfile.RAW}
        packs = vars(self.stages.entries)["_packs"]
        packs[pack_id] = packs[pack_id].model_copy(update=raw)
        pointers = PublicationPointers(self.stages.artifacts)
        index = pointers.read_index()
        assert index
        variant = index.variants[VARIANT]
        changed = variant.model_copy(
            update={
                "packs": tuple(
                    item.model_copy(update=raw)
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
            CONTENT_REV,
        )

    def list_published(self) -> dict[str, str | None]:
        index = PublicationPointers(self.stages.artifacts).read_index()
        assert index
        return {
            item.pack_id: item.status for item in index.variants[VARIANT].packs
        }


@pytest.fixture
def world(tmp_path: Path) -> _World:
    world = _World(build_fake_stages(tmp_path))
    world.traces.store(TRACE_ID, tmp_path / "merged.pcapng", [])
    world.stages.artifacts.store(get_ingest_report_path(TRACE_ID), b"{}")
    return world


def test_given_published_pack_when_purged_then_only_pack_and_status_stay(
    world: _World,
) -> None:
    pack_id = world.publish()
    entries = world.stages.entries
    for key_id, trace in (("k-1", TRACE_ID), ("k-2", f"sha256:{'0' * 64}")):
        entries.store_key_reference(
            KeyReference(
                key_id=key_id, kind=KeyKind.TLS_KEYLOG, scope={"trace": trace}
            )
        )
        world.keys.store(key_id, b"secret")
    done = world.jobs.enqueue(PROBE)
    world.jobs.set_state(done, JobState.SUCCEEDED)
    waiting = world.jobs.enqueue(PROBE)
    # S1 has no trace in its request. Its result names the trace.
    for job_id, result in ((done, "key"), (JobId(90), TRACE_ID)):
        entries.store_job_outcome(JobOutcome(job_id=job_id, result=result))

    found = world.use_case.execute(TRACE_ID, REASON, ADMIN)

    assert (found.key_ids, found.kept_packs) == (("k-1",), (pack_id,))
    assert not found.is_done
    assert world.status is TraceStatus.PURGED
    assert not world.traces.exists(TRACE_ID)
    evidence = get_ingest_report_path(TRACE_ID).parent
    assert not world.stages.artifacts.exists(evidence)
    # The key of the other trace stays.
    assert world.keys.values == {"k-2": b"secret"}
    with pytest.raises(NotFoundError):
        world.stages.secrets.retrieve(TRACE_ID)
    with pytest.raises(NotFoundError):
        entries.retrieve_manifest(MANIFEST_ID)
    for job_id in (done, waiting):
        with pytest.raises(NotFoundError):
            world.jobs.retrieve(job_id)
    for job_id in (done, JobId(90)):
        with pytest.raises(NotFoundError):
            entries.retrieve_job_outcome(job_id)
    (event,) = world.purge_events
    assert (event["actor"], event["actor_role"]) == ("admin03", "admin")
    assert (event["object_id"], event["reason"]) == (TRACE_ID, REASON)
    assert event["details"] == {
        "trace_class": "lab",
        "keys": 1,
        "removed_packs": 0,
        "kept_packs": 1,
    }

    # The viewers still read the pack, and a person can still withdraw it.
    assert world.list_published() == {pack_id: "published"}
    assert world.stages.artifacts.exists(get_published_pack_directory(pack_id))
    assert world.stages.withdraw.execute(pack_id).variant == VARIANT
    # Then nobody needs its copy, and the same command deletes it.
    world.use_case.execute(TRACE_ID, REASON, ADMIN)
    assert not world.stages.artifacts.exists(get_pack_directory(pack_id))
    assert not entries.retrieve_packs(TRACE_ID)


def test_given_purged_trace_when_purged_again_then_no_event(
    world: _World, tmp_path: Path
) -> None:
    world.publish()
    world.use_case.execute(TRACE_ID, REASON, ADMIN)

    assert world.use_case.execute(TRACE_ID, REASON, ADMIN).is_done
    assert len(world.purge_events) == 1

    # A stage from the command line can end after the deletion.
    world.traces.store(TRACE_ID, tmp_path / "merged.pcapng", [])
    assert not world.use_case.execute(TRACE_ID, REASON, ADMIN).is_done
    assert not world.traces.exists(TRACE_ID)
    assert len(world.purge_events) == 2


def test_given_raw_pack_when_purged_then_viewers_get_the_older_one(
    world: _World,
) -> None:
    first = world.publish()
    raw = world.publish("c0ffee222222")
    last = world.publish("c0ffee333333")
    world.make_raw(raw)
    approved = world.approve("c0ffee444444")

    found = world.use_case.execute(TRACE_ID, REASON, ADMIN)

    assert found.removed_packs == (raw, approved)
    assert world.list_published() == {first: "superseded", last: "published"}
    for pack_id in (raw, approved):
        for get_directory in (get_pack_directory, get_published_pack_directory):
            assert not world.stages.artifacts.exists(get_directory(pack_id))
    kept = world.stages.entries.retrieve_packs(TRACE_ID)
    assert [(pack.pack_id, pack.supersedes) for pack in kept] == [
        (first, None),
        (last, first),
    ]


def test_given_newest_pack_raw_when_purged_then_older_one_is_published(
    world: _World,
) -> None:
    first = world.publish()
    raw = world.publish("c0ffee222222")
    world.make_raw(raw)

    world.use_case.execute(TRACE_ID, REASON, ADMIN)

    assert world.list_published() == {first: "published"}
    (pack,) = world.stages.entries.retrieve_packs(TRACE_ID)
    assert pack.status is PackStatus.PUBLISHED


def test_given_rest_of_an_approval_when_purged_then_directory_goes(
    world: _World,
) -> None:
    pack_id = world.approve()
    # The approval stopped before it wrote the row.
    vars(world.stages.entries)["_packs"].clear()

    world.use_case.execute(TRACE_ID, REASON, ADMIN)

    assert not world.stages.artifacts.exists(get_pack_directory(pack_id))


def test_given_running_job_when_purged_then_nothing_changes(
    world: _World,
) -> None:
    job_id = world.jobs.enqueue(PROBE)
    world.jobs.set_state(job_id, JobState.RUNNING)

    with pytest.raises(ConflictError, match=f"run now: {job_id}"):
        world.use_case.execute(TRACE_ID, REASON, ADMIN)

    assert world.traces.exists(TRACE_ID)
    assert world.status is not TraceStatus.PURGED
    assert world.purge_events == []


def test_given_number_in_reason_when_purged_then_not_repeated(
    world: _World,
) -> None:
    with pytest.raises(InputDataError, match="write a reason") as caught:
        world.use_case.execute(TRACE_ID, "asked by 0123456789", ADMIN)

    assert "0123456789" not in str(caught.value)
    assert world.traces.exists(TRACE_ID)


def test_given_plan_when_made_then_nothing_changes(world: _World) -> None:
    pack_id = world.approve()

    found = world.use_case.plan(TRACE_ID, ADMIN)

    assert (found.removed_packs, found.is_done) == ((pack_id,), False)
    assert world.traces.exists(TRACE_ID)
    assert world.purge_events == []


def test_given_person_when_purging_then_only_own_custodian_or_admin(
    world: _World,
) -> None:
    for caller in (CUSTODIAN, REVIEWER):
        with pytest.raises(AccessDeniedError):
            world.use_case.execute(TRACE_ID, REASON, caller)
    assert world.traces.exists(TRACE_ID)
    assert [event["result"] for event in world.purge_events] == [
        AuditResult.DENIED
    ] * 2
    world.stages.entries.store_trace_person(
        TRACE_ID,
        TracePerson(
            subject=CUSTODIAN.identity.subject,
            role=Role.TRACE_CUSTODIAN,
            since=CREATED_AT,
        ),
    )

    world.use_case.execute(TRACE_ID, REASON, CUSTODIAN)

    assert world.purge_events[-1]["actor_role"] == "trace_custodian"
    assert not world.stages.entries.retrieve_trace_people(TRACE_ID)
