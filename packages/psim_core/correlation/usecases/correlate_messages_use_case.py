"""Stage S5: group the messages of a Message Index by UE."""

from typing import Final

from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.correlation.single_ue_correlation import correlate_single_ue
from psim_core.model import CorrelationRun
from psim_core.model.artifact_paths import (
    CORRELATION_FILE,
    get_correlation_directory,
)
from psim_core.model.run_records import (
    CorrelationInputs,
    compute_correlation_rev,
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


class CorrelateMessagesUseCase:
    """Write the UE Contexts and the UE Timeline of one Decode Manifest."""

    def __init__(  # noqa: PLR0913, PLR0917 - one for each port
        self,
        index: ForIndexingMessages,
        timelines: ForStoringTimelines,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        recorder: RunRecorder,
        rules: LinkRuleSet,
    ) -> None:
        """Take the ports, the recorder and the link rules of the content."""
        self._index = index
        self._timelines = timelines
        self._entries = entries
        self._artifacts = artifacts
        self._recorder = recorder
        self._rules = rules

    def execute(self, manifest_id: str) -> StageResult:
        """Correlate the messages, and make the result the current one.

        Returns:
            The `correlation_rev`.

        Raises:
            NotFoundError: The manifest does not exist, or S4 is not
                complete.
            InputDataError: The trace has two subscribers, or a link rule is
                not available yet.
        """
        self._rules.check()
        manifest = self._entries.retrieve_manifest(manifest_id)
        inputs = CorrelationInputs(
            manifest_id=manifest_id,
            link_rules_rev=self._rules.link_rules_rev,
            engine_rev=ENGINE_REV,
            manual_links=(),
        )
        revision = compute_correlation_rev(inputs)
        path = (
            get_correlation_directory(
                manifest.inputs.trace_id, manifest_id, revision
            )
            / CORRELATION_FILE
        )
        # The stage writes this directory last, so it marks a full result.
        if self._artifacts.exists(path):
            run = CorrelationRun.from_json(self._artifacts.retrieve(path))
            self._entries.store_correlation(
                run, self._entries.retrieve_contexts(revision)
            )
            return StageResult(revision, was_cached=True)
        with self._recorder.record(manifest, Stage.CORRELATE):
            result = correlate_single_ue(
                list(self._index.retrieve(manifest)), self._rules, revision
            )
            run = CorrelationRun.from_inputs(inputs, result.quality)
            self._entries.store_correlation(run, result.contexts)
            self._timelines.store(
                manifest, run, result.contexts, result.timeline
            )
        return StageResult(revision, was_cached=False)
