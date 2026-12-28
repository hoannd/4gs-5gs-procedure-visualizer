from collections.abc import Sequence

from psim_core.model import DecodeManifest, DetectionRun, ProcedureInstance
from psim_core.model.artifact_paths import (
    DETECTION_FILE,
    get_detection_directory,
)
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts


class FakeInstancesAdapter:
    """Store only `detection.json`. The catalog has the instances."""

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        self._artifacts = artifacts

    def store(
        self,
        manifest: DecodeManifest,
        run: DetectionRun,
        instances: Sequence[ProcedureInstance],
    ) -> None:
        del instances
        path = get_detection_directory(
            manifest.inputs.trace_id, manifest.manifest_id, run.detection_rev
        )
        self._artifacts.store(path / DETECTION_FILE, run.to_json())
