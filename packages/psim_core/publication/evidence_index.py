"""Changes of `evidence/index.json` (SAD Z.2.4).

Each function returns the same index when there is nothing to change, so the
caller sees whether the readers need a new version.
"""

from collections.abc import Iterable, Mapping, Set
from typing import Final

from psim_core.model import EvidenceIndex, EvidencePack
from psim_core.model.errors import (
    InputDataError,
    NotFoundError,
    StateError,
)
from psim_core.model.evidence_pack import IndexedPack, VariantPacks

_EMPTY: Final = VariantPacks(default=None, packs=())
_SUCCESS: Final = "success::"


def add_variants(
    index: EvidenceIndex | None, variants: Iterable[str]
) -> EvidenceIndex:
    """Return the index with an empty list for each new variant."""
    known = dict(index.variants) if index else {}
    return _build_next(index, dict.fromkeys(variants, _EMPTY) | known)


def add_pack(
    index: EvidenceIndex,
    pack: EvidencePack,
    replaced: str | None,
    *,
    label: str | None = None,
    make_default: bool = False,
) -> EvidenceIndex:
    """Return the index with one more published pack.

    A pack that is there already only gets the new label or becomes the
    default, when the caller asks for that.

    Args:
        index: The index now.
        pack: The pack.
        replaced: The older pack of the same run of the procedure.
        label: Text for the list of the packs. None keeps the old one.
        make_default: Show this pack first, also when another pack is good.
    """
    old = index.variants.get(pack.variant, _EMPTY)
    is_new = all(item.pack_id != pack.pack_id for item in old.packs)
    packs = list(old.packs)
    default = old.default
    if is_new:
        packs = [
            item.model_copy(update={"status": "superseded"})
            if item.pack_id == replaced
            else item
            for item in packs
        ]
        packs.append(
            IndexedPack(
                pack_id=pack.pack_id,
                outcome=pack.outcome,
                privacy_profile=pack.privacy_profile,
                content_rev=pack.content_rev,
                status="published",
                counts=pack.counts.model_dump(),
            )
        )
        if _is_better(old, pack, replaced):
            default = pack.pack_id
    if label is not None:
        packs = [
            item.model_copy(update={"label": label})
            if item.pack_id == pack.pack_id
            else item
            for item in packs
        ]
    if make_default:
        default = pack.pack_id
    return _replace_variant(
        index, pack.variant, VariantPacks(default=default, packs=tuple(packs))
    )


def remove_pack(
    index: EvidenceIndex, pack_id: str, returning: str | None
) -> EvidenceIndex:
    """Return the index without a pack.

    Args:
        index: The index now.
        pack_id: The pack that goes. An index without it stays as it is.
        returning: The older pack that this one had replaced. It is the
            newest one of its run again.
    """
    variant = find_variant(index, pack_id)
    if variant is None:
        return index
    old = index.variants[variant]
    packs = tuple(
        item.model_copy(update={"status": "published"})
        if item.pack_id == returning
        else item
        for item in old.packs
        if item.pack_id != pack_id
    )
    default = old.default
    if default == pack_id:
        default = _find_next_default(packs, returning)
    return _replace_variant(
        index, variant, VariantPacks(default=default, packs=packs)
    )


def set_default(index: EvidenceIndex, pack_id: str) -> EvidenceIndex:
    """Return the index with this pack as the default of its variant.

    Raises:
        NotFoundError: The pack is not published.
        StateError: A newer pack has replaced this one.
    """
    variant = find_variant(index, pack_id)
    if variant is None:
        raise NotFoundError(f"{pack_id} is not published")
    old = index.variants[variant]
    if any(
        item.pack_id == pack_id and item.status == "superseded"
        for item in old.packs
    ):
        raise StateError(
            f"a newer pack replaced {pack_id}; withdraw the newer one first"
        )
    return _replace_variant(
        index, variant, VariantPacks(default=pack_id, packs=old.packs)
    )


def choose_packs(index: EvidenceIndex, pack_ids: Set[str]) -> EvidenceIndex:
    """Return the index with only these packs, for a copy of the files.

    Args:
        index: The index now.
        pack_ids: The packs of the copy. An empty set means all packs that no
            newer one has replaced.

    Raises:
        NotFoundError: A pack is not published.
        InputDataError: A newer pack has replaced one of them.
    """
    packs = {
        item.pack_id: item
        for content in index.variants.values()
        for item in content.packs
    }
    if unknown := pack_ids - packs.keys():
        raise NotFoundError(f"{', '.join(sorted(unknown))} is not published")
    if old := {
        pack_id for pack_id in pack_ids if packs[pack_id].status == "superseded"
    }:
        raise InputDataError(
            f"a newer pack replaced {', '.join(sorted(old))}; take that one"
        )
    return index.model_copy(
        update={
            "variants": {
                variant: _choose_from_variant(content, pack_ids)
                for variant, content in index.variants.items()
            }
        }
    )


def _choose_from_variant(old: VariantPacks, pack_ids: Set[str]) -> VariantPacks:
    packs = tuple(
        item
        for item in old.packs
        if item.status != "superseded"
        and (not pack_ids or item.pack_id in pack_ids)
    )
    has_default = any(item.pack_id == old.default for item in packs)
    return VariantPacks(
        default=old.default if has_default else _find_next_default(packs, None),
        packs=packs,
    )


def find_variant(index: EvidenceIndex, pack_id: str) -> str | None:
    """Return the variant that has the pack."""
    for variant, content in index.variants.items():
        if any(item.pack_id == pack_id for item in content.packs):
            return variant
    return None


def _is_better(
    old: VariantPacks, pack: EvidencePack, replaced: str | None
) -> bool:
    """Tell whether a new pack becomes the default without a request.

    A normal run takes the place of a failure. Between two normal runs, the
    choice of the person stays.
    """
    if old.default is None or old.default == replaced:
        return True
    return pack.outcome.startswith(_SUCCESS) and not any(
        item.pack_id == old.default and item.outcome.startswith(_SUCCESS)
        for item in old.packs
    )


def _find_next_default(
    packs: Iterable[IndexedPack], returning: str | None
) -> str | None:
    # The best one is the last: a normal run first, then the newest.
    published = [item for item in packs if item.status != "superseded"]
    if any(item.pack_id == returning for item in published):
        return returning
    published.sort(key=lambda item: item.outcome.startswith(_SUCCESS))
    return published[-1].pack_id if published else None


def _replace_variant(
    index: EvidenceIndex, variant: str, packs: VariantPacks
) -> EvidenceIndex:
    return _build_next(index, {**index.variants, variant: packs})


def _build_next(
    index: EvidenceIndex | None, variants: Mapping[str, VariantPacks]
) -> EvidenceIndex:
    changed = dict(sorted(variants.items()))
    if index is not None and changed == dict(index.variants):
        return index
    return EvidenceIndex(
        schema_version=1,
        version=index.version + 1 if index else 1,
        variants=changed,
    )
