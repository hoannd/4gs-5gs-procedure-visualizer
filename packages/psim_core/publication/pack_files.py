"""Read and write the files of a pack."""

from collections.abc import Mapping
from pathlib import Path, PurePosixPath

from psim_core.model import EvidencePack
from psim_core.model.artifact_paths import PACK_FILE
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.publication.pack_builder import check_pack_files


def read_pack_files(
    artifacts: ForStoringArtifacts, directory: PurePosixPath
) -> tuple[EvidencePack, dict[PurePosixPath, bytes]]:
    """Return `pack.json` and all files, after a check of the hashes.

    Raises:
        NotFoundError: The store does not have the pack.
        ConflictError: A file is missing, is new or has other bytes.
    """
    place = artifacts.retrieve_directory(directory)
    files = {
        PurePosixPath(path.relative_to(place).as_posix()): path.read_bytes()
        for path in place.rglob("*")
        if path.is_file()
    }
    summary = EvidencePack.from_json(artifacts.retrieve(directory / PACK_FILE))
    others = dict(files)
    del others[PurePosixPath(PACK_FILE)]
    check_pack_files(summary, others)
    return summary, files


def write_pack_files(
    directory: Path, files: Mapping[PurePosixPath, bytes]
) -> None:
    """Write each file at its place in the pack."""
    for path, data in files.items():
        place = directory / path
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes(data)
