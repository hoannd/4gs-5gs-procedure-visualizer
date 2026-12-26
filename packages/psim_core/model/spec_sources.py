"""List of the spec files that the content is based on (IMP section 4.5).

The files themselves stay outside the repository.
"""

from pathlib import PurePosixPath
from typing import Annotated, Self

from pydantic import AfterValidator, Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.content_files import CalendarDate
from psim_core.model.content_values import SpecDocument
from psim_core.model.contract import (
    REFUSE_BOOL,
    Contract,
    FirstVersion,
    NonEmptyTuple,
)
from psim_core.model.identifiers import SHA256Hex


def _check_file(value: str) -> str:
    parts = PurePosixPath(value).parts
    if not parts or parts[0] == "/" or ".." in parts:
        raise PydanticCustomError(
            "spec_file", "the path must stay in the directory of the specs"
        )
    return value


class SpecFile(Contract):
    """One file of one exact version of a document."""

    doc: SpecDocument
    version: Annotated[str, Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")]
    file: Annotated[str, AfterValidator(_check_file)]
    sha256: SHA256Hex
    fetched_on: CalendarDate


class SpecSources(Contract):
    """The file `content/spec-catalog/sources.yaml`."""

    schema_version: FirstVersion
    baseline_release: Annotated[int, Field(ge=1), REFUSE_BOOL]
    sources: NonEmptyTuple[SpecFile]

    @model_validator(mode="after")
    def _check_sources(self) -> Self:
        files = [source.file for source in self.sources]
        if len(set(files)) != len(files):
            raise PydanticCustomError("spec_file", "a file occurs twice")
        # A document can have several files, all of the same version.
        if len({(s.doc, s.version) for s in self.sources}) != len(
            {s.doc for s in self.sources}
        ):
            raise PydanticCustomError(
                "spec_version", "a document has two versions"
            )
        return self

    def get_versions(self) -> dict[str, str]:
        """Return the version of each document."""
        return {source.doc: source.version for source in self.sources}
