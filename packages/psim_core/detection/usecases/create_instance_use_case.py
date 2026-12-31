"""Add an instance that S6 did not find (SAD C.7.3 and E.5.3)."""

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final

from psim_core.detection.signature_matcher import SUCCESS
from psim_core.model import CorrelationRun, DecodeManifest, ProcedureInstance
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.catalog import InstanceConfidence, InterfaceCoverage
from psim_core.model.errors import InputDataError, NotFoundError, StateError
from psim_core.model.identifiers import parse_run_counter
from psim_core.model.scenario import BuiltVariant
from psim_core.model.vocabulary import (
    AuditObjectKind,
    CipherState,
    InstanceOrigin,
)
from psim_core.pipeline.active_content import read_active_content
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_timelines import ForStoringTimelines

_EVENT: Final = "create_instance"
# No signature ran, so no family of the content names this instance.
_FAMILY: Final = "manual"
# The score tells how sure S6 is, and here a person decided.
_NO_CONFIDENCE: Final = InstanceConfidence(
    score=0, completeness=0, ending=0, classification=0, linking=0
)


@dataclass(frozen=True, slots=True)
class NewInstance:
    """What a person saw in the timeline of a UE."""

    ue_id: str
    variant_key: str
    # The first and the last time, in nanoseconds.
    t_start: int
    t_end: int
    outcome: str = SUCCESS


class CreateInstanceUseCase:
    """Put an instance by hand into the current detection.

    S6 counts its own instances only. So this one has another kind of number,
    and a new run of S6 with the same input leaves it in place.
    """

    def __init__(  # noqa: PLR0913, PLR0917 - one for each port
        self,
        index: ForIndexingMessages,
        timelines: ForStoringTimelines,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the ports and the policy."""
        self._index = index
        self._timelines = timelines
        self._content = content
        self._entries = entries
        self._artifacts = artifacts
        self._guard = guard

    def execute(
        self, new: NewInstance, content_rev: str | None, caller: Caller
    ) -> ProcedureInstance:
        """Return the new instance.

        Args:
            new: The UE, the variant and the time.
            content_rev: The build of the content that has the variant. None
                means the build that the viewers see now.
            caller: Who asks.

        Raises:
            NotFoundError: The UE does not exist, or the caller may not know
                that it exists. Or the build does not have the variant.
            AccessDeniedError: No role of the caller allows it.
            StateError: The UE is from an older correlation.
            InputDataError: The UE has no message in this time.
            ConflictError: Somebody else made an instance at the same moment.
        """
        manifest, requester = check_result(
            new.ue_id,
            lambda: self._find_manifest(new.ue_id),
            caller,
            Action.RUN_PIPELINE,
            self._guard,
            self._entries,
        )
        content_rev = content_rev or read_active_content(self._artifacts)
        scenario = BuiltVariant.from_json(
            self._content.retrieve(
                content_rev,
                PurePosixPath("scenario") / f"{new.variant_key}.json",
            )
        )
        correlation = self._find_run(new.ue_id)
        detection = self._entries.retrieve_current_detection(
            manifest.manifest_id
        )
        if detection.inputs.correlation_rev != correlation.correlation_rev:
            raise StateError(
                f"{new.ue_id} is from an older correlation; choose the UE in "
                "the current one"
            )
        instance = self._build(new, scenario, manifest, detection.detection_rev)
        # First, so a run that stops here cannot lose the event.
        self._guard.record(
            requester,
            _EVENT,
            AuditObject(
                kind=AuditObjectKind.INSTANCE, object_id=instance.instance_id
            ),
            details={"variant": new.variant_key},
        )
        self._entries.store_manual_instance(instance)
        return instance

    def _build(
        self,
        new: NewInstance,
        scenario: BuiltVariant,
        manifest: DecodeManifest,
        detection_rev: str,
    ) -> ProcedureInstance:
        keys = [
            entry.message_key
            for entry in self._timelines.retrieve(
                manifest, self._find_run(new.ue_id).correlation_rev, new.ue_id
            )
        ]
        messages = [
            record
            for record in self._index.retrieve(manifest, keys)
            if new.t_start <= record.ts <= new.t_end and record.dup_of is None
        ]
        if not messages:
            raise InputDataError(f"{new.ue_id} has no message in this time")
        numbers = [
            parse_run_counter(item.instance_id)[1]
            for item in self._entries.retrieve_instances(detection_rev)
            if item.origin is InstanceOrigin.MANUAL
        ]
        run = detection_rev.removeprefix("dt-")
        return ProcedureInstance.from_document(
            {
                "instance_id": f"pi-{run}-m{max(numbers, default=0) + 1}",
                "detection_rev": detection_rev,
                "ue_id": new.ue_id,
                "family": _FAMILY,
                # 7a has no signature, but a person may still choose it (C.7.6).
                "signature_id": scenario.signature or _FAMILY,
                "variant_key": new.variant_key,
                "outcome": new.outcome,
                "confidence": _NO_CONFIDENCE.model_dump(),
                "t_start": new.t_start,
                "t_end": new.t_end,
                # No condition of a signature was met.
                "message_keys": [],
                "coverage": InterfaceCoverage(
                    present=tuple(
                        sorted(
                            {
                                item.interface
                                for item in messages
                                if item.interface
                            }
                        )
                    ),
                    absent=(),
                ).model_dump(mode="json"),
                "ciphered_count": sum(
                    item.cipher_state is CipherState.CIPHERED
                    for item in messages
                ),
                "closed_by": None,
                "origin": InstanceOrigin.MANUAL.value,
            }
        )

    def _find_manifest(self, ue_id: str) -> DecodeManifest:
        run = self._find_run(ue_id)
        contexts = self._entries.retrieve_contexts(run.correlation_rev)
        if all(item.ue_id != ue_id for item in contexts):
            raise NotFoundError(f"no UE {ue_id}")
        return self._entries.retrieve_manifest(run.inputs.manifest_id)

    def _find_run(self, ue_id: str) -> CorrelationRun:
        # The ID of a UE starts with the hash of its correlation (B.5.6).
        revision = ue_id.removeprefix("ue-").rpartition("-")[0]
        return self._entries.retrieve_correlation(f"cr-{revision}")
