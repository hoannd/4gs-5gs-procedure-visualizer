"""Permission for a result of the pipeline: that of its trace."""

from collections.abc import Callable
from typing import NamedTuple

from psim_core.model import DecodeManifest
from psim_core.model.access import Action
from psim_core.model.audit import AuditObject, Caller
from psim_core.model.errors import NotFoundError
from psim_core.model.jobs import Requester
from psim_core.model.vocabulary import AuditObjectKind
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.trace_access import read_trace_access
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


class ManifestAccess(NamedTuple):
    """A manifest that the caller may use, and the role that allows it."""

    manifest: DecodeManifest
    requester: Requester


def get_manifest_object(manifest_id: str) -> AuditObject:
    """Return a manifest as the audit log names it."""
    return AuditObject(kind=AuditObjectKind.MANIFEST, object_id=manifest_id)


def check_manifest(
    manifest_id: str,
    caller: Caller,
    action: Action,
    guard: AccessGuard,
    entries: ForStoringCatalogEntries,
) -> ManifestAccess:
    """Ask the policy for the action on the trace of a manifest.

    Raises:
        NotFoundError: The manifest does not exist, or the caller may not
            know that it exists.
        AccessDeniedError: No role of the caller allows the action.
    """
    return check_result(
        manifest_id,
        lambda: entries.retrieve_manifest(manifest_id),
        caller,
        action,
        guard,
        entries,
    )


def check_result(  # noqa: PLR0913, PLR0917 - the parts of one question
    identifier: str,
    find_manifest: Callable[[], DecodeManifest],
    caller: Caller,
    action: Action,
    guard: AccessGuard,
    entries: ForStoringCatalogEntries,
) -> ManifestAccess:
    """Ask the policy for something that belongs to a manifest.

    Args:
        identifier: What the caller asked for, such as an instance.
        find_manifest: Reads the manifest behind it from the catalog.
        caller: Who asks.
        action: What the caller wants to do.
        guard: The policy.
        entries: The catalog.

    Raises:
        NotFoundError: It does not exist, or the caller may not know that it
            exists. The words are the same, and do not tell the trace.
        AccessDeniedError: No role of the caller allows the action.
    """
    try:
        manifest = find_manifest()
        requester = guard.check(
            caller,
            action,
            get_manifest_object(manifest.manifest_id),
            read_trace_access(entries, manifest.inputs.trace_id),
        )
    except NotFoundError:
        raise NotFoundError(f"the catalog has no {identifier}") from None
    return ManifestAccess(manifest, requester)
