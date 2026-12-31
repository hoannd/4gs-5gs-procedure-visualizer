"""Build the web application."""

from collections.abc import Callable
from contextlib import AbstractContextManager, asynccontextmanager
from typing import TYPE_CHECKING

from fastapi import FastAPI

from psim_api import (
    analysis_routes,
    evidence_routes,
    publication_routes,
    routes,
)
from psim_api.job_views import PREFIX
from psim_api.problems import install_handlers
from psim_api.services import Services

if TYPE_CHECKING:
    from collections.abc import AsyncIterator


def build_application(
    open_services: Callable[[], AbstractContextManager[Services]],
) -> FastAPI:
    """Return the application. It opens its services when a server starts."""

    @asynccontextmanager
    async def live(app: FastAPI) -> AsyncIterator[None]:
        with open_services() as services:
            app.state.services = services
            yield

    app = FastAPI(
        title="PSIM API",
        version="1",
        lifespan=live,
        openapi_url=f"{PREFIX}/openapi.json",
        # These pages load their code from the Internet.
        docs_url=None,
        redoc_url=None,
    )
    app.include_router(routes.router)
    app.include_router(analysis_routes.router)
    app.include_router(publication_routes.router)
    app.include_router(evidence_routes.router)
    install_handlers(app)
    return app
