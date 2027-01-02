"""Tests that each adapter of ForStoringCatalogEntries must pass.

A subclass gives the fixture `entries` with an empty catalog.
"""

from collections.abc import Callable
from datetime import timedelta

import pytest

from psim_core.model import DecodeManifest, KeyReference
from psim_core.model.access import TracePerson
from psim_core.model.catalog import CatalogedManifest, SavedTopology
from psim_core.model.errors import ConflictError, NotFoundError
from psim_core.model.evidence_pack import HiddenConnection
from psim_core.model.jobs import JobError, JobId, JobOutcome
from psim_core.model.review import BindingReview, ReviewPerson
from psim_core.model.topology_map import TopologyMap, TopologyNode
from psim_core.model.trace_reports import ProbeReference
from psim_core.model.vocabulary import (
    InstanceOrigin,
    KeyKind,
    PackStatus,
    ReviewState,
    ReviewStatus,
    Role,
    TraceStatus,
)
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.test.catalog_samples import (
    CONTENT,
    CREATED_AT,
    MANIFEST,
    MANIFEST_ID,
    TRACE,
    TRACE_ID,
    build_binding,
    build_context,
    build_correlation,
    build_detection,
    build_instance,
    build_pack,
)

CORRELATION = build_correlation()
CONTEXT = build_context(CORRELATION)
DETECTION = build_detection(CORRELATION)
INSTANCE = build_instance(DETECTION, CONTEXT)
INSTANCE_ID = INSTANCE.instance_id
MANUAL = INSTANCE.model_copy(
    update={
        "instance_id": INSTANCE_ID.replace("-1", "-m1"),
        "message_keys": (),
        "closed_by": None,
        "origin": InstanceOrigin.MANUAL,
    }
)
PACK = build_pack(INSTANCE)
REVIEW = BindingReview(
    instance_id=INSTANCE_ID,
    content_rev="c0ffee1",
    state=ReviewState.SUBMITTED,
    prepared_by=ReviewPerson(subject="0b7c-41", name="custodian01"),
    submitted_at=CREATED_AT,
)
PROBE = ProbeReference(probe_key="4" * 12, draft_key="5" * 12)


def store_manifest(entries: ForStoringCatalogEntries) -> None:
    entries.store_trace(TRACE)
    for key in MANIFEST.inputs.keys:
        entries.store_key_reference(key)
    entries.store_manifest(MANIFEST, "custodian01", CREATED_AT)


def store_instance(entries: ForStoringCatalogEntries) -> None:
    store_manifest(entries)
    entries.store_correlation(CORRELATION, [CONTEXT])
    entries.store_detection(DETECTION, [INSTANCE])
    entries.store_content_revision(CONTENT)


class CatalogEntriesContract:
    def test_given_trace_when_stored_then_same_trace_returns(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        entries.store_trace(TRACE)

        assert entries.retrieve_trace(TRACE_ID) == TRACE

    def test_given_traces_when_listed_then_order_of_ids(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        assert list(entries.retrieve_traces()) == []
        ids = [f"sha256:{digit * 64}" for digit in "210"]
        for trace_id in ids:
            entries.store_trace(TRACE.model_copy(update={"trace_id": trace_id}))

        listed = entries.retrieve_traces()

        assert [trace.trace_id for trace in listed] == sorted(ids)

    def test_given_topology_when_saved_again_then_last_one_returns(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        node = TopologyNode(name="Gate", type="gate", addresses=("192.0.2.1",))
        topology = TopologyMap(schema_version=1, trace=TRACE_ID, nodes=(node,))
        first = SavedTopology(
            topology=topology, saved_by="custodian01", saved_at=CREATED_AT
        )
        with pytest.raises(NotFoundError):
            entries.store_topology(first)
        entries.store_trace(TRACE)
        with pytest.raises(NotFoundError):
            entries.retrieve_topology(TRACE_ID)
        entries.store_topology(first)
        other = node.model_copy(update={"name": "Door"})
        last = SavedTopology(
            topology=topology.model_copy(update={"nodes": (other,)}),
            saved_by="custodian02",
            saved_at=CREATED_AT + timedelta(hours=1),
        )

        entries.store_topology(last)

        assert entries.retrieve_topology(TRACE_ID) == last

    def test_given_manifests_when_listed_then_newest_first(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_manifest(entries)
        other = MANIFEST.from_inputs(
            MANIFEST.inputs.model_copy(update={"topology_rev": "8" * 12})
        )
        later = CREATED_AT + timedelta(hours=1)
        entries.store_manifest(other, "custodian02", later)
        # The first person and the first time stay.
        entries.store_manifest(MANIFEST, "custodian03", later)

        assert list(entries.retrieve_trace_manifests(TRACE_ID)) == [
            CatalogedManifest(
                manifest=other, created_by="custodian02", created_at=later
            ),
            CatalogedManifest(
                manifest=MANIFEST,
                created_by="custodian01",
                created_at=CREATED_AT,
            ),
        ]
        assert not entries.retrieve_trace_manifests(f"sha256:{'0' * 64}")

    def test_given_new_status_when_trace_stored_again_then_status_stays(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        entries.store_trace(TRACE)
        entries.store_trace_status(TRACE_ID, TraceStatus.DECODED)

        entries.store_trace(TRACE)

        status = entries.retrieve_trace(TRACE_ID).status
        assert status is TraceStatus.DECODED

    def test_given_trace_when_other_data_stored_then_conflict(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        entries.store_trace(TRACE)

        with pytest.raises(ConflictError):
            entries.store_trace(TRACE.model_copy(update={"frame_count": 1}))

        assert entries.retrieve_trace(TRACE_ID) == TRACE

    def test_given_people_when_stored_then_first_one_comes_first(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        first = TracePerson(
            subject="custodian02",
            name="lan",
            role=Role.TRACE_CUSTODIAN,
            since=CREATED_AT,
        )
        later = CREATED_AT + timedelta(hours=1)
        second = TracePerson(
            subject="custodian01", role=Role.TRACE_CUSTODIAN, since=later
        )
        with pytest.raises(NotFoundError):
            entries.store_trace_person(TRACE_ID, first)
        entries.store_trace(TRACE)
        assert not entries.retrieve_trace_people(TRACE_ID)

        entries.store_trace_person(TRACE_ID, second)
        entries.store_trace_person(TRACE_ID, first)
        entries.store_trace_person(
            TRACE_ID, first.model_copy(update={"since": later})
        )

        assert entries.retrieve_trace_people(TRACE_ID) == [first, second]

    def test_given_empty_catalog_when_read_then_not_found(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        reads: tuple[Callable[[], object], ...] = (
            lambda: entries.retrieve_trace(TRACE_ID),
            lambda: entries.store_trace_status(TRACE_ID, TraceStatus.DECODED),
            lambda: entries.retrieve_manifest(MANIFEST_ID),
            lambda: entries.retrieve_instance_manifest(INSTANCE_ID),
            lambda: entries.retrieve_current_correlation(MANIFEST_ID),
            lambda: entries.retrieve_current_detection(MANIFEST_ID),
            lambda: entries.retrieve_probe_reference(TRACE_ID),
            lambda: entries.store_probe_reference(TRACE_ID, PROBE),
            lambda: entries.retrieve_content_revision("c0ffee1"),
            lambda: entries.retrieve_bound_keys(INSTANCE_ID),
            lambda: entries.retrieve_correlation(CORRELATION.correlation_rev),
            lambda: entries.retrieve_detection(DETECTION.detection_rev),
            lambda: entries.retrieve_instance(INSTANCE_ID),
            lambda: entries.retrieve_pack(PACK.pack_id),
            lambda: entries.retrieve_pack_trace(PACK.pack_id),
            lambda: entries.store_pack_status(
                PACK.pack_id, PackStatus.PUBLISHED
            ),
        )

        for read in reads:
            with pytest.raises(NotFoundError):
                read()

    def test_given_missing_parent_when_child_stored_then_not_found(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        writes: tuple[Callable[[], object], ...] = (
            lambda: entries.store_manifest(MANIFEST, "a", CREATED_AT),
            lambda: entries.store_correlation(CORRELATION, [CONTEXT]),
            lambda: entries.store_detection(DETECTION, [INSTANCE]),
            lambda: entries.store_manual_instance(MANUAL),
            lambda: entries.store_bindings([build_binding(INSTANCE)]),
            lambda: entries.store_pack(PACK),
        )

        for write in writes:
            with pytest.raises(NotFoundError):
                write()

    def test_given_manifest_when_stored_twice_then_one_manifest(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_manifest(entries)

        entries.store_manifest(MANIFEST, "custodian02", CREATED_AT)

        assert entries.retrieve_manifest(MANIFEST_ID) == MANIFEST

    def test_given_key_when_read_then_kind_and_scope_return(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_manifest(entries)

        for key in MANIFEST.inputs.keys:
            assert entries.retrieve_key_reference(key.key_id) == key
        with pytest.raises(NotFoundError):
            entries.retrieve_key_reference("k-9999")

    def test_given_key_with_other_scope_when_manifest_stored_then_conflict(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        entries.store_trace(TRACE)
        for key in MANIFEST.inputs.keys:
            other = key.model_copy(update={"scope": {"context": "other"}})
            entries.store_key_reference(other)

        with pytest.raises(ConflictError):
            entries.store_manifest(MANIFEST, "custodian01", CREATED_AT)

    def test_given_contexts_when_read_then_sorted_by_number(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_manifest(entries)
        contexts = [build_context(CORRELATION, n) for n in (10, 2, 1)]

        entries.store_correlation(CORRELATION, contexts)

        read = entries.retrieve_contexts(CORRELATION.correlation_rev)
        assert list(read) == contexts[::-1]

    def test_given_related_instances_when_stored_then_same_instances_return(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_manifest(entries)
        entries.store_correlation(CORRELATION, [CONTEXT])
        ids = [
            build_instance(DETECTION, CONTEXT, n).instance_id for n in (1, 2)
        ]
        parent = INSTANCE.model_copy(update={"children": (ids[1],)})
        child = INSTANCE.model_copy(
            update={"instance_id": ids[1], "parent": ids[0]}
        )
        manual = INSTANCE.model_copy(
            update={
                "instance_id": f"{ids[0][:-1]}m1",
                "origin": InstanceOrigin.MANUAL,
                "closed_by": None,
            }
        )

        entries.store_detection(DETECTION, [manual, child, parent])

        read = entries.retrieve_instances(DETECTION.detection_rev)
        assert list(read) == [parent, child, manual]

    def test_given_new_detection_when_stored_then_it_is_current(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        newer = build_detection(CORRELATION, "3" * 12)

        entries.store_detection(newer, [])

        assert entries.retrieve_current_detection(MANIFEST_ID) == newer
        old = entries.retrieve_instances(DETECTION.detection_rev)
        assert list(old) == [INSTANCE]

    def test_given_detections_when_listed_then_newest_first_and_first_time(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        newer = build_detection(CORRELATION, "3" * 12)
        later = CREATED_AT + timedelta(hours=1)
        entries.store_detection(newer, [], CREATED_AT)

        # The same rules give the same run, and its first time stays.
        entries.store_detection(newer, [], later)

        listed = entries.retrieve_detections(MANIFEST_ID)
        assert [
            (item.run, item.detected_at, item.is_current) for item in listed
        ] == [(newer, CREATED_AT, True), (DETECTION, None, False)]
        assert not list(entries.retrieve_detections("mf-none"))

    def test_given_correlations_when_stored_then_last_one_is_current(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        newer = build_correlation("3" * 12)

        entries.store_correlation(newer, [])
        assert entries.retrieve_current_correlation(MANIFEST_ID) == newer

        entries.store_correlation(CORRELATION, [CONTEXT])
        assert entries.retrieve_current_correlation(MANIFEST_ID) == CORRELATION

    def test_given_probe_when_stage_runs_again_then_last_one_counts(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        entries.store_trace(TRACE)
        entries.store_probe_reference(TRACE_ID, PROBE)
        newer = PROBE.model_copy(update={"probe_key": "6" * 12})

        entries.store_probe_reference(TRACE_ID, newer)

        assert entries.retrieve_probe_reference(TRACE_ID) == newer

    def test_given_old_detection_when_stored_again_then_it_is_current(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        entries.store_detection(build_detection(CORRELATION, "3" * 12), [])

        entries.store_detection(DETECTION, [INSTANCE])

        assert entries.retrieve_current_detection(MANIFEST_ID) == DETECTION

    def test_given_run_when_other_result_stored_then_conflict(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        counts = DETECTION.quality.model_copy(update={"instances": 7})
        other = DETECTION.model_copy(update={"quality": counts})

        with pytest.raises(ConflictError):
            entries.store_detection(other, [])

    def test_given_instance_when_manifest_read_then_it_is_found(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)

        manifest = entries.retrieve_instance_manifest(INSTANCE_ID)

        assert manifest == MANIFEST
        assert entries.retrieve_instance(INSTANCE_ID) == INSTANCE
        detection = entries.retrieve_detection(DETECTION.detection_rev)
        assert detection == DETECTION
        revision = CORRELATION.correlation_rev
        assert entries.retrieve_correlation(revision) == CORRELATION

    def test_given_packs_when_stored_then_order_is_that_of_numbers(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        newer = build_pack(INSTANCE, 10).model_copy(
            update={"supersedes": PACK.pack_id}
        )
        entries.store_pack(PACK)
        entries.store_pack(newer)
        entries.store_pack_status(PACK.pack_id, PackStatus.SUPERSEDED)

        entries.store_pack(PACK)

        old = PACK.model_copy(update={"status": PackStatus.SUPERSEDED})
        assert list(entries.retrieve_packs(TRACE_ID)) == [old, newer]
        assert entries.retrieve_pack(PACK.pack_id) == old
        assert entries.retrieve_pack_trace(PACK.pack_id) == TRACE_ID
        assert not entries.retrieve_packs(f"sha256:{'0' * 64}")
        with pytest.raises(ConflictError):
            entries.store_pack(PACK.model_copy(update={"prepared_by": "x"}))

    def test_given_manual_instance_when_s6_runs_again_then_it_stays(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        entries.store_manual_instance(MANUAL)

        entries.store_detection(DETECTION, [INSTANCE])

        found = entries.retrieve_instances(DETECTION.detection_rev)
        assert list(found) == [INSTANCE, MANUAL]
        with pytest.raises(ConflictError):
            entries.store_manual_instance(MANUAL)

    def test_given_reviews_when_listed_then_longest_wait_first(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        entries.store_manual_instance(MANUAL)
        older = REVIEW.model_copy(
            update={
                "instance_id": MANUAL.instance_id,
                "submitted_at": CREATED_AT - timedelta(hours=1),
            }
        )
        entries.store_review(REVIEW, None)
        entries.store_review(older, None)

        found = entries.retrieve_reviews(ReviewState.SUBMITTED)

        assert list(found) == [older, REVIEW]

    def test_given_review_when_other_person_changed_it_then_conflict(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        with pytest.raises(NotFoundError):
            entries.store_review(REVIEW, None)
        store_instance(entries)
        with pytest.raises(NotFoundError):
            entries.retrieve_review(INSTANCE_ID, "c0ffee1")
        entries.store_review(REVIEW, None)
        returned = REVIEW.model_copy(
            update={
                "state": ReviewState.RETURNED,
                "decided_by": ReviewPerson(subject="reviewer02"),
                "decided_at": CREATED_AT + timedelta(hours=1),
                "comment": "wrong message",
                "confirmed_steps": ("4g/3a/main/s1",),
            }
        )

        entries.store_review(returned, REVIEW)

        assert not entries.retrieve_reviews(ReviewState.SUBMITTED)
        assert list(entries.retrieve_reviews(ReviewState.RETURNED)) == [
            returned
        ]
        assert entries.retrieve_review(INSTANCE_ID, "c0ffee1") == returned
        for older in (None, REVIEW):
            with pytest.raises(ConflictError):
                entries.store_review(REVIEW, older)
        entries.store_review(REVIEW, returned)
        assert entries.retrieve_review(INSTANCE_ID, "c0ffee1") == REVIEW

    def test_given_binding_with_lists_when_read_then_they_stay(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        binding = build_binding(INSTANCE).model_copy(
            update={
                "alternatives": ("1540.0", "99.1"),
                "hidden_connections": (
                    HiddenConnection(client="A", server="B", records=2),
                ),
            }
        )

        entries.store_bindings([binding])

        read = entries.retrieve_bindings(INSTANCE_ID, "c0ffee1")
        assert list(read) == [binding]

    def test_given_content_when_stored_then_same_content_returns(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        entries.store_content_revision(CONTENT)
        entries.store_content_revision(CONTENT)

        assert entries.retrieve_content_revision("c0ffee1") == CONTENT
        with pytest.raises(ConflictError):
            entries.store_content_revision(
                CONTENT.model_copy(update={"variants": {}})
            )

    def test_given_content_when_stored_later_again_then_first_time_stays(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        later = CONTENT.built_at + timedelta(seconds=1)
        entries.store_content_revision(CONTENT)

        entries.store_content_revision(
            CONTENT.model_copy(update={"built_at": later})
        )

        assert entries.retrieve_content_revision("c0ffee1") == CONTENT

    def test_given_bindings_when_read_then_order_of_messages_stays(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        first = build_binding(INSTANCE, "4g/1a/main/s1", ("1540.0", "99.1"))
        second = build_binding(INSTANCE, "4g/1a/main/s2", ("1540.0",))

        entries.store_bindings([second, first])

        read = entries.retrieve_bindings(INSTANCE_ID, "c0ffee1")
        assert list(read) == [first, second]
        assert list(entries.retrieve_bound_keys(INSTANCE_ID)) == [
            "99.1",
            "1540.0",
        ]

    def test_given_draft_when_stored_again_then_replaced(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        entries.store_bindings([build_binding(INSTANCE)])
        empty = build_binding(INSTANCE, message_keys=())

        entries.store_bindings([empty])

        read = entries.retrieve_bindings(INSTANCE_ID, "c0ffee1")
        assert list(read) == [empty]
        assert not entries.retrieve_bound_keys(INSTANCE_ID)

    def test_given_published_binding_when_changed_then_only_status_changes(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        published = build_binding(INSTANCE).model_copy(
            update={
                "review_status": ReviewStatus.PUBLISHED,
                "reviewed_by": "reviewer02",
            }
        )
        superseded = published.model_copy(
            update={"review_status": ReviewStatus.SUPERSEDED}
        )
        entries.store_bindings([published])

        with pytest.raises(ConflictError):
            entries.store_bindings([build_binding(INSTANCE)])
        entries.store_bindings([superseded])

        read = entries.retrieve_bindings(INSTANCE_ID, "c0ffee1")
        assert list(read) == [superseded]

    def test_given_new_run_of_job_when_stored_then_outcome_is_replaced(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        job_id = JobId(7)
        failed = JobOutcome(
            job_id=job_id, error=JobError(code="tool.failed", detail="stopped")
        )
        done = JobOutcome(job_id=job_id, result=TRACE_ID, next_job_id=JobId(8))

        entries.store_job_outcome(failed)
        assert entries.retrieve_job_outcome(job_id) == failed
        entries.store_job_outcome(done)

        assert entries.retrieve_job_outcome(job_id) == done
        with pytest.raises(NotFoundError):
            entries.retrieve_job_outcome(JobId(9))

    def test_given_two_traces_when_one_purged_then_the_other_stays(
        self, entries: ForStoringCatalogEntries
    ) -> None:
        store_instance(entries)
        entries.store_bindings([build_binding(INSTANCE)])
        packs = [build_pack(INSTANCE, number) for number in (1, 2, 3)]
        for pack, older in zip(packs, [None, *packs], strict=False):
            entries.store_pack(
                pack.model_copy(
                    update={"supersedes": older.pack_id if older else None}
                )
            )
        other_id = f"sha256:{'0' * 64}"
        entries.store_trace(TRACE.model_copy(update={"trace_id": other_id}))
        other = DecodeManifest.from_inputs(
            MANIFEST.inputs.model_copy(
                update={"trace_id": other_id, "keys": ()}
            )
        )
        entries.store_manifest(other, "custodian01", CREATED_AT)
        for number, trace_id in ((8, TRACE_ID), (9, other_id)):
            entries.store_key_reference(
                KeyReference(
                    key_id=f"k-{number}",
                    kind=KeyKind.TLS_KEYLOG,
                    scope={"trace": trace_id},
                )
            )
            entries.store_job_outcome(
                JobOutcome(job_id=JobId(number), result=trace_id)
            )
        # The keys of the manifest belong to the trace too.
        assert {
            key.key_id for key in entries.retrieve_trace_keys(TRACE_ID)
        } == {
            "k-8",
            *(
                key.key_id
                for key in MANIFEST.inputs.keys
                if key.scope.get("trace") == TRACE_ID
            ),
        }
        kept = entries.retrieve_pack(packs[2].pack_id).model_copy(
            update={"supersedes": packs[0].pack_id}
        )

        entries.purge_trace(TRACE_ID, [packs[0], kept])

        assert entries.retrieve_trace(TRACE_ID).status is TraceStatus.PURGED
        assert list(entries.retrieve_packs(TRACE_ID)) == [packs[0], kept]
        assert not entries.retrieve_trace_manifests(TRACE_ID)
        assert not entries.retrieve_trace_keys(TRACE_ID)
        for read in (
            lambda: entries.retrieve_instance(INSTANCE_ID),
            lambda: entries.retrieve_manifest(MANIFEST_ID),
            lambda: entries.retrieve_correlation(CORRELATION.correlation_rev),
            lambda: entries.retrieve_detection(DETECTION.detection_rev),
            lambda: entries.retrieve_job_outcome(JobId(8)),
        ):
            with pytest.raises(NotFoundError):
                read()
        assert entries.retrieve_trace(other_id).status is TRACE.status
        assert entries.retrieve_manifest(other.manifest_id) == other
        assert entries.retrieve_job_outcome(JobId(9)).result == other_id
        assert [
            item.key_id for item in entries.retrieve_trace_keys(other_id)
        ] == ["k-9"]
        with pytest.raises(NotFoundError):
            entries.purge_trace(f"sha256:{'1' * 64}", [])
        entries.remove_job_outcome(JobId(9))
        entries.remove_job_outcome(JobId(9))
        with pytest.raises(NotFoundError):
            entries.retrieve_job_outcome(JobId(9))
