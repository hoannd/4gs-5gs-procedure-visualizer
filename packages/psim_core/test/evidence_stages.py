"""The stages S5 to S9 on the messages of one release.

The test gives the stores, so the stages run on fakes or on real adapters.
"""

import json
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Final

from psim_core.binding.usecases.bind_instance_use_case import (
    BindInstanceUseCase,
)
from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.correlation.usecases.correlate_messages_use_case import (
    CorrelateMessagesUseCase,
)
from psim_core.decoding.spec_matcher import SpecMatcher
from psim_core.decoding.usecases.run_detail_pass_use_case import (
    RunDetailPassUseCase,
)
from psim_core.detection.ports.for_storing_instances import ForStoringInstances
from psim_core.detection.signature_set import SignatureSet
from psim_core.detection.usecases.detect_procedures_use_case import (
    DetectProceduresUseCase,
)
from psim_core.model import DecodeManifest, MessageDetail, MessageKey
from psim_core.model.artifact_paths import (
    DECODE_REPORT_FILE,
    TOPOLOGY_FILE,
    get_manifest_directory,
    get_scenario_directory,
    get_spec_directory,
)
from psim_core.model.audit import Caller
from psim_core.model.jobs import Identity
from psim_core.model.privacy_rules import PrivacyRules
from psim_core.model.vocabulary import ActorMethod, ReviewCheck, Role
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.pipeline.stage_result import StageResult
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_reviewer import ForStoringReviewer
from psim_core.ports.for_storing_timelines import ForStoringTimelines
from psim_core.publication.pack_privacy import PackPrivacy
from psim_core.publication.pack_withdrawer import PackWithdrawal
from psim_core.publication.ports.for_storing_pseudonym_secrets import (
    ForStoringPseudonymSecrets,
)
from psim_core.publication.usecases.activate_content_use_case import (
    ActivateContentUseCase,
)
from psim_core.publication.usecases.approve_pack_use_case import (
    ApprovalRequest,
    ApprovePackUseCase,
)
from psim_core.publication.usecases.publish_pack_use_case import (
    PublicationRequest,
    PublishPackUseCase,
)
from psim_core.publication.usecases.read_review_use_case import (
    ReadReviewUseCase,
)
from psim_core.publication.usecases.return_review_use_case import (
    ReturnReviewUseCase,
)
from psim_core.publication.usecases.set_default_pack_use_case import (
    SetDefaultPackUseCase,
)
from psim_core.publication.usecases.submit_review_use_case import (
    SubmitReviewUseCase,
)
from psim_core.publication.usecases.withdraw_pack_use_case import (
    WithdrawPackUseCase,
)
from psim_core.test.catalog_samples import CREATED_AT, TRACE
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_audit_events_adapter import FakeAuditEventsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_content_adapter import FakeContentAdapter
from psim_core.test.fake_instances_adapter import FakeInstancesAdapter
from psim_core.test.fake_message_details_adapter import (
    FakeMessageDetailsAdapter,
)
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.fake_pseudonym_secrets_adapter import (
    FakePseudonymSecretsAdapter,
)
from psim_core.test.fake_reviewer_adapter import FakeReviewerAdapter
from psim_core.test.fake_spec_entries_adapter import FakeSpecEntriesAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.fake_timelines_adapter import FakeTimelinesAdapter
from psim_core.test.message_filter_samples import FILTER_RULES
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST
from psim_core.test.signalling_samples import (
    build_decode_report,
    build_link_rules,
    build_release,
    build_screen,
    build_signature,
    build_topology,
)

CONTENT_REV: Final = "c0ffee123456"
VARIANTS: Final = ("4g/3a", "4g/3b")
LINK_RULES: Final = LinkRuleSet("1" * 12, (build_link_rules(),))
SIGNATURES: Final = SignatureSet("2" * 12, (build_signature(),))
# The number of the nested message, and of the message around it.
NESTED: Final = "1.0"
OUTER: Final = "1.7"


class ReleaseDetailsAdapter(FakeMessageDetailsAdapter):
    """Give each detail the nodes of its message. One message is nested."""

    def __init__(self, index: ForIndexingMessages) -> None:
        super().__init__()
        self._index = index

    def decode(
        self, manifest: DecodeManifest, keys: Iterable[MessageKey]
    ) -> Iterator[MessageDetail]:
        records = {item.key: item for item in self._index.retrieve(manifest)}
        for detail in super().decode(manifest, keys):
            record = records.get(detail.key)
            if record is None:
                yield detail
                continue
            nodes = {
                "src_node": record.src_node,
                "dst_node": record.dst_node,
            }
            yield detail.model_copy(
                update={
                    "summary": detail.summary.model_copy(update=nodes),
                    "parent": OUTER if detail.key == NESTED else None,
                }
            )


@dataclass(slots=True)
class EvidenceStages:
    """The stores and the time of one run."""

    index: ForIndexingMessages
    timelines: ForStoringTimelines
    instances: ForStoringInstances
    content: ForRetrievingContent
    entries: ForStoringCatalogEntries
    artifacts: ForStoringArtifacts
    time: FakeTimeAdapter
    rules: LinkRuleSet = LINK_RULES
    signatures: SignatureSet = SIGNATURES
    image: str = "image"
    events: ForStoringAuditEvents = field(
        default_factory=FakeAuditEventsAdapter
    )
    secrets: ForStoringPseudonymSecrets = field(
        default_factory=FakePseudonymSecretsAdapter
    )
    privacy: PrivacyRules = FILTER_RULES
    reviewers: ForStoringReviewer = field(default_factory=FakeReviewerAdapter)
    has_four_eyes: bool = False

    @property
    def _recorder(self) -> RunRecorder:
        return RunRecorder(self.artifacts, self.time, self.image)

    @property
    def correlate(self) -> CorrelateMessagesUseCase:
        """Return S5."""
        return CorrelateMessagesUseCase(
            self.index,
            self.timelines,
            self.entries,
            self.artifacts,
            self._recorder,
            self.rules,
        )

    @property
    def detect(self) -> DetectProceduresUseCase:
        """Return S6."""
        return DetectProceduresUseCase(
            self.index,
            self.timelines,
            self.instances,
            self.entries,
            self.artifacts,
            self._recorder,
            self.signatures,
        )

    @property
    def bind(self) -> BindInstanceUseCase:
        """Return S7."""
        return BindInstanceUseCase(
            self.index,
            self.timelines,
            self.content,
            self.entries,
            self.artifacts,
            self.time,
        )

    @property
    def detail(self) -> RunDetailPassUseCase:
        """Return S8."""
        return RunDetailPassUseCase(
            ReleaseDetailsAdapter(self.index),
            self.entries,
            self.artifacts,
            SpecMatcher(FakeSpecEntriesAdapter()),
        )

    @property
    def guard(self) -> AccessGuard:
        """Return the policy with the audit log."""
        return AccessGuard(
            self.events,
            self.time,
            ReviewerRule(self.reviewers, self.has_four_eyes),
        )

    @property
    def pack_privacy(self) -> PackPrivacy:
        """Return the privacy filter with the secrets of the traces."""
        return PackPrivacy(self.entries, self.secrets, self.privacy)

    @property
    def submit(self) -> SubmitReviewUseCase:
        """Return the use case that starts a review."""
        return SubmitReviewUseCase(
            self.content, self.entries, self.artifacts, self.guard, self.time
        )

    @property
    def return_review(self) -> ReturnReviewUseCase:
        """Return the use case that ends a review without a pack."""
        return ReturnReviewUseCase(
            self.entries, self.artifacts, self.guard, self.time
        )

    @property
    def read_review(self) -> ReadReviewUseCase:
        """Return the use case that shows a review."""
        return ReadReviewUseCase(
            self.content, self.entries, self.artifacts, self.guard
        )

    @property
    def approve(self) -> ApprovePackUseCase:
        """Return the first part of S9."""
        return ApprovePackUseCase(
            content=self.content,
            entries=self.entries,
            artifacts=self.artifacts,
            guard=self.guard,
            time=self.time,
            privacy=self.pack_privacy,
        )

    @property
    def publish(self) -> PublishPackUseCase:
        """Return the second part of S9."""
        return PublishPackUseCase(
            self.content,
            self.entries,
            self.artifacts,
            self.guard,
            self.pack_privacy,
        )

    @property
    def withdraw(self) -> WithdrawPackUseCase:
        """Return the use case that takes a pack away."""
        return WithdrawPackUseCase(self.entries, self.artifacts, self.guard)

    @property
    def set_default(self) -> SetDefaultPackUseCase:
        """Return the use case that chooses the first pack."""
        return SetDefaultPackUseCase(self.artifacts, self.guard)

    @property
    def activate(self) -> ActivateContentUseCase:
        """Return the use case that shows a build of the content."""
        return ActivateContentUseCase(self.content, self.artifacts, self.guard)

    def find_instance(self, manifest_id: str) -> str:
        """Run S5 and S6, and return the only instance."""
        correlation_rev = self.correlate.execute(manifest_id).identifier
        detection_rev = self.detect.execute(correlation_rev).identifier
        (instance,) = self.entries.retrieve_instances(detection_rev)
        return instance.instance_id

    def prepare_pack(
        self, manifest_id: str, content_rev: str = CONTENT_REV
    ) -> str:
        """Run S5 to S8 and return the instance."""
        instance_id = self.find_instance(manifest_id)
        self.bind.execute(instance_id, content_rev)
        self.detail.execute(instance_id)
        return instance_id

    def approve_pack(self, instance_id: str, **changes: Any) -> str:
        """Send the bindings, approve them, and return the pack."""
        request = build_approval(instance_id, **changes)
        self.submit.execute(instance_id, request.content_rev, CUSTODIAN)
        return self.approve.execute(request, REVIEWER).identifier

    def publish_pack(self, pack_id: str, **changes: Any) -> StageResult:
        """Publish an approved pack."""
        return self.publish.execute(
            PublicationRequest(pack_id, **changes), REVIEWER
        )

    def withdraw_pack(self, pack_id: str) -> PackWithdrawal:
        """Take a pack away from the viewers."""
        return self.withdraw.execute(pack_id, "a wrong message", REVIEWER)


def build_person(name: str, *roles: Role) -> Caller:
    """Build a person who works on the server."""
    return Caller(
        identity=Identity(subject=name, name=name, roles=frozenset(roles)),
        method=ActorMethod.CLI,
    )


CUSTODIAN: Final = build_person("custodian01", Role.TRACE_CUSTODIAN)
REVIEWER: Final = build_person("reviewer02", Role.REVIEWER)
ADMIN: Final = build_person("admin03", Role.ADMIN)


def build_approval(instance_id: str, **changes: Any) -> ApprovalRequest:
    """Build an approval with an answer to each question."""
    values: dict[str, Any] = {
        "instance_id": instance_id,
        "content_rev": CONTENT_REV,
        "checks": frozenset(ReviewCheck),
    }
    return ApprovalRequest(**(values | changes))


def store_content(
    artifacts: ForStoringArtifacts,
    content_rev: str = CONTENT_REV,
    steps: Sequence[Mapping[str, Any]] = (),
) -> None:
    """Store a build of the content with the screens of the release."""
    screen = build_screen(*steps).model_dump(
        mode="json", by_alias=True, exclude_none=True
    )
    text = {"vi": "x"}
    common = {
        "title": text,
        "summary": text,
        "scope": "P1",
        "before": {"ecm": "ECM-CONNECTED"},
        "after": {"ecm": "ECM-IDLE"},
    }
    head = {"schema_version": 1, "content_rev": content_rev}
    files: dict[str, Any] = {
        "index.json": head
        | {
            "story": None,
            "topologies": [],
            "states": None,
            "variants": [
                common
                | {
                    "variant": name,
                    "path": f"{name}.json",
                    "screens": ["main"],
                }
                for name in VARIANTS
            ],
        }
    }
    for name in VARIANTS:
        files[f"{name}.json"] = (
            head
            | common
            | {
                "variant": name,
                "spec_refs": [{"doc": "TS 23.401", "clause": "1"}],
                "signature": name,
                "screens": [screen],
            }
        )
    specs: dict[str, Any] = {"index.json": head | {"entries": []}}
    for directory, documents in (
        (get_scenario_directory(content_rev), files),
        (get_spec_directory(content_rev), specs),
    ):
        for path, document in documents.items():
            artifacts.store(directory / path, json.dumps(document).encode())


def build_fake_stages(
    directory: Path,
    artifacts: ForStoringArtifacts | None = None,
    entries: ForStoringCatalogEntries | None = None,
) -> EvidenceStages:
    """Build the stages on fakes, with the index and the content in place.

    A test of one real adapter gives it here.
    """
    artifacts = artifacts or FakeArtifactsAdapter(directory)
    entries = entries or FakeCatalogEntriesAdapter()
    entries.store_trace(TRACE)
    entries.store_manifest(PLAIN_MANIFEST, "custodian01", CREATED_AT)
    index = FakeMessagesAdapter(artifacts)
    index.store(PLAIN_MANIFEST, build_release())
    place = get_manifest_directory(INPUTS.trace_id, PLAIN_MANIFEST.manifest_id)
    artifacts.store(place / TOPOLOGY_FILE, build_topology().to_json())
    artifacts.store(place / DECODE_REPORT_FILE, build_decode_report().to_json())
    store_content(artifacts)
    return EvidenceStages(
        index=index,
        timelines=FakeTimelinesAdapter(artifacts),
        instances=FakeInstancesAdapter(artifacts),
        content=FakeContentAdapter(artifacts),
        entries=entries,
        artifacts=artifacts,
        time=FakeTimeAdapter(CREATED_AT),
    )
