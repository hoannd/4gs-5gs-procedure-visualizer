"""Change of `evidence/index.json` with each publication (SAD Z.2.4)."""

from collections.abc import Iterable
from typing import Final

from psim_core.model import EvidenceIndex, EvidencePack
from psim_core.model.evidence_pack import IndexedPack, VariantPacks

_EMPTY: Final = VariantPacks(default=None, packs=())
_SUCCESS: Final = "success::"


def add_pack(
    index: EvidenceIndex | None, pack: EvidencePack, variants: Iterable[str]
) -> EvidenceIndex:
    """Return the index with one more published pack.

    Args:
        index: The index now, or None before the first publication.
        pack: The pack. An index that has it stays as it is.
        variants: All variants of the content. One without a pack gets an
            empty list.
    """
    known = dict(index.variants) if index else {}
    result = {name: known.get(name, _EMPTY) for name in variants} | known
    old = result.get(pack.variant, _EMPTY)
    if all(item.pack_id != pack.pack_id for item in old.packs):
        entry = IndexedPack(
            pack_id=pack.pack_id,
            outcome=pack.outcome,
            privacy_profile=pack.privacy_profile,
            content_rev=pack.content_rev,
            status="published",
            counts=pack.counts.model_dump(),
        )
        packs = [
            item.model_copy(update={"status": "superseded"})
            if item.pack_id == pack.supersedes
            else item
            for item in old.packs
        ]
        result[pack.variant] = VariantPacks(
            default=_choose_default(old, pack), packs=(*packs, entry)
        )
    changed = dict(sorted(result.items()))
    if index is not None and changed == dict(index.variants):
        return index
    return EvidenceIndex(
        schema_version=1,
        version=index.version + 1 if index else 1,
        variants=changed,
    )


def _choose_default(old: VariantPacks, pack: EvidencePack) -> str:
    # A failure does not take the place of a normal run.
    if (
        old.default is not None
        and old.default != pack.supersedes
        and not pack.outcome.startswith(_SUCCESS)
    ):
        return old.default
    return pack.pack_id
