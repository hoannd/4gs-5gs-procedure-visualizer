"""Collect what a reviewer must look at (SAD table C8-5)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from psim_core.model import DecodeManifest
from psim_core.model.access import Action
from psim_core.model.artifact_paths import (
    DECODE_REPORT_FILE,
    get_manifest_directory,
)
from psim_core.model.audit import Caller
from psim_core.model.catalog import Binding, ProcedureInstance
from psim_core.model.review import BindingReview
from psim_core.model.run_records import DecodeReport, NASContextReport
from psim_core.model.vocabulary import BindingState, PrivacyProfile
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.manifest_access import check_result
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.binding_set import BindingSetReader, find_review


@dataclass(frozen=True, slots=True)
class ReviewSheet:
    """The facts for each question of the review."""

    # None before the first submission.
    review: BindingReview | None
    instance: ProcedureInstance
    manifest: DecodeManifest
    # Step to the reason, for the steps that need a confirmation.
    steps_to_confirm: Mapping[str, str]
    # Lifeline to the node of the trace.
    roles: Mapping[str, str]
    # Step to the reason, for the steps without a packet.
    missing_packets: Mapping[str, str]
    nas_contexts: Sequence[NASContextReport]
    privacy_profile: PrivacyProfile
    # In the order of the steps of the variant.
    bindings: Sequence[Binding]


class ReadReviewUseCase:
    """Show the state of a review and the facts behind its questions."""

    def __init__(
        self,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        guard: AccessGuard,
    ) -> None:
        """Take the stores and the policy."""
        self._reader = BindingSetReader(content, entries, artifacts)
        self._entries = entries
        self._artifacts = artifacts
        self._guard = guard

    def execute(
        self, instance_id: str, content_rev: str, caller: Caller
    ) -> ReviewSheet:
        """Return the sheet of one binding set.

        Raises:
            NotFoundError: The instance or the build does not exist, or the
                caller may not know that it exists.
            AccessDeniedError: No role of the caller allows it.
            StateError: S7 or S8 did not run.
        """
        manifest, _ = check_result(
            instance_id,
            lambda: self._entries.retrieve_instance_manifest(instance_id),
            caller,
            Action.VIEW_TRACE,
            self._guard,
            self._entries,
        )
        material = self._reader.read(manifest, instance_id, content_rev)
        directory = get_manifest_directory(
            manifest.inputs.trace_id, manifest.manifest_id
        )
        report = DecodeReport.from_json(
            self._artifacts.retrieve(directory / DECODE_REPORT_FILE)
        )
        return ReviewSheet(
            review=find_review(self._entries, instance_id, content_rev),
            instance=material.instance,
            manifest=manifest,
            steps_to_confirm=material.find_steps_to_confirm(),
            roles=material.find_roles(),
            missing_packets={
                item.step_id: item.reason or ""
                for item in material.bindings
                if item.state is BindingState.NO_PACKET
            },
            nas_contexts=report.nas,
            privacy_profile=PrivacyProfile.PSEUDONYMIZED,
            bindings=material.bindings,
        )
