"""The use case that prepares the list of instances (SAD C.7.6)."""

from pathlib import Path

import pytest

from psim_core.detection.usecases.rank_instances_use_case import (
    RankInstancesUseCase,
)
from psim_core.model.errors import NotFoundError
from psim_core.model.vocabulary import DecodeQuality, InputKind
from psim_core.test.evidence_stages import (
    CONTENT_REV,
    EvidenceStages,
    build_fake_stages,
)
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.pipeline_samples import PLAIN_MANIFEST
from psim_core.test.signalling_samples import build_release


@pytest.fixture
def stages(tmp_path: Path) -> EvidenceStages:
    return build_fake_stages(tmp_path)


def _detect(stages: EvidenceStages) -> tuple[RankInstancesUseCase, str]:
    instance = stages.entries.retrieve_instance(
        stages.find_instance(PLAIN_MANIFEST.manifest_id)
    )
    use_case = RankInstancesUseCase(
        stages.index, stages.content, stages.entries
    )
    return use_case, instance.detection_rev


def test_given_release_when_ranked_then_proposed_with_its_steps(
    stages: EvidenceStages,
) -> None:
    use_case, revision = _detect(stages)

    overview = use_case.execute(revision, CONTENT_REV)

    (ranked,) = overview.instances
    assert overview.input_kind is InputKind.ONE_CASE
    assert overview.proposed == ranked.instance
    assert (ranked.rank, ranked.expected_steps) == (1, 5)
    assert ranked.partial_messages == 0


def test_given_partial_messages_when_ranked_then_counted(
    stages: EvidenceStages, tmp_path: Path
) -> None:
    _, revision = _detect(stages)
    index = FakeMessagesAdapter(FakeArtifactsAdapter(tmp_path / "partial"))
    index.store(
        PLAIN_MANIFEST,
        [
            record.model_copy(update={"decode_quality": DecodeQuality.PARTIAL})
            if record.frame < 3
            else record
            for record in build_release()
        ],
    )
    use_case = RankInstancesUseCase(index, stages.content, stages.entries)

    (ranked,) = use_case.execute(revision).instances

    assert ranked.partial_messages == 2
    # Without a build of the content, there is no estimate.
    assert ranked.expected_steps is None


def test_given_unknown_build_when_ranked_then_not_found(
    stages: EvidenceStages,
) -> None:
    use_case, revision = _detect(stages)

    with pytest.raises(NotFoundError):
        use_case.execute(revision, "c0ffee999999")
