"""Compare two data directories byte by byte (table G3-2, first row).

Each work package that finishes a stage adds the stage to a test that uses
this module.
"""

from pathlib import Path

from psim_core.model.artifact_paths import RUN_FILE


def list_files(data_dir: Path) -> dict[str, bytes]:
    """Return each file of a run, but not the notes in `run.json`."""
    return {
        path.relative_to(data_dir).as_posix(): path.read_bytes()
        for path in data_dir.rglob("*")
        if path.is_file() and path.name != RUN_FILE
    }


def list_differences(first: Path, second: Path) -> list[str]:
    """Return the files that only one run has or that are not equal."""
    left, right = list_files(first), list_files(second)
    return sorted(
        name
        for name in left.keys() | right.keys()
        if left.get(name) != right.get(name)
    )
