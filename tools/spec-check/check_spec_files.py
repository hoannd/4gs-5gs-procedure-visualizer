#!/usr/bin/env python3
"""Compare the 3GPP files on this machine with sources.yaml.

The files stay outside the repository, for reasons of copyright. The list has
the exact version and the SHA-256 of each file (IMP-PSIM-001, section 4.5).
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePosixPath
from typing import Final

from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    FilesystemContentSourcesAdapter,
)
from psim_core.model.errors import PsimError
from psim_core.model.spec_sources import SpecSources

TOOL_NAME: Final = "check_spec_files.py"


def list_spec_errors(sources: SpecSources, directory: Path) -> list[str]:
    """Return one message for each file that is absent or different."""
    errors = []
    for source in sources.sources:
        name = f"{source.doc} {source.version}: {source.file}"
        path = directory / source.file
        if not path.is_file():
            errors.append(f"{name}: the file is absent")
            continue
        with path.open("rb") as file:
            actual = hashlib.file_digest(file, "sha256").hexdigest()
        if actual != source.sha256:
            errors.append(f"{name}: SHA-256 is {actual}")
    return errors


def read_sources(path: Path) -> SpecSources:
    """Read the list.

    Raises:
        PsimError: The file is absent or not valid.
    """
    adapter = FilesystemContentSourcesAdapter(path.parent)
    document = adapter.retrieve(PurePosixPath(path.name))
    return SpecSources.from_json(json.dumps(document.value))


def run(argv: list[str]) -> int:
    """Return 0 if all files are right, or 1."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--spec-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        sources = read_sources(args.sources)
    except PsimError as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    errors = list_spec_errors(sources, args.spec_dir)
    for error in errors:
        sys.stderr.write(f"{error}\n")
    if not errors:
        sys.stdout.write(f"{len(sources.sources)} files are right\n")
    return 1 if errors else 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
