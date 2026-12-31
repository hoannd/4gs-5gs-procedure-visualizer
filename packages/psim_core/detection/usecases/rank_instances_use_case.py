"""Choose what a person sees first after stage S6 (SAD C.2.4 and C.7.6)."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final

from psim_core.detection.input_recognition import recognize_input
from psim_core.detection.instance_ranking import (
    RankedInstance,
    estimate_bound_steps,
    rank_instances,
)
from psim_core.model import ProcedureInstance, UEContext
from psim_core.model.scenario import BuiltVariant, ScenarioIndex
from psim_core.model.vocabulary import (
    DecodeQuality,
    InputKind,
    InstanceOrigin,
    OutcomeCategory,
)
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

_SCENARIO: Final = PurePosixPath("scenario")


@dataclass(frozen=True, slots=True)
class InstanceOverview:
    """The kind of the input, and the instances in their order."""

    input_kind: InputKind
    # The instance to open at once. None when a person must choose.
    proposed: ProcedureInstance | None
    instances: Sequence[RankedInstance]


class RankInstancesUseCase:
    """Read one detection. This use case writes nothing.

    The estimate of the steps depends on the build of the content, and S6
    does not. So the order is no part of the result of S6.
    """

    def __init__(
        self,
        index: ForIndexingMessages,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
    ) -> None:
        """Take the ports to the messages, the scenarios and the catalog."""
        self._index = index
        self._content = content
        self._entries = entries

    def execute(
        self,
        detection_rev: str,
        content_rev: str | None = None,
        wanted: OutcomeCategory = OutcomeCategory.SUCCESS,
    ) -> InstanceOverview:
        """Recognize the kind of the input and rank the instances.

        Args:
            detection_rev: The detection to read.
            content_rev: The build with the scenarios. Without it, the
                expected steps do not count.
            wanted: The outcome that comes first.

        Raises:
            NotFoundError: The detection or the build does not exist.
        """
        run = self._entries.retrieve_detection(detection_rev)
        instances = self._entries.retrieve_instances(detection_rev)
        contexts = self._entries.retrieve_contexts(run.inputs.correlation_rev)
        ranked = rank_instances(
            instances,
            self._estimate_steps(instances, contexts, content_rev),
            self._count_partial_messages(instances),
            wanted,
        )
        # What a person adds says nothing about the kind of the trace.
        recognized = recognize_input(
            contexts,
            [
                item
                for item in instances
                if item.origin is InstanceOrigin.DETECTED
            ],
        )
        return InstanceOverview(
            input_kind=recognized.kind,
            proposed=next(
                (
                    item.instance
                    for item in ranked
                    if item.instance.variant_key == recognized.variant_key
                ),
                None,
            ),
            instances=ranked,
        )

    def _estimate_steps(
        self,
        instances: Sequence[ProcedureInstance],
        contexts: Sequence[UEContext],
        content_rev: str | None,
    ) -> dict[str, int]:
        if content_rev is None:
            return {}
        index = ScenarioIndex.from_json(
            self._content.retrieve(content_rev, _SCENARIO / "index.json")
        )
        found = {item.variant_key for item in instances}
        scenarios = {
            entry.variant: BuiltVariant.from_json(
                self._content.retrieve(content_rev, _SCENARIO / entry.path)
            )
            for entry in index.variants
            if entry.variant in found
        }
        interfaces = {item.ue_id: item.interfaces.keys() for item in contexts}
        return {
            item.instance_id: estimate_bound_steps(
                scenarios[item.variant_key], item, interfaces[item.ue_id]
            )
            for item in instances
            if item.variant_key in scenarios
        }

    def _count_partial_messages(
        self, instances: Sequence[ProcedureInstance]
    ) -> dict[str, int]:
        if not instances:
            return {}
        manifest = self._entries.retrieve_instance_manifest(
            instances[0].instance_id
        )
        keys = {
            match.message_key
            for item in instances
            for match in item.message_keys
        }
        partial = {
            record.key
            for record in self._index.retrieve(manifest, keys)
            if record.decode_quality is DecodeQuality.PARTIAL
        }
        return {
            item.instance_id: sum(
                match.message_key in partial for match in item.message_keys
            )
            for item in instances
        }
