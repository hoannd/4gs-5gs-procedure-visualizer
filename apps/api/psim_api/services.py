"""Ports and settings that the routes use."""

from dataclasses import dataclass
from typing import Annotated, Final, cast

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from psim_core.access.ports.for_validating_identities import (
    ForValidatingIdentities,
)
from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.model.audit import Caller
from psim_core.model.errors import IdentityError
from psim_core.model.vocabulary import ActorMethod
from psim_core.policy.access_guard import AccessGuard
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


@dataclass(frozen=True, kw_only=True)
class Services:
    """What `main.py` builds for a server, and a test builds with fakes."""

    uploads: ForStoringUploads
    jobs: ForQueueingJobs
    entries: ForStoringCatalogEntries
    identities: ForValidatingIdentities
    events: ForStoringAuditEvents
    guard: AccessGuard
    upload_limit: int


def _get_services(request: Request) -> Services:
    return cast("Services", request.app.state.services)


ServicesParameter = Annotated[Services, Depends(_get_services)]

# Without `auto_error`, a missing token gets the same form as other errors.
_BEARER: Final = HTTPBearer(
    auto_error=False, description="Access token of the OIDC server"
)


def _get_caller(
    request: Request,
    services: ServicesParameter,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_BEARER)
    ],
) -> Caller:
    if credentials is None:
        raise IdentityError("send a token, log in first")
    return Caller(
        identity=services.identities.validate(credentials.credentials),
        method=ActorMethod.OIDC,
        # The proxy tells the address, see FORWARDED_ALLOW_IPS in Compose.
        origin_address=request.client.host if request.client else None,
    )


# The use case decides what the caller may do. No endpoint does it.
CallerParameter = Annotated[Caller, Depends(_get_caller)]
