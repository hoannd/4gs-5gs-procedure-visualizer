#!/usr/bin/env python3
"""Copy the licence texts out of the file system of an image.

The input is the archive that `docker export` writes. A package manager and
the wheels of Python put the texts at known places. A package without a text
is still in the list of the components, with the name of its licence.
"""

import argparse
import re
import sys
import tarfile
from pathlib import Path, PurePosixPath
from typing import IO, Final

TOOL_NAME: Final = "collect_licenses.py"

_PLACES: Final = re.compile(
    r"""
    usr/share/doc/[^/]+/copyright              # Debian and Ubuntu
    | usr/share/common-licenses/.+             # the texts they refer to
    | usr/share/licenses/.+                    # Red Hat
    | .+\.dist-info/(?:licenses/.+|(?:LICEN[CS]E|COPYING|NOTICE)[^/]*)
    | .+/site-packages/(?:.+/)?(?:LICEN[CS]E|COPYING|NOTICE)[^/]*
    | opt/(?:[^/]+/)*(?:LICEN[CS]E|COPYING|NOTICE)(?:\.[a-z]+)?
    """,
    re.VERBOSE,
)
_CODE_SUFFIXES: Final = frozenset({".py", ".pyc", ".so"})


class LicenseError(Exception):
    """The archive has a path that is not safe to write."""


def is_license(path: PurePosixPath) -> bool:
    """Tell whether a file of an image is the text of a licence."""
    return (
        path.suffix not in _CODE_SUFFIXES
        and _PLACES.fullmatch(str(path)) is not None
    )


def collect_licenses(archive: IO[bytes], output: Path) -> int:
    """Copy the texts to the same paths below `output`, and count them.

    Links stay out. Their target is in the archive under its own name.

    Raises:
        LicenseError: A path goes out of `output`.
    """
    count = 0
    with tarfile.open(fileobj=archive, mode="r|") as members:
        for member in members:
            path = PurePosixPath(member.name)
            if not member.isfile() or not is_license(path):
                continue
            if path.is_absolute() or ".." in path.parts:
                raise LicenseError(f"unsafe path in the archive: {path}")
            source = members.extractfile(member)
            if source is None:
                continue
            target = output / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read())
            count += 1
    return count


def run(argv: list[str]) -> int:
    """Read the archive from the standard input."""
    parser = argparse.ArgumentParser(prog=TOOL_NAME, description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args(argv)
    try:
        count = collect_licenses(sys.stdin.buffer, options.output)
    except (LicenseError, tarfile.TarError, OSError) as error:
        sys.stderr.write(f"{TOOL_NAME}: {error}\n")
        return 1
    sys.stderr.write(f"{TOOL_NAME}: {count} texts in {options.output}\n")
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
