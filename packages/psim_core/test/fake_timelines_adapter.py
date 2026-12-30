from collections.abc import Iterable, Sequence

from psim_core.model import CorrelationRun, DecodeManifest, UEContext
from psim_core.model.artifact_paths import (
    CORRELATION_FILE,
    get_correlation_directory,
)
from psim_core.model.errors import NotFoundError
from psim_core.model.timeline import TimelineEntry
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts


class FakeTimelinesAdapter:
    """Keep the timelines in memory, and `correlation.json` in the store."""

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        self._artifacts = artifacts
        self._timelines: dict[tuple[str, str], list[TimelineEntry]] = {}

    def store(
        self,
        manifest: DecodeManifest,
        run: CorrelationRun,
        contexts: Sequence[UEContext],
        timeline: Iterable[TimelineEntry],
    ) -> None:
        del contexts
        path = get_correlation_directory(
            manifest.inputs.trace_id, manifest.manifest_id, run.correlation_rev
        )
        self._artifacts.store(path / CORRELATION_FILE, run.to_json())
        key = manifest.manifest_id, run.correlation_rev
        self._timelines[key] = list(timeline)

    def retrieve(
        self,
        manifest: DecodeManifest,
        correlation_rev: str,
        ue_id: str | None = None,
    ) -> Sequence[TimelineEntry]:
        try:
            entries = self._timelines[manifest.manifest_id, correlation_rev]
        except KeyError:
            raise NotFoundError(f"no timeline {correlation_rev}") from None
        return [item for item in entries if ue_id in {None, item.ue_id}]
