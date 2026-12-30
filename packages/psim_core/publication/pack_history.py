"""Which pack replaced which one, and the status of their bindings."""

from collections.abc import Sequence

from psim_core.model.catalog import CatalogedPack, ProcedureInstance
from psim_core.model.vocabulary import PackStatus, ReviewStatus
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


def find_replaced_pack(
    entries: ForStoringCatalogEntries, pack: CatalogedPack
) -> CatalogedPack | None:
    """Return the newest older pack of the same run that is not withdrawn."""
    while pack.supersedes is not None:
        pack = entries.retrieve_pack(pack.supersedes)
        if pack.status is not PackStatus.WITHDRAWN:
            return pack
    return None


def find_published_pack(
    entries: ForStoringCatalogEntries,
    packs: Sequence[CatalogedPack],
    instance: ProcedureInstance,
) -> str | None:
    """Return the published pack of the same run, from the packs of a trace."""
    for pack in reversed(packs):
        if pack.status is not PackStatus.PUBLISHED:
            continue
        other = entries.retrieve_instance(pack.instance_id)
        # A trace can have two runs of one variant. Each has its pack.
        if (other.variant_key, other.t_start) == (
            instance.variant_key,
            instance.t_start,
        ):
            return pack.pack_id
    return None


def reopen_bindings(
    entries: ForStoringCatalogEntries, instance_id: str, content_rev: str
) -> None:
    """Make drafts of the bindings of a pack that nobody can see."""
    bindings = entries.retrieve_bindings(instance_id, content_rev)
    if all(item.review_status is ReviewStatus.DRAFT for item in bindings):
        return
    # The catalog lets the status of a closed binding change, and no more.
    drafts = [
        item.model_copy(update={"review_status": ReviewStatus.DRAFT})
        for item in bindings
    ]
    entries.store_bindings(drafts)
    entries.store_bindings(
        [item.model_copy(update={"reviewed_by": None}) for item in drafts]
    )


def store_binding_status(
    entries: ForStoringCatalogEntries, pack: CatalogedPack, status: ReviewStatus
) -> None:
    """Change the review status of all bindings of a pack."""
    entries.store_bindings(
        [
            binding.model_copy(update={"review_status": status})
            for binding in entries.retrieve_bindings(
                pack.instance_id, pack.content_rev
            )
        ]
    )
