"""Rules of the use cases of S5 to S9 that need more than one stage."""

from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from psim_core.correlation.usecases.retrieve_node_timelines_use_case import (
    RetrieveNodeTimelinesUseCase,
)
from psim_core.detection.signature_set import SignatureSet
from psim_core.model import (
    BindingsDocument,
    EvidenceIndex,
    EvidencePack,
    MessageDetail,
    MessageRecord,
)
from psim_core.model.access import TracePerson
from psim_core.model.artifact_paths import (
    CURRENT_FILE_PATH,
    DECODE_REPORT_FILE,
    EVIDENCE_INDEX_PATH,
    TOPOLOGY_FILE,
    get_index_directory,
    get_manifest_directory,
    get_pack_directory,
    get_published_pack_directory,
    get_spec_directory,
)
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
)
from psim_core.model.publication import CurrentPublication
from psim_core.model.vocabulary import (
    PackStatus,
    PrivacyProfile,
    ReviewCheck,
    ReviewState,
    ReviewStatus,
    Role,
    TraceClass,
)
from psim_core.test.catalog_samples import CREATED_AT, TRACE
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    CUSTODIAN,
    NESTED,
    OUTER,
    REVIEWER,
    EvidenceStages,
    build_approval,
    build_fake_stages,
    build_person,
    store_content,
)
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST
from psim_core.test.sad_contract import load_json_example
from psim_core.test.signalling_samples import (
    RELEASE_STEPS,
    build_chain,
    build_connection,
    build_decode_report,
    build_message,
    build_release,
    build_signature,
    build_step,
    build_topology,
)

MANIFEST_ID = PLAIN_MANIFEST.manifest_id
STEP = "4g/3a/main"
OTHER_REV = "c0ffee222222"
ALL_CHECKS = frozenset(ReviewCheck)


@pytest.fixture
def stages(tmp_path: Path) -> EvidenceStages:
    return build_fake_stages(tmp_path)


def _read_index(stages: EvidenceStages) -> EvidenceIndex:
    return EvidenceIndex.from_json(
        stages.artifacts.retrieve(EVIDENCE_INDEX_PATH)
    )


def _replace_index(
    stages: EvidenceStages, records: list[MessageRecord]
) -> None:
    # The store keeps the first result of the same inputs.
    stages.artifacts.remove(get_index_directory(INPUTS.trace_id, MANIFEST_ID))
    stages.index.store(PLAIN_MANIFEST, records)


def _read_statuses(stages: EvidenceStages) -> list[PackStatus]:
    return [p.status for p in stages.entries.retrieve_packs(INPUTS.trace_id)]


def test_given_index_when_correlated_and_detected_then_one_instance(
    stages: EvidenceStages,
) -> None:
    instance = stages.entries.retrieve_instance(
        stages.find_instance(MANIFEST_ID)
    )

    assert instance.variant_key == "4g/3a"
    assert instance.outcome == "success::normal"
    assert instance.confidence.score == 1
    assert instance.coverage.absent == ()
    assert [item.message_key for item in instance.message_keys] == [
        f"{frame}.0" for frame in range(1, 6)
    ]


def test_given_two_capture_points_when_detected_then_copies_are_skipped(
    stages: EvidenceStages,
) -> None:
    records = build_release()
    copies = [
        record.model_copy(
            update={"frame": record.frame + 10, "dup_of": record.key}
        )
        for record in records
    ]
    _replace_index(stages, [*records, *copies])

    instance = stages.entries.retrieve_instance(
        stages.find_instance(MANIFEST_ID)
    )

    assert [item.message_key for item in instance.message_keys] == [
        record.key for record in records
    ]


@pytest.mark.parametrize(
    ("changes", "outcome"),
    [
        ({}, "success::normal"),
        (
            {"required": [{"ref": "x", "msg_type": "radio.X"}]},
            "incomplete::required-missing",
        ),
    ],
)
def test_given_chain_when_detected_then_one_parent_and_its_children(
    stages: EvidenceStages, changes: dict[str, Any], outcome: str
) -> None:
    parts: dict[str, Any] = {"expected": [], "exclude": [], "required": []}
    asking = build_signature(
        **parts
        | {
            "family": "4g/asking",
            "start": {"any": [{"ref": "ask", "msg_type": "radio.Ask"}]},
            "end": {"any": [{"ref": "rsp", "msg_type": "core.Response"}]},
        }
        | changes
    )
    leaving = build_signature(
        **parts
        | {
            "family": "4g/leaving",
            "start": {"any": [{"ref": "order", "msg_type": "radio.Order"}]},
        },
        variants=[{"variant": "4g/3b", "signature": "x"}],
    )
    chain = build_chain(
        [
            {"ref": "a", "family": "4g/asking"},
            {"ref": "b", "family": "4g/leaving", "within": "5s"},
        ]
    )
    stages.signatures = SignatureSet("3" * 12, (asking, leaving, chain))

    correlation_rev = stages.correlate.execute(MANIFEST_ID).identifier
    detection_rev = stages.detect.execute(correlation_rev).identifier
    found = stages.entries.retrieve_instances(detection_rev)

    assert [(item.family, item.parent) for item in found] == [
        ("4g/asking", found[1].instance_id),
        ("4g/both", None),
        ("4g/leaving", found[1].instance_id),
    ]
    first, parent, last = found
    assert parent.variant_key == "4g/5a"
    assert parent.children == (first.instance_id, last.instance_id)
    assert (parent.t_start, parent.t_end) == (first.t_start, last.t_end)
    assert parent.message_keys == (*first.message_keys, *last.message_keys)
    assert parent.outcome == first.outcome == outcome
    assert parent.confidence.classification == 1


def test_given_finished_stage_when_run_again_then_cached(
    stages: EvidenceStages,
) -> None:
    correlated = stages.correlate.execute(MANIFEST_ID)
    detected = stages.detect.execute(correlated.identifier)

    assert not correlated.was_cached
    assert not detected.was_cached
    assert stages.correlate.execute(MANIFEST_ID).was_cached
    assert stages.detect.execute(correlated.identifier).was_cached


def test_given_correlation_when_nodes_read_then_messages_of_no_ue(
    stages: EvidenceStages, tmp_path: Path
) -> None:
    test = build_message(9, "core.Test", at=60)
    stages.index = FakeMessagesAdapter(
        FakeArtifactsAdapter(tmp_path / "with-test")
    )
    stages.index.store(PLAIN_MANIFEST, [*build_release(), test])
    correlated = stages.correlate.execute(MANIFEST_ID)

    nodes = RetrieveNodeTimelinesUseCase(
        stages.index, stages.timelines, stages.entries
    ).execute(correlated.identifier)

    assert nodes == {"Gate": ("9.0",), "Office": ("9.0",)}


def test_given_instance_when_bound_then_every_step_has_a_state(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.find_instance(MANIFEST_ID)

    assert not stages.bind.execute(instance_id, CONTENT_REV).was_cached

    bindings = stages.entries.retrieve_bindings(instance_id, CONTENT_REV)
    assert {item.step_id: item.state for item in bindings} == {
        f"{STEP}/s{number}": "NO_PACKET" if number == 5 else "BOUND"
        for number in range(1, 7)
    }
    # A draft can change, so S7 binds it again.
    assert not stages.bind.execute(instance_id, CONTENT_REV).was_cached
    with pytest.raises(NotFoundError):
        stages.bind.execute(instance_id, "c0ffee999999")


def test_given_bound_instance_when_published_then_pack_and_pointers(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)

    result = stages.publish_pack(stages.approve_pack(instance_id))

    target = get_published_pack_directory(result.identifier)
    pack = EvidencePack.from_json(
        stages.artifacts.retrieve(target / "pack.json")
    )
    assert (pack.privacy_profile, pack.trace_class) == (
        "pseudonymized",
        "lab",
    )
    assert (pack.counts.BOUND, pack.counts.NO_PACKET) == (5, 1)
    assert pack.wireshark == PLAIN_MANIFEST.inputs.tools.wireshark.version
    assert (pack.prepared_by, pack.approved_by) == ("custodian01", "reviewer02")
    bindings = BindingsDocument.from_json(
        stages.artifacts.retrieve(target / "bindings.json")
    )
    assert [item.step for item in bindings.bindings] == [
        f"{STEP}/s{number}" for number in range(1, 7)
    ]
    assert bindings.roles == {
        "gate": "Gate",
        "office": "Office",
        "station": "Station",
    }
    # The popup of a nested message needs the message around it.
    paths = {item.path for item in pack.files}
    assert {f"messages/{NESTED}.json", f"messages/{OUTER}.json"} <= paths
    detail = MessageDetail.from_json(
        stages.artifacts.retrieve(target / f"messages/{NESTED}.json")
    )
    assert detail.privacy is not None
    assert detail.privacy.profile == "pseudonymized"

    index = _read_index(stages)
    assert index.variants["4g/3a"].default == result.identifier
    assert index.variants["4g/3b"].packs == ()
    current = CurrentPublication.from_json(
        stages.artifacts.retrieve(CURRENT_FILE_PATH)
    )
    assert (current.content_rev, current.evidence_version) == (
        CONTENT_REV,
        index.version,
    )
    assert _read_statuses(stages) == [PackStatus.PUBLISHED]


def test_given_published_pack_when_run_again_then_nothing_changes(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)
    first = stages.publish_pack(stages.approve_pack(instance_id))
    index = _read_index(stages)
    stages.time.now += timedelta(days=1)

    again = stages.approve.execute(build_approval(instance_id), REVIEWER)
    second = stages.publish_pack(first.identifier)

    assert (again.identifier, again.was_cached) == (first.identifier, True)
    assert (second.identifier, second.was_cached) == (first.identifier, True)
    assert _read_index(stages) == index
    assert stages.bind.execute(instance_id, CONTENT_REV).was_cached


def test_given_new_content_when_published_then_older_pack_is_superseded(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)
    first = stages.approve_pack(instance_id)
    stages.publish_pack(first)
    store_content(stages.artifacts, OTHER_REV)
    stages.prepare_pack(MANIFEST_ID, OTHER_REV)

    second = stages.approve_pack(instance_id, content_rev=OTHER_REV)
    stages.publish_pack(second)

    assert second != first
    packs = _read_index(stages).variants["4g/3a"]
    assert packs.default == second
    assert [item.status for item in packs.packs] == ["superseded", "published"]
    assert _read_statuses(stages) == [
        PackStatus.SUPERSEDED,
        PackStatus.PUBLISHED,
    ]
    older = stages.entries.retrieve_bindings(instance_id, CONTENT_REV)
    assert {item.review_status for item in older} == {ReviewStatus.SUPERSEDED}
    with pytest.raises(InputDataError, match="superseded"):
        stages.publish_pack(first)
    with pytest.raises(InputDataError, match="superseded"):
        stages.approve_pack(instance_id)


def test_given_run_that_stopped_when_repeated_then_it_continues(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)
    specs = get_spec_directory(CONTENT_REV)
    saved = stages.artifacts.retrieve(specs / "index.json")
    stages.artifacts.remove(specs)
    pack_id = stages.approve_pack(instance_id)
    with pytest.raises(InputDataError, match="specs"):
        stages.publish_pack(pack_id)
    assert _read_statuses(stages) == [PackStatus.APPROVED]
    assert not stages.artifacts.exists(CURRENT_FILE_PATH)
    stages.artifacts.store(specs / "index.json", saved)

    result = stages.publish_pack(pack_id)

    assert not result.was_cached
    assert _read_statuses(stages) == [PackStatus.PUBLISHED]


def test_given_changed_file_when_published_again_then_conflict(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)
    pack_id = stages.approve_pack(instance_id)
    stages.publish_pack(pack_id)
    path = get_pack_directory(pack_id) / "bindings.json"
    stages.artifacts.store(path, stages.artifacts.retrieve(path) + b" ")

    with pytest.raises(ConflictError, match="hashes"):
        stages.publish_pack(pack_id)


def test_given_lost_catalog_when_published_then_published_pack_is_safe(
    stages: EvidenceStages,
) -> None:
    pack_id = stages.approve_pack(stages.prepare_pack(MANIFEST_ID))
    stages.publish_pack(pack_id)
    path = get_pack_directory(pack_id) / "pack.json"
    saved = stages.artifacts.retrieve(path)
    entries = FakeCatalogEntriesAdapter()
    entries.store_trace(TRACE)
    entries.store_manifest(PLAIN_MANIFEST, "custodian01", CREATED_AT)
    stages.entries = entries
    directory = get_manifest_directory(INPUTS.trace_id, MANIFEST_ID)
    for name in ("correlate", "detect"):
        stages.artifacts.remove(directory / name)
    instance_id = stages.prepare_pack(MANIFEST_ID)

    with pytest.raises(ConflictError, match="catalog"):
        stages.approve_pack(instance_id)

    assert stages.artifacts.retrieve(path) == saved


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"content_rev": f"{CONTENT_REV}-dirty"}, "without a commit"),
        ({"checks": ALL_CHECKS - {ReviewCheck.ROLES}}, "review: roles$"),
        ({"confirmed_steps": frozenset({"4g/3a/main/s99"})}, "no such step"),
    ],
)
def test_given_wrong_request_when_published_then_refused(
    stages: EvidenceStages, changes: dict[str, object], message: str
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)

    with pytest.raises(InputDataError, match=message):
        stages.approve_pack(instance_id, **changes)

    assert _read_statuses(stages) == []


def test_given_real_trace_when_published_then_refused(
    stages: EvidenceStages,
) -> None:
    entries = FakeCatalogEntriesAdapter()
    entries.store_trace(
        TRACE.model_copy(update={"trace_class": TraceClass.REAL})
    )
    entries.store_manifest(PLAIN_MANIFEST, "custodian01", CREATED_AT)
    # Only the people of a real trace know that it exists.
    for person, role in (
        (CUSTODIAN, Role.TRACE_CUSTODIAN),
        (REVIEWER, Role.REVIEWER),
    ):
        entries.store_trace_person(
            INPUTS.trace_id,
            TracePerson(
                subject=person.identity.subject, role=role, since=CREATED_AT
            ),
        )
    stages.entries = entries
    instance_id = stages.prepare_pack(MANIFEST_ID)

    with pytest.raises(InputDataError, match="real network"):
        stages.approve_pack(instance_id)

    assert not stages.artifacts.exists(EVIDENCE_INDEX_PATH)


def _read_detail(stages: EvidenceStages, pack_id: str) -> MessageDetail:
    path = get_published_pack_directory(pack_id) / f"messages/{OUTER}.json"
    return MessageDetail.from_json(stages.artifacts.retrieve(path))


def test_given_node_address_when_published_then_false_one_in_pack(
    stages: EvidenceStages,
) -> None:
    pack_id = stages.approve_pack(stages.prepare_pack(MANIFEST_ID))
    stages.publish_pack(pack_id)

    real = load_json_example("Z02", "tree")
    detail = _read_detail(stages, pack_id)
    assert detail.summary.src != real["summary"]["src"]
    assert detail.frame.ts < real["frame"]["ts"]


def test_given_real_value_in_name_when_approved_then_review_stays_open(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)
    stages.submit.execute(instance_id, CONTENT_REV, CUSTODIAN)
    request = build_approval(instance_id)

    with pytest.raises(InputDataError, match=r"approved by \(") as caught:
        stages.approve.execute(
            request, build_person("10.10.1.5", Role.REVIEWER)
        )

    assert "10.10.1.5" not in str(caught.value)
    assert _read_statuses(stages) == []
    review = stages.entries.retrieve_review(instance_id, CONTENT_REV)
    assert review.state is ReviewState.SUBMITTED
    assert stages.approve.execute(request, REVIEWER).identifier


@pytest.mark.parametrize(
    "label",
    [
        "handover at 10.20.0.11",
        # A viewer must not learn when the trace was made.
        "run of 2026-12-01T10:00:00",
    ],
)
def test_given_real_value_in_label_when_published_then_refused(
    stages: EvidenceStages, label: str
) -> None:
    pack_id = stages.approve_pack(stages.prepare_pack(MANIFEST_ID))

    with pytest.raises(InputDataError, match=r"values.*: label \(") as caught:
        stages.publish_pack(pack_id, label=label)

    assert label not in str(caught.value)
    assert _read_statuses(stages) == [PackStatus.APPROVED]
    assert not stages.artifacts.exists(EVIDENCE_INDEX_PATH)


def test_given_published_pack_when_new_label_has_real_value_then_refused(
    stages: EvidenceStages,
) -> None:
    pack_id = stages.approve_pack(stages.prepare_pack(MANIFEST_ID))
    stages.publish_pack(pack_id, label="first")

    with pytest.raises(InputDataError, match="label"):
        stages.publish_pack(pack_id, label="node 10.20.0.11")

    (pack,) = _read_index(stages).variants["4g/3a"].packs
    assert pack.label == "first"


def test_given_lost_secret_when_new_content_approved_then_refused(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)
    stages.publish_pack(stages.approve_pack(instance_id))
    stages.secrets.remove(INPUTS.trace_id)
    store_content(stages.artifacts, OTHER_REV)
    stages.prepare_pack(MANIFEST_ID, OTHER_REV)

    with pytest.raises(InputDataError, match="is lost"):
        stages.approve_pack(instance_id, content_rev=OTHER_REV)


def test_given_raw_pack_in_index_when_published_then_must_go_first(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.prepare_pack(MANIFEST_ID)
    old = stages.approve_pack(instance_id)
    stages.publish_pack(old)
    index = _read_index(stages)
    packs = index.variants["4g/3a"]
    # The version 0.1.0 had such packs.
    raw = packs.packs[0].model_copy(
        update={"privacy_profile": PrivacyProfile.RAW}
    )
    variant = packs.model_copy(update={"packs": (raw,)})
    stages.artifacts.store(
        EVIDENCE_INDEX_PATH,
        index.model_copy(
            update={"variants": {**index.variants, "4g/3a": variant}}
        ).to_json(),
    )
    store_content(stages.artifacts, OTHER_REV)
    stages.prepare_pack(MANIFEST_ID, OTHER_REV)
    new = stages.approve_pack(instance_id, content_rev=OTHER_REV)

    with pytest.raises(InputDataError, match=f"withdraw` for {old}"):
        stages.publish_pack(new)
    stages.withdraw_pack(old)
    stages.publish_pack(new)

    assert not stages.artifacts.exists(get_published_pack_directory(old))
    (pack,) = _read_index(stages).variants["4g/3a"].packs
    assert (pack.pack_id, pack.privacy_profile) == (new, "pseudonymized")


def test_given_raw_pack_in_store_when_published_then_refused(
    stages: EvidenceStages,
) -> None:
    pack_id = stages.approve_pack(stages.prepare_pack(MANIFEST_ID))
    path = get_pack_directory(pack_id) / "pack.json"
    pack = EvidencePack.from_json(stages.artifacts.retrieve(path))
    stages.artifacts.store(
        path,
        pack.model_copy(
            update={"privacy_profile": PrivacyProfile.RAW}
        ).to_json(),
    )

    with pytest.raises(InputDataError, match="has real values"):
        stages.publish_pack(pack_id)


def test_given_stage_that_did_not_run_when_published_then_refused(
    stages: EvidenceStages,
) -> None:
    instance_id = stages.find_instance(MANIFEST_ID)
    with pytest.raises(InputDataError, match="psim bind"):
        stages.approve_pack(instance_id)
    stages.bind.execute(instance_id, CONTENT_REV)

    with pytest.raises(InputDataError, match="psim detail"):
        stages.approve_pack(instance_id)


def test_given_weak_binding_when_published_then_person_must_confirm(
    stages: EvidenceStages,
) -> None:
    match = {"msg_type": "radio.Ask", "where": {"cause": "other"}}
    store_content(
        stages.artifacts,
        OTHER_REV,
        [build_step(1, "station", "office", match)],
    )
    instance_id = stages.prepare_pack(MANIFEST_ID, OTHER_REV)
    with pytest.raises(InputDataError, match=r"main/s1 \(typed_weak\)"):
        stages.approve_pack(instance_id, content_rev=OTHER_REV)

    stages.approve_pack(
        instance_id,
        content_rev=OTHER_REV,
        confirmed_steps=frozenset({f"{STEP}/s1"}),
    )

    assert _read_statuses(stages) == [PackStatus.APPROVED]


def test_given_conflict_of_roles_when_published_then_person_must_confirm(
    stages: EvidenceStages,
) -> None:
    *others, done = build_release()
    moved = done.model_copy(update={"src_node": "Station2"})
    _replace_index(stages, [*others, moved])
    topology = build_topology()
    station = topology.nodes[0].model_copy(
        update={"name": "Station2", "addresses": ("192.0.2.9",)}
    )
    place = get_manifest_directory(INPUTS.trace_id, MANIFEST_ID)
    stages.artifacts.store(
        place / TOPOLOGY_FILE,
        topology.model_copy(
            update={"nodes": (*topology.nodes, station)}
        ).to_json(),
    )
    store_content(
        stages.artifacts, OTHER_REV, [RELEASE_STEPS[0], RELEASE_STEPS[5]]
    )
    instance_id = stages.prepare_pack(MANIFEST_ID, OTHER_REV)
    with pytest.raises(InputDataError, match=r"\(role_conflict:station\)"):
        stages.approve_pack(instance_id, content_rev=OTHER_REV)

    stages.approve_pack(
        instance_id,
        content_rev=OTHER_REV,
        confirmed_steps=frozenset({f"{STEP}/s6"}),
    )

    assert _read_statuses(stages) == [PackStatus.APPROVED]


def test_given_tls_that_nobody_can_read_when_bound_then_step_has_its_reason(
    stages: EvidenceStages,
) -> None:
    place = get_manifest_directory(INPUTS.trace_id, MANIFEST_ID)
    stages.artifacts.store(
        place / DECODE_REPORT_FILE,
        build_decode_report(build_connection()).to_json(),
    )
    store_content(
        stages.artifacts,
        OTHER_REV,
        [build_step(1, "office", "gate", {"msg_type": "core.Hidden"})],
    )
    instance_id = stages.find_instance(MANIFEST_ID)

    stages.bind.execute(instance_id, OTHER_REV)

    (binding,) = stages.entries.retrieve_bindings(instance_id, OTHER_REV)
    assert (binding.state, binding.method) == ("CIPHERED", "window")
    assert (binding.message_keys, binding.reason) == ((), "tls_no_secret")


@pytest.mark.parametrize("profile", PrivacyProfile)
def test_given_server_name_when_approved_then_only_raw_pack_has_it(
    stages: EvidenceStages, profile: PrivacyProfile
) -> None:
    name = "gate01.example"
    place = get_manifest_directory(INPUTS.trace_id, MANIFEST_ID)
    stages.artifacts.store(
        place / DECODE_REPORT_FILE,
        build_decode_report(build_connection(sni=name)).to_json(),
    )
    store_content(
        stages.artifacts,
        OTHER_REV,
        [
            RELEASE_STEPS[0],
            build_step(2, "office", "gate", {"msg_type": "core.Hidden"}),
        ],
    )
    is_raw = profile is PrivacyProfile.RAW
    identity = REVIEWER.identity.model_copy(update={"raw_permission": is_raw})
    instance_id = stages.prepare_pack(MANIFEST_ID, OTHER_REV)
    stages.submit.execute(instance_id, OTHER_REV, CUSTODIAN)
    pack_id = stages.approve.execute(
        build_approval(
            instance_id,
            content_rev=OTHER_REV,
            confirmed_steps=frozenset({f"{STEP}/s2"}),
            privacy_profile=profile,
            raw_reason="look at the names" if is_raw else None,
        ),
        REVIEWER.model_copy(update={"identity": identity}),
    ).identifier

    document = BindingsDocument.from_json(
        stages.artifacts.retrieve(get_pack_directory(pack_id) / "bindings.json")
    )
    (connection,) = document.bindings[1].hidden_connections or ()
    assert (connection.client, connection.server) == ("Office", "Gate")
    assert (connection.server_name == name) == is_raw
    assert len(connection.server_name or "") == len(name)
    # The catalog keeps the real name for the next review.
    known = stages.entries.retrieve_bindings(instance_id, OTHER_REV)
    assert known[1].hidden_connections[0].server_name == name
