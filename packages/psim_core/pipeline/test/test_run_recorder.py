from datetime import timedelta
from pathlib import Path

import pytest

from psim_core.model import RunRecord
from psim_core.model.artifact_paths import RUN_FILE, get_manifest_directory
from psim_core.model.vocabulary import Stage
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.test.catalog_samples import (
    CREATED_AT,
    MANIFEST,
    MANIFEST_ID,
    TRACE_ID,
)
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter

PATH = get_manifest_directory(TRACE_ID, MANIFEST_ID) / RUN_FILE


@pytest.fixture
def artifacts(tmp_path: Path) -> FakeArtifactsAdapter:
    return FakeArtifactsAdapter(tmp_path)


def _record(
    artifacts: FakeArtifactsAdapter,
    time: FakeTimeAdapter,
    stage: Stage,
    seconds: float,
    image: str = "image-1",
) -> RunRecord:
    with RunRecorder(artifacts, time, image).record(MANIFEST, stage):
        time.now += timedelta(seconds=seconds)
    return RunRecord.from_json(artifacts.retrieve(PATH))


def test_given_two_stages_when_recorded_then_one_file_has_both(
    artifacts: FakeArtifactsAdapter,
) -> None:
    time = FakeTimeAdapter(CREATED_AT)

    _record(artifacts, time, Stage.DECIPHER, 1.5)
    record = _record(artifacts, time, Stage.INDEX, 20, image="image-2")

    assert record.created_at == CREATED_AT
    assert record.image == "image-2"
    assert record.stage_seconds == {"decipher": 1.5, "index": 20}


def test_given_clock_that_goes_back_when_recorded_then_time_is_zero(
    artifacts: FakeArtifactsAdapter,
) -> None:
    record = _record(
        artifacts, FakeTimeAdapter(CREATED_AT), Stage.INDEX, seconds=-3
    )

    assert record.stage_seconds == {"index": 0}


def test_given_stage_that_fails_when_recorded_then_no_note(
    artifacts: FakeArtifactsAdapter,
) -> None:
    recorder = RunRecorder(artifacts, FakeTimeAdapter(CREATED_AT), "image")

    with (
        pytest.raises(RuntimeError),
        recorder.record(MANIFEST, Stage.INDEX),
    ):
        raise RuntimeError("the stage failed")

    assert not artifacts.exists(PATH)
