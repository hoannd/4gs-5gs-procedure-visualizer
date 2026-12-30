"""Pointer to what the static root shows now (SAD-PSIM-001, B.7.2)."""

from typing import Annotated, Final

from pydantic import Field

from psim_core.model.contract import Contract, FirstVersion
from psim_core.model.errors import InputDataError

# The first version of the web application that can read these files.
MIN_APP_VERSION: Final = "0.1.0"
# A build of files without a commit. Another build can replace it.
_UNCOMMITTED: Final = "-dirty"


def check_committed(content_rev: str) -> None:
    """Refuse a build of the content that can still change.

    Raises:
        InputDataError: The build is from files without a commit.
    """
    if content_rev.endswith(_UNCOMMITTED):
        raise InputDataError(
            f"{content_rev} is a build without a commit, so it can "
            "change; commit the content and build it again"
        )


class CurrentPublication(Contract):
    """The file `current.json`. It is the last file of each publication."""

    schema_version: FirstVersion
    content_rev: str
    # Copy of `version` in `evidence/index.json`.
    evidence_version: Annotated[int, Field(ge=1)]
    # An older application in an open browser asks for a reload.
    min_app_version: Annotated[str, Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")]
