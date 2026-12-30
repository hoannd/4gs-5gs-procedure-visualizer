"""Rules of the use cases that change what the viewers see."""

from pathlib import Path

import pytest

from psim_core.model import EvidenceIndex
from psim_core.model.artifact_paths import (
    CURRENT_FILE_PATH,
    EVIDENCE_INDEX_PATH,
    get_pack_directory,
    get_published_pack_directory,
    get_scenario_directory,
)
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.publication import CurrentPublication
from psim_core.model.vocabulary import PackStatus, ReviewStatus
from psim_core.test.evidence_stages import (
    ADMIN,
    CONTENT_REV,
    REVIEWER,
    EvidenceStages,
    build_fake_stages,
    store_content,
)
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST

MANIFEST_ID = PLAIN_MANIFEST.manifest_id
VARIANT = "4g/3a"
OTHER_REV = "c0ffee222222"


@pytest.fixture
def stages(tmp_path: Path) -> EvidenceStages:
    return build_fake_stages(tmp_path)


def _publish(
    stages: EvidenceStages, content_rev: str = CONTENT_REV, **changes: object
) -> str:
    store_content(stages.artifacts, content_rev)
    instance_id = stages.prepare_pack(MANIFEST_ID, content_rev)
    pack_id = stages.approve_pack(instance_id, content_rev=content_rev)
    return stages.publish_pack(pack_id, **changes).identifier


def _read_index(stages: EvidenceStages) -> EvidenceIndex:
    return EvidenceIndex.from_json(
        stages.artifacts.retrieve(EVIDENCE_INDEX_PATH)
    )


def _read_current(stages: EvidenceStages) -> CurrentPublication:
    return CurrentPublication.from_json(
        stages.artifacts.retrieve(CURRENT_FILE_PATH)
    )


def _read_statuses(stages: EvidenceStages) -> list[PackStatus]:
    return [p.status for p in stages.entries.retrieve_packs(INPUTS.trace_id)]


def _read_review(stages: EvidenceStages, content_rev: str) -> set[ReviewStatus]:
    (instance_id,) = {
        pack.instance_id
        for pack in stages.entries.retrieve_packs(INPUTS.trace_id)
    }
    return {
        item.review_status
        for item in stages.entries.retrieve_bindings(instance_id, content_rev)
    }


def test_given_only_pack_when_withdrawn_then_viewers_do_not_see_it(
    stages: EvidenceStages,
) -> None:
    pack_id = _publish(stages)

    result = stages.withdraw_pack(pack_id)

    assert (result.variant, result.default) == (VARIANT, None)
    index = _read_index(stages)
    assert index.variants[VARIANT].packs == ()
    assert _read_current(stages).evidence_version == index.version
    published = get_published_pack_directory(pack_id)
    assert not stages.artifacts.exists(published)
    assert stages.artifacts.exists(get_pack_directory(pack_id))
    assert _read_statuses(stages) == [PackStatus.WITHDRAWN]
    assert _read_review(stages, CONTENT_REV) == {ReviewStatus.SUPERSEDED}
    assert stages.withdraw_pack(pack_id).was_cached
    assert _read_index(stages) == index
    with pytest.raises(InputDataError, match="withdrawn"):
        stages.publish_pack(pack_id)
    # The same bindings need a new review, which gives a new pack.
    assert _publish(stages) != pack_id
    assert _read_statuses(stages) == [
        PackStatus.WITHDRAWN,
        PackStatus.PUBLISHED,
    ]


def test_given_newer_pack_when_withdrawn_then_older_one_returns(
    stages: EvidenceStages,
) -> None:
    first = _publish(stages)
    second = _publish(stages, OTHER_REV)

    result = stages.withdraw_pack(second)

    assert result.default == first
    (item,) = _read_index(stages).variants[VARIANT].packs
    assert (item.pack_id, item.status) == (first, "published")
    assert _read_statuses(stages) == [
        PackStatus.PUBLISHED,
        PackStatus.WITHDRAWN,
    ]
    assert _read_review(stages, CONTENT_REV) == {ReviewStatus.PUBLISHED}


def test_given_middle_pack_gone_when_newest_withdrawn_then_first_returns(
    stages: EvidenceStages,
) -> None:
    first = _publish(stages)
    second = _publish(stages, OTHER_REV)
    third = _publish(stages, "c0ffee333333")

    assert stages.withdraw_pack(second).default == third
    assert _read_statuses(stages)[0] is PackStatus.SUPERSEDED
    assert stages.withdraw_pack(third).default == first


def test_given_pack_that_is_not_published_when_withdrawn_then_refused(
    stages: EvidenceStages,
) -> None:
    with pytest.raises(NotFoundError):
        stages.withdraw_pack("ep-000000000000-1")
    pack_id = _publish(stages)
    stages.entries.store_pack_status(pack_id, PackStatus.APPROVED)
    stages.artifacts.remove(EVIDENCE_INDEX_PATH)
    stages.artifacts.remove(get_published_pack_directory(pack_id))

    with pytest.raises(InputDataError, match="not published"):
        stages.withdraw_pack(pack_id)


def test_given_replaced_pack_gone_when_publication_goes_on_then_it_stays_gone(
    stages: EvidenceStages,
) -> None:
    first = _publish(stages)
    second = _publish(stages, OTHER_REV)
    # The second publication stopped before its first pointer.
    stages.withdraw_pack(second)
    stages.entries.store_pack_status(second, PackStatus.APPROVED)
    stages.withdraw_pack(first)

    assert stages.publish_pack(second).identifier == second

    assert _read_statuses(stages) == [
        PackStatus.WITHDRAWN,
        PackStatus.PUBLISHED,
    ]
    assert _read_index(stages).variants[VARIANT].default == second


def test_given_older_pack_when_chosen_then_refused(
    stages: EvidenceStages,
) -> None:
    with pytest.raises(NotFoundError):
        stages.set_default.execute("ep-000000000000-1", REVIEWER)
    first = _publish(stages)
    second = _publish(stages, OTHER_REV)

    with pytest.raises(InputDataError):
        stages.set_default.execute(first, REVIEWER)
    assert stages.set_default.execute(second, REVIEWER).was_cached


def test_given_newer_content_when_published_then_active_content_stays(
    stages: EvidenceStages,
) -> None:
    _publish(stages)
    _publish(stages, OTHER_REV)
    assert _read_current(stages).content_rev == CONTENT_REV
    index = _read_index(stages)

    assert not stages.activate.execute(OTHER_REV, ADMIN).was_cached

    current = _read_current(stages)
    assert (current.content_rev, current.evidence_version) == (
        OTHER_REV,
        index.version,
    )
    assert _read_index(stages) == index
    assert stages.activate.execute(OTHER_REV, ADMIN).was_cached
    assert not stages.activate.execute(CONTENT_REV, ADMIN).was_cached


def test_given_no_pack_when_content_activated_then_empty_index(
    stages: EvidenceStages,
) -> None:
    stages.activate.execute(CONTENT_REV, ADMIN)

    index = _read_index(stages)
    assert index.variants[VARIANT].packs == ()
    assert _read_current(stages).evidence_version == index.version == 1


def test_given_wrong_build_when_activated_then_pointer_stays(
    stages: EvidenceStages,
) -> None:
    stages.activate.execute(CONTENT_REV, ADMIN)
    before = _read_current(stages)
    with pytest.raises(NotFoundError):
        stages.activate.execute(OTHER_REV, ADMIN)
    with pytest.raises(InputDataError, match="without a commit"):
        stages.activate.execute(f"{CONTENT_REV}-dirty", ADMIN)
    store_content(stages.artifacts, OTHER_REV)
    variant = get_scenario_directory(OTHER_REV) / f"{VARIANT}.json"
    saved = stages.artifacts.retrieve(variant)
    stages.artifacts.remove(variant)
    with pytest.raises(NotFoundError):
        stages.activate.execute(OTHER_REV, ADMIN)
    stages.artifacts.store(
        variant, saved.replace(OTHER_REV.encode(), CONTENT_REV.encode())
    )
    with pytest.raises(InputDataError, match="has files of"):
        stages.activate.execute(OTHER_REV, ADMIN)

    assert _read_current(stages) == before


@pytest.mark.parametrize("label", ["", "  ", "x" * 81])
def test_given_wrong_label_when_published_then_refused(
    stages: EvidenceStages, label: str
) -> None:
    with pytest.raises(InputDataError, match="label"):
        _publish(stages, label=label)
