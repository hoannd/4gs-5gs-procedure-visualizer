"""Ports and settings that the routes use."""

from dataclasses import dataclass
from typing import Annotated, Final, cast

from fastapi import Depends, Request
from fastapi.security import (
    APIKeyCookie,
    HTTPAuthorizationCredentials,
    HTTPBearer,
)

from psim_core.access.ports.for_validating_identities import (
    ForValidatingIdentities,
)
from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.model.audit import Caller
from psim_core.model.errors import IdentityError
from psim_core.model.vocabulary import ActorMethod
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.repeated_requests import RepeatedRequests
from psim_core.policy.request_rates import RequestRates
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_reading_time import ForReadingTime
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_audit_events import ForStoringAuditEvents
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_timelines import ForStoringTimelines


@dataclass(frozen=True, kw_only=True)
class Services:
    """What `main.py` builds for a server, and a test builds with fakes."""

    uploads: ForStoringUploads
    jobs: ForQueueingJobs
    entries: ForStoringCatalogEntries
    identities: ForValidatingIdentities
    events: ForStoringAuditEvents
    guard: AccessGuard
    time: ForReadingTime
    # Results of the stages. The API only reads them.
    artifacts: ForStoringArtifacts
    index: ForIndexingMessages
    timelines: ForStoringTimelines
    content: ForRetrievingContent
    upload_limit: int
    # Both count in the memory of this process, so there can be only one.
    rates: RequestRates
    repeats: RepeatedRequests


def _get_services(request: Request) -> Services:
    return cast("Services", request.app.state.services)


ServicesParameter = Annotated[Services, Depends(_get_services)]

# Without `auto_error`, a missing token gets the same form as other errors.
_BEARER: Final = HTTPBearer(
    auto_error=False, description="Access token of the OIDC server"
)
# The browser sends this cookie only with a request for a published file
# (ADR-PSIM-034). It never opens another endpoint, so a page of another site
# cannot use it to change something.
VIEWER_COOKIE: Final = "psim_viewer"
_VIEWER_COOKIE: Final = APIKeyCookie(
    name=VIEWER_COOKIE,
    auto_error=False,
    description="Access token of the OIDC server, only for the proxy",
)

BearerParameter = Annotated[
    HTTPAuthorizationCredentials | None, Depends(_BEARER)
]


def _identify(
    request: Request, services: Services, token: str | None
) -> Caller:
    if not token:
        raise IdentityError("send a token, log in first")
    return Caller(
        identity=services.identities.validate(token),
        method=ActorMethod.OIDC,
        # The proxy tells the address, see FORWARDED_ALLOW_IPS in Compose.
        origin_address=request.client.host if request.client else None,
    )


def _get_caller(
    request: Request,
    services: ServicesParameter,
    credentials: BearerParameter,
) -> Caller:
    token = credentials.credentials if credentials else None
    caller = _identify(request, services, token)
    services.rates.take(caller.identity.subject)
    return caller


# The proxy asks for each published file, so these requests have no limit.
def _get_viewer(
    request: Request,
    services: ServicesParameter,
    token: Annotated[str | None, Depends(_VIEWER_COOKIE)],
) -> Caller:
    return _identify(request, services, token)


# The use case decides what the caller may do. No endpoint does it.
CallerParameter = Annotated[Caller, Depends(_get_caller)]
ViewerParameter = Annotated[Caller, Depends(_get_viewer)]
