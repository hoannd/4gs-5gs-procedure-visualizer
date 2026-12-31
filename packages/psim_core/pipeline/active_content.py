"""The build of the content that a person means without its name."""

from psim_core.model.artifact_paths import CURRENT_FILE_PATH
from psim_core.model.errors import InputDataError
from psim_core.model.publication import CurrentPublication
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts


def read_active_content(artifacts: ForStoringArtifacts) -> str:
    """Return the build that the viewers see now.

    Raises:
        InputDataError: They see none yet, so the person must name one.
    """
    if not artifacts.exists(CURRENT_FILE_PATH):
        raise InputDataError(
            "no content is active yet, so name a build in `content_rev`"
        )
    return CurrentPublication.from_json(
        artifacts.retrieve(CURRENT_FILE_PATH)
    ).content_rev
