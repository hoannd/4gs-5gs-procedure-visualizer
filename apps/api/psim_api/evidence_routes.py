"""Endpoint for the packs with real values (SAD C.9.3, ADR-PSIM-065).

The proxy serves the published packs, which have false values. A raw pack
never leaves the Evidence Store, so it comes from here, after a check.
"""

from typing import Annotated

from fastapi import APIRouter, Path, Response

from psim_api.job_views import PREFIX
from psim_api.problems import Problem
from psim_api.services import CallerParameter, ServicesParameter
from psim_core.publication.usecases.read_raw_pack_use_case import (
    ReadRawPackUseCase,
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
def get_raw_pack_file(
    pack_id: str,
    path: Annotated[
        str, Path(description="`pack.json`, or a file that it names")
    ],
    services: ServicesParameter,
    caller: CallerParameter,
) -> Response:
    """Return one file of a raw pack. It needs the permission `raw`."""
    data = ReadRawPackUseCase(
        services.entries, services.artifacts, services.guard
    ).execute(pack_id, path, caller)
    # No cache may keep the real values.
    return Response(
        data,
        media_type="application/json",
        headers={"Cache-Control": "no-store"},
    )
