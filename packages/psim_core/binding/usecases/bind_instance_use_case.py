"""Stage S7: bind the steps of a scenario to the messages of an instance."""

from pathlib import PurePosixPath
from typing import Final

from psim_core.binding.bound_step import BoundStep
from psim_core.binding.hidden_traffic import find_hidden_traffic
from psim_core.binding.variant_binder import TraceEvidence, VariantBinder
from psim_core.model import (
    Binding,
    ContentRevision,
    DecodeManifest,
    MessageRecord,
    ProcedureInstance,
    TopologyMap,
)
from psim_core.model.artifact_paths import (
    DECODE_REPORT_FILE,
    TOPOLOGY_FILE,
    get_manifest_directory,
)
from psim_core.model.errors import NotFoundError
from psim_core.model.run_records import DecodeReport
from psim_core.model.scenario import (
    BuiltVariant,
    MessageStep,
    ScenarioIndex,
)
from psim_core.model.vocabulary import ReviewState, ReviewStatus
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_timelines import ForStoringTimelines

_SCENARIO: Final = PurePosixPath("scenario")
# The signature has the core of a procedure only, so look a little further
# on both sides (1 s, phase 0 of C.8.2).
_MARGIN: Final = 1_000_000_000


class BindInstanceUseCase:
    """Write a draft binding for each message step of the variant."""

    def __init__(  # noqa: PLR0913, PLR0917 - one for each port
        self,
        index: ForIndexingMessages,
        timelines: ForStoringTimelines,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        time: ForReadingTime,
    ) -> None:
        """Take the ports that the stage needs."""
        self._index = index
        self._timelines = timelines
        self._content = content
        self._entries = entries
        self._artifacts = artifacts
        self._time = time

    def execute(self, instance_id: str, content_rev: str) -> StageResult:
        """Bind all screens of the variant that S6 chose.

        Bindings that wait for a review, or that a person approved, stay
        as they are.

        Returns:
            The `instance_id`.

        Raises:
            NotFoundError: The instance or the build of the content does not
                exist, or the content does not have the variant.
        """
        instance = self._entries.retrieve_instance(instance_id)
        self._store_content_revision(content_rev)
        known = self._entries.retrieve_bindings(instance_id, content_rev)
        if any(
            item.review_status is not ReviewStatus.DRAFT for item in known
        ) or self._is_submitted(instance_id, content_rev):
            return StageResult(instance_id, was_cached=True)
        variant = BuiltVariant.from_json(
            self._content.retrieve(
                content_rev, _SCENARIO / f"{instance.variant_key}.json"
            )
        )
        manifest = self._entries.retrieve_instance_manifest(instance_id)
        directory = get_manifest_directory(
            manifest.inputs.trace_id, manifest.manifest_id
        )
        topology = TopologyMap.from_json(
            self._artifacts.retrieve(directory / TOPOLOGY_FILE)
        )
        report = DecodeReport.from_json(
            self._artifacts.retrieve(directory / DECODE_REPORT_FILE)
        )
        records, interfaces = self._read_messages(manifest, instance)
        evidence = TraceEvidence(
            topology=topology,
            records=records,
            signed_keys={item.message_key for item in instance.message_keys},
            interfaces=interfaces,
            hidden_traffic=tuple(
                find_hidden_traffic(
                    report.tls, topology, instance.t_start, instance.t_end
                )
            ),
        )
        bindings = [
            _build_binding(instance, content_rev, variant.variant, bound)
            for bound in VariantBinder(variant.screens, evidence).bind()
        ]
        self._entries.store_bindings(bindings)
        return StageResult(instance_id, was_cached=False)

    def _is_submitted(self, instance_id: str, content_rev: str) -> bool:
        try:
            review = self._entries.retrieve_review(instance_id, content_rev)
        except NotFoundError:
            return False
        return review.state is ReviewState.SUBMITTED

    def _read_messages(
        self, manifest: DecodeManifest, instance: ProcedureInstance
    ) -> tuple[list[MessageRecord], set[str]]:
        """Return the messages around the instance, and all interfaces."""
        detection = self._entries.retrieve_detection(instance.detection_rev)
        revision = detection.inputs.correlation_rev
        keys = [
            entry.message_key
            for entry in self._timelines.retrieve(manifest, revision)
            if entry.ue_id == instance.ue_id
        ]
        first = instance.t_start - _MARGIN
        last = instance.t_end + _MARGIN
        records = [
            record
            for record in self._index.retrieve(manifest, keys)
            if first <= record.ts <= last
            and record.dup_of is None
            and record.retrans_of is None
        ]
        interfaces = {
            interface
            for context in self._entries.retrieve_contexts(revision)
            if context.ue_id == instance.ue_id
            for interface in context.interfaces
        }
        return records, interfaces

    def _store_content_revision(self, content_rev: str) -> None:
        try:
            self._entries.retrieve_content_revision(content_rev)
        except NotFoundError:
            pass
        else:
            return
        index = ScenarioIndex.from_json(
            self._content.retrieve(content_rev, _SCENARIO / "index.json")
        )
        variants = {}
        for entry in index.variants:
            variant = BuiltVariant.from_json(
                self._content.retrieve(content_rev, _SCENARIO / entry.path)
            )
            variants[variant.variant] = tuple(
                f"{variant.variant}/{screen.key}/{step.id}"
                for screen in variant.screens
                for step in screen.steps
                if isinstance(step, MessageStep)
            )
        self._entries.store_content_revision(
            ContentRevision(
                content_rev=content_rev,
                built_at=self._time.read(),
                variants=variants,
            )
        )


def _build_binding(
    instance: ProcedureInstance,
    content_rev: str,
    variant: str,
    bound: BoundStep,
) -> Binding:
    return Binding(
        instance_id=instance.instance_id,
        step_id=f"{variant}/{bound.screen}/{bound.step.id}",
        content_rev=content_rev,
        state=bound.state,
        message_keys=tuple(record.key for record in bound.messages),
        alternatives=tuple(record.key for record in bound.alternatives),
        hidden_connections=bound.connections,
        decode_quality=bound.decode_quality,
        method=bound.method,
        confidence=bound.confidence,
        reason=bound.reason,
    )
