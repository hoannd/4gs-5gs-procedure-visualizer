"""Endpoint for the packs in the Evidence Store (ADR-PSIM-065 and 067).

The proxy serves the published packs to the viewers. The people of the Studio
read a pack here before that, or a raw pack, which nobody can publish.
"""

from typing import Annotated

from fastapi import APIRouter, Path, Response

from psim_api.job_views import PREFIX
from psim_api.problems import Problem
from psim_api.services import CallerParameter, ServicesParameter
from psim_core.publication.usecases.read_pack_file_use_case import (
    ReadPackFileUseCase,
)

router = APIRouter(
    prefix=PREFIX,
    responses={"default": {"model": Problem, "description": "Problem"}},
)


@router.get(
    "/evidence/{pack_id}/{path:path}",
    response_class=Response,
    responses={200: {"content": {"application/json": {}}}},
)
def get_pack_file(
    pack_id: str,
    path: Annotated[
        str, Path(description="`pack.json`, or a file that it names")
    ],
    services: ServicesParameter,
    caller: CallerParameter,
) -> Response:
    """Return one file of a pack. A raw pack needs the permission `raw`."""
    data = ReadPackFileUseCase(
        services.entries, services.artifacts, services.guard
    ).execute(pack_id, path, caller)
    # No cache may keep the real values of a raw pack.
    return Response(
        data,
        media_type="application/json",
        headers={"Cache-Control": "no-store"},
    )
