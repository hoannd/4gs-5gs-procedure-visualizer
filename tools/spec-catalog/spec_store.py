"""The 3GPP files on this machine, as sources.yaml describes them."""

from pathlib import Path

from check_spec_files import list_spec_errors
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.spec_entry import SpecGeneration
from psim_core.model.spec_sources import SpecFile, SpecSources


class SpecStore:
    """Give the path of a file only if it is the one of the list."""

    def __init__(self, sources: SpecSources, directory: Path) -> None:
        """Take the list and the directory, such as `~/psim-specs`."""
        self._files = {source.file: source for source in sources.sources}
        self._sources = sources
        self._directory = directory

    @property
    def release(self) -> str:
        """Return the release of the catalog, such as `Rel-19`."""
        return f"Rel-{self._sources.baseline_release}"

    def get_source(self, name: str) -> SpecFile:
        """Return the line of a file in the list.

        Raises:
            NotFoundError: The list does not have the file.
        """
        try:
            return self._files[name]
        except KeyError:
            raise NotFoundError(f"sources.yaml has no {name}") from None

    def get_path(self, name: str) -> Path:
        """Return the path of a file, after a check of its SHA-256.

        Raises:
            NotFoundError: The list does not have the file.
            InputDataError: The file is absent or different.
        """
        source = self.get_source(name)
        only = self._sources.model_copy(update={"sources": (source,)})
        errors = list_spec_errors(only, self._directory)
        if errors:
            raise InputDataError(errors[0])
        return self._directory / name

    def describe_generation(self, name: str, tool_rev: str) -> SpecGeneration:
        """Return the field `generated` of an entry from this file.

        The time is the day of the download, not the time of the run. So two
        runs give the same bytes.
        """
        day = self.get_source(name).fetched_on
        return SpecGeneration.from_document(
            {"tool_rev": tool_rev, "at": f"{day}T00:00:00Z", "reviewed": False}
        )
