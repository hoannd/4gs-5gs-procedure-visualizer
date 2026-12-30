"""Get the secret of a trace, and never change it in silence."""

from collections.abc import Iterable

from psim_core.model.catalog import CatalogedPack
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.vocabulary import PrivacyProfile
from psim_core.publication.ports.for_storing_pseudonym_secrets import (
    ForStoringPseudonymSecrets,
)


def open_secret(
    secrets: ForStoringPseudonymSecrets,
    trace_id: str,
    packs: Iterable[CatalogedPack],
) -> bytes:
    """Return the secret of a trace. The first use makes it.

    Args:
        secrets: The store of the secrets.
        trace_id: The trace.
        packs: All packs of the trace, with each status.

    Raises:
        InputDataError: The secret is lost, and a pack already has false
            values. With a new secret, one subscriber would have two false
            values, so a person must ask for it.
    """
    try:
        return secrets.retrieve(trace_id)
    except NotFoundError:
        if has_pseudonyms(packs):
            raise InputDataError(
                f"the secret for the pseudonyms of {trace_id} is lost, and "
                "its older packs have false values; ask for a new secret, "
                "and the new packs will have other false values"
            ) from None
    return secrets.create(trace_id)


def has_pseudonyms(packs: Iterable[CatalogedPack]) -> bool:
    """Tell whether a pack of the trace already has false values."""
    return any(
        pack.privacy_profile is PrivacyProfile.PSEUDONYMIZED for pack in packs
    )
