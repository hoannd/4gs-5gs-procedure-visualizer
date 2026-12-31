#!/usr/bin/env python3
"""Choose the long jobs of the CI that a change needs.

The names of the changed files come from standard input, each with a zero
byte at its end, as `git diff --name-only -z` writes them. The output has the
form of GITHUB_OUTPUT.
"""

import argparse
import re
import sys
from typing import Final

TOOL_NAME: Final = "choose_jobs.py"

# No job builds or reads these files for the running system.
_DOCUMENTS: Final = re.compile(r"(docs|\.claude)/.*|CLAUDE\.md")

# A change of these files can break the installation, the upgrade or the way
# back. The lock files are here because the images hold these packages.
_DEPLOYMENT: Final = re.compile(
    r"(deploy|tools/deploy|test/e2e|\.github/workflows)/.*"
    r"|packages/psim_adapters/postgres/migrations/.*"
    r"|Makefile"
    r"|(.*/)?(uv\.lock|pyproject\.toml|package\.json|package-lock\.json)"
)


def choose_jobs(paths: list[str]) -> dict[str, bool]:
    """Return for each long job if it must run. No path means all jobs."""
    if not paths:
        return {"e2e": True, "staging": True}
    return {
        "e2e": not all(_DOCUMENTS.fullmatch(path) for path in paths),
        "staging": any(_DEPLOYMENT.fullmatch(path) for path in paths),
    }


def run(argv: list[str]) -> int:
    """Read the paths, write one line for each job, return the exit code."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.parse_args(argv)
    paths = [path for path in sys.stdin.read().split("\0") if path]
    for job, is_needed in choose_jobs(paths).items():
        sys.stdout.write(f"{job}={str(is_needed).lower()}\n")
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
