import pytest

from psim_core.model import EvidenceIndex, EvidencePack
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.publication.evidence_index import (
    add_pack,
    add_variants,
    remove_pack,
    set_default,
)

VARIANT = "4g/3a"
FIRST, SECOND, THIRD = (f"ep-{digit * 12}-1" for digit in "123")


def _build_pack(pack_id: str, outcome: str = "success::normal") -> EvidencePack:
    return EvidencePack.from_document(
        {
            "schema_version": 1,
            "pack_id": pack_id,
            "variant": VARIANT,
            "instance_id": "pi-0123456789ab-1",
            "outcome": outcome,
            "content_rev": "c0ffee1",
            "manifest_id": "mf-0123456789ab",
            "trace_id12": pack_id.split("-")[1],
            "privacy_profile": "raw",
            "status": "approved",
            "prepared_by": "custodian01",
            "approved_by": "reviewer02",
            "approved_at": "2026-12-01T08:00:00Z",
            "counts": {
                "BOUND": 1,
                "BOUND_MULTI": 0,
                "CIPHERED": 0,
                "NO_PACKET": 0,
            },
            "files": [],
        }
    )


def _build_index(*packs: EvidencePack) -> EvidenceIndex:
    index = add_variants(None, [VARIANT, "4g/3b"])
    for pack in packs:
        index = add_pack(index, pack, None)
    return index


def _read_default(index: EvidenceIndex) -> str | None:
    return index.variants[VARIANT].default


def _read_statuses(index: EvidenceIndex) -> dict[str, str | None]:
    return {item.pack_id: item.status for item in index.variants[VARIANT].packs}


def test_given_new_variants_when_added_then_packs_stay() -> None:
    index = _build_index(_build_pack(FIRST))

    changed = add_variants(index, ["4g/1a", VARIANT])

    assert list(changed.variants) == ["4g/1a", VARIANT, "4g/3b"]
    assert changed.version == index.version + 1
    assert changed.variants[VARIANT] == index.variants[VARIANT]
    assert add_variants(changed, ["4g/1a"]) is changed


def test_given_packs_of_two_traces_when_added_then_first_stays_default() -> (
    None
):
    index = _build_index(_build_pack(FIRST), _build_pack(SECOND))

    assert _read_default(index) == FIRST
    assert _read_statuses(index) == {FIRST: "published", SECOND: "published"}


@pytest.mark.parametrize(
    ("old", "new", "default"),
    [
        ("failure::cause-15", "success::normal", SECOND),
        ("success::normal", "failure::cause-15", FIRST),
        ("failure::cause-15", "timeout::x", FIRST),
    ],
)
def test_given_two_outcomes_when_added_then_normal_run_is_default(
    old: str, new: str, default: str
) -> None:
    index = _build_index(_build_pack(FIRST, old), _build_pack(SECOND, new))

    assert _read_default(index) == default


def test_given_request_when_added_then_default_and_label() -> None:
    index = add_pack(
        _build_index(_build_pack(FIRST)),
        _build_pack(SECOND),
        None,
        label="lab, second run",
        make_default=True,
    )

    assert _read_default(index) == SECOND
    assert index.variants[VARIANT].packs[1].label == "lab, second run"
    again = add_pack(index, _build_pack(SECOND), None)
    assert again is index
    renamed = add_pack(index, _build_pack(SECOND), None, label="other")
    assert renamed.version == index.version + 1
    assert [item.label for item in renamed.variants[VARIANT].packs] == [
        None,
        "other",
    ]


def test_given_replaced_default_when_added_then_new_pack_is_default() -> None:
    index = add_pack(
        _build_index(_build_pack(FIRST), _build_pack(SECOND)),
        _build_pack(THIRD),
        FIRST,
    )

    assert _read_default(index) == THIRD
    assert _read_statuses(index) == {
        FIRST: "superseded",
        SECOND: "published",
        THIRD: "published",
    }


def test_given_default_when_removed_then_newest_normal_run_follows() -> None:
    index = _build_index(
        _build_pack(FIRST),
        _build_pack(SECOND),
        _build_pack(THIRD, "failure::cause-15"),
    )

    second = remove_pack(index, FIRST, None)
    third = remove_pack(second, SECOND, None)
    empty = remove_pack(third, THIRD, None)

    assert _read_default(second) == SECOND
    assert _read_default(third) == THIRD
    assert _read_default(empty) is None
    assert empty.variants[VARIANT].packs == ()
    assert remove_pack(empty, THIRD, None) is empty


def test_given_other_default_when_removed_then_default_stays() -> None:
    index = _build_index(_build_pack(FIRST), _build_pack(SECOND))

    assert _read_default(remove_pack(index, SECOND, None)) == FIRST


def test_given_newer_pack_when_removed_then_older_one_returns() -> None:
    index = add_pack(
        _build_index(_build_pack(FIRST), _build_pack(SECOND)),
        _build_pack(THIRD),
        FIRST,
    )

    changed = remove_pack(index, THIRD, FIRST)

    assert _read_default(changed) == FIRST
    assert _read_statuses(changed) == {FIRST: "published", SECOND: "published"}


def test_given_pack_when_chosen_then_default_or_refused() -> None:
    index = add_pack(
        _build_index(_build_pack(FIRST), _build_pack(SECOND)),
        _build_pack(THIRD),
        FIRST,
    )

    assert _read_default(set_default(index, SECOND)) == SECOND
    assert set_default(index, THIRD) is index
    with pytest.raises(InputDataError, match="newer pack"):
        set_default(index, FIRST)
    with pytest.raises(NotFoundError):
        set_default(index, "ep-999999999999-1")
