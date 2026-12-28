"""Pointer to what the static root shows now (SAD-PSIM-001, B.7.2)."""

from typing import Annotated, Final

from pydantic import Field

from psim_core.model.contract import Contract, FirstVersion

# The first version of the web application that can read these files.
MIN_APP_VERSION: Final = "0.1.0"


class CurrentPublication(Contract):
    """The file `current.json`. It is the last file of each publication."""

    schema_version: FirstVersion
    content_rev: str
    # Copy of `version` in `evidence/index.json`.
    evidence_version: Annotated[int, Field(ge=1)]
    # An older application in an open browser asks for a reload.
    min_app_version: Annotated[str, Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")]
