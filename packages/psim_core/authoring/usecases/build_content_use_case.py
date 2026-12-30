"""Write one part of the content into the publish root."""

import re
from collections.abc import Callable, Mapping
from pathlib import PurePosixPath
from typing import Final

from psim_core.authoring.content_build import (
    build_scenario_files,
    build_spec_files,
)
from psim_core.authoring.content_set import ContentSet
from psim_core.authoring.usecases.validate_content_use_case import (
    ContentReport,
    ValidateContentUseCase,
)
from psim_core.model.artifact_paths import (
    get_scenario_directory,
    get_spec_directory,
)
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts

type _Build = Callable[[ContentSet, str], Mapping[PurePosixPath, bytes]]

# A commit of Git. The suffix marks a build from files without a commit.
_CONTENT_REV: Final = re.compile(r"[0-9a-f]{7,40}(-dirty)?")


class _BuildContentUseCase:
    def __init__(
        self, validate: ValidateContentUseCase, artifacts: ForStoringArtifacts
    ) -> None:
        """Take the check, which always runs first, and the store."""
        self._validate = validate
        self._artifacts = artifacts

    def _run(
        self,
        content_rev: str,
        previous_rev: str | None,
        directory: PurePosixPath,
        build: _Build,
    ) -> ContentReport:
        if not _CONTENT_REV.fullmatch(content_rev):
            raise InputDataError(f"{content_rev!r} is not a commit of Git")
        report = self._validate.execute(previous_rev)
        if not report.has_errors:
            self._store(directory, build(report.content, content_rev))
        return report

    def _store(
        self, directory: PurePosixPath, files: Mapping[PurePosixPath, bytes]
    ) -> None:
        if self._artifacts.exists(directory):
            # Browsers keep these files for a long time (table B7-4).
            old = self._artifacts.retrieve_directory(directory)
            names = {
                PurePosixPath(path.relative_to(old).as_posix())
                for path in old.rglob("*")
                if path.is_file()
            }
            if names != files.keys() or any(
                (old / name).read_bytes() != data
                for name, data in files.items()
            ):
                raise ConflictError(
                    f"{directory} exists with other content, "
                    "commit the change to get a new content_rev"
                )
            return
        with self._artifacts.store_directory(directory) as staging:
            for name, data in files.items():
                path = staging / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)


class BuildScenariosUseCase(_BuildContentUseCase):
    """Write `scenario/<content_rev>/`: the variants and the index."""

    def execute(
        self, content_rev: str, previous_rev: str | None = None
    ) -> ContentReport:
        """Check the content, and build it if it has no error.

        Raises:
            InputDataError: `content_rev` is not a commit.
            ConflictError: This build exists with other content.
            NotFoundError: The previous build does not exist.
        """
        directory = get_scenario_directory(content_rev)
        return self._run(
            content_rev, previous_rev, directory, build_scenario_files
        )


class BuildSpecsUseCase(_BuildContentUseCase):
    """Write `spec/<content_rev>/`: the Spec Entries and the index.

    These are steps 4, 5 and 7 of table D5-5. `make spec-generate` does the
    steps before them, and `psim spec changes` does step 6.
    """

    def execute(
        self, content_rev: str, previous_rev: str | None = None
    ) -> ContentReport:
        """Check the content, and build it if it has no error.

        Raises:
            InputDataError: `content_rev` is not a commit.
            ConflictError: This build exists with other content.
            NotFoundError: The previous build does not exist.
        """
        directory = get_spec_directory(content_rev)
        return self._run(content_rev, previous_rev, directory, build_spec_files)
