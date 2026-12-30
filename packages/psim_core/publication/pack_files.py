"""Write the files of a pack into a directory."""

from collections.abc import Mapping
from pathlib import Path, PurePosixPath


def write_pack_files(
    directory: Path, files: Mapping[PurePosixPath, bytes]
) -> None:
    """Write each file at its place in the pack."""
    for path, data in files.items():
        place = directory / path
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes(data)
