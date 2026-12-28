"""Stage S6: find the procedures of each UE."""

from typing import Final

from psim_core.detection.instance_builder import UEMessages, build_instance
from psim_core.detection.ports.for_storing_instances import (
    ForStoringInstances,
)
from psim_core.detection.signature_matcher import Candidate, find_candidates
from psim_core.detection.signature_set import SignatureSet
from psim_core.model import (
    DecodeManifest,
    DetectionRun,
    MessageRecord,
    ProcedureInstance,
)
from psim_core.model.artifact_paths import (
    DETECTION_FILE,
    get_detection_directory,
)
from psim_core.model.run_records import (
    DetectionCounts,
    DetectionInputs,
    compute_detection_rev,
)
from psim_core.model.vocabulary import Stage
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.pipeline.stage_result import StageResult
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_timelines import ForStoringTimelines

# Raise this number when the algorithm gives other results.
ENGINE_REV: Final = 1
_INCOMPLETE: Final = "incomplete::"


class DetectProceduresUseCase:
    """Write the Procedure Instances of one correlation."""

    def __init__(  # noqa: PLR0913, PLR0917 - one for each port
        self,
        index: ForIndexingMessages,
        timelines: ForStoringTimelines,
        instances: ForStoringInstances,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        recorder: RunRecorder,
        signatures: SignatureSet,
    ) -> None:
        """Take the ports, the recorder and the signatures of the content."""
        self._index = index
        self._timelines = timelines
        self._instances = instances
        self._entries = entries
        self._artifacts = artifacts
        self._recorder = recorder
        self._signatures = signatures

    def execute(self, correlation_rev: str) -> StageResult:
        """Find the procedures, and make the result the current one.

        Returns:
            The `detection_rev`.

        Raises:
            NotFoundError: The correlation does not exist.
            InputDataError: A signature has a part that is not available yet.
        """
        self._signatures.list_simple()
        correlation = self._entries.retrieve_correlation(correlation_rev)
        manifest = self._entries.retrieve_manifest(
            correlation.inputs.manifest_id
        )
        inputs = DetectionInputs(
            correlation_rev=correlation_rev,
            signature_rev=self._signatures.signature_rev,
            engine_rev=ENGINE_REV,
            overrides={},
        )
        revision = compute_detection_rev(inputs)
        path = (
            get_detection_directory(
                manifest.inputs.trace_id, manifest.manifest_id, revision
            )
            / DETECTION_FILE
        )
        # The stage writes this directory last, so it marks a full result.
        if self._artifacts.exists(path):
            self._entries.store_detection(
                DetectionRun.from_json(self._artifacts.retrieve(path)),
                self._entries.retrieve_instances(revision),
            )
            return StageResult(revision, was_cached=True)
        with self._recorder.record(manifest, Stage.DETECT):
            instances = self._detect(manifest, correlation_rev, revision)
            run = DetectionRun.from_inputs(
                inputs,
                DetectionCounts(
                    instances=len(instances),
                    incomplete=sum(
                        instance.outcome.startswith(_INCOMPLETE)
                        for instance in instances
                    ),
                ),
            )
            self._entries.store_detection(run, instances)
            self._instances.store(manifest, run, instances)
        return StageResult(revision, was_cached=False)

    def _detect(
        self, manifest: DecodeManifest, correlation_rev: str, revision: str
    ) -> list[ProcedureInstance]:
        contexts = self._entries.retrieve_contexts(correlation_rev)
        timeline = {
            entry.message_key: entry
            for entry in self._timelines.retrieve(manifest, correlation_rev)
        }
        messages: dict[str, list[MessageRecord]] = {
            context.ue_id: [] for context in contexts
        }
        for record in self._index.retrieve(manifest):
            ue_id = timeline[record.key].ue_id
            if ue_id is not None:
                messages[ue_id].append(record)
        found: list[tuple[Candidate, UEMessages]] = []
        for context in contexts:
            records = sorted(messages[context.ue_id], key=_get_place)
            ue = UEMessages(context, records, timeline)
            found += [
                (candidate, ue)
                for signature in self._signatures.list_simple()
                for candidate in find_candidates(signature, records)
            ]
        found.sort(
            key=lambda item: (
                *_get_place(item[0].start),
                item[0].signature.family,
            )
        )
        return [
            build_instance(revision, number, candidate, ue)
            for number, (candidate, ue) in enumerate(found, start=1)
        ]


def _get_place(record: MessageRecord) -> tuple[int, int, int]:
    return record.ts, record.frame, record.sub
