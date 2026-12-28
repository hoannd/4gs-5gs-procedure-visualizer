"""Ports and settings that the routes use."""

from dataclasses import dataclass
from typing import Annotated, cast

from fastapi import Depends, Request

from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)


@dataclass(frozen=True, kw_only=True)
class Services:
    """What `main.py` builds for a server, and a test builds with fakes."""

    uploads: ForStoringUploads
    jobs: ForQueueingJobs
    entries: ForStoringCatalogEntries
    upload_limit: int


def _get_services(request: Request) -> Services:
    return cast("Services", request.app.state.services)


ServicesParameter = Annotated[Services, Depends(_get_services)]
