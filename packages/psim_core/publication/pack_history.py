"""Which pack replaced which one, and the status of their bindings."""

from psim_core.model.catalog import CatalogedPack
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
