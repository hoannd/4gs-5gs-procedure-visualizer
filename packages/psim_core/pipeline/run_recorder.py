"""Write `run.json`, the notes about the runs of a Decode Manifest."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime

from psim_core.model import DecodeManifest, RunRecord
from psim_core.model.artifact_paths import RUN_FILE, get_manifest_directory
from psim_core.model.vocabulary import Stage
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts


class RunRecorder:
    """Measure the stages that run under a Decode Manifest.

    Two stages of one trace never run at the same time (C.1.2), so nobody
    else writes the file between the read and the write.
    """

    def __init__(
        self, artifacts: ForStoringArtifacts, time: ForReadingTime, image: str
    ) -> None:
        """Take the stores and the digest of the image that runs."""
        self._artifacts = artifacts
        self._time = time
        self._image = image

    @contextmanager
    def record(
        self, manifest: DecodeManifest, stage: Stage
    ) -> Iterator[datetime]:
        """Add the time of the block to `run.json`.

        A block that raises an exception leaves no note. The record keeps the
        time of the first run and names the image of the last one.

        Yields:
            The start of the stage.
        """
        started_at = self._time.read()
        yield started_at
        seconds = (self._time.read() - started_at).total_seconds()
        path = (
            get_manifest_directory(
                manifest.inputs.trace_id, manifest.manifest_id
            )
            / RUN_FILE
        )
        created_at = started_at
        stage_seconds: dict[str, float] = {}
        if self._artifacts.exists(path):
            known = RunRecord.from_json(self._artifacts.retrieve(path))
            created_at = known.created_at
            stage_seconds.update(known.stage_seconds)
        # The clock of a machine can go back.
        stage_seconds[stage.value] = max(seconds, 0.0)
        record = RunRecord(
            schema_version=1,
            manifest_id=manifest.manifest_id,
            created_at=created_at,
            image=self._image,
            stage_seconds=stage_seconds,
        )
        self._artifacts.store(path, record.to_json())
