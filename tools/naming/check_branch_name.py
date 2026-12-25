#!/usr/bin/env python3
"""Check a Git branch name against NC-CUDP-009 Part 1, section 4.7."""

import argparse
import re
import sys
from typing import Final

TOOL_NAME: Final = "check_branch_name.py"

MAX_LENGTH = 60
MIN_WORDS = 2
MAX_WORDS = 6

_DESCRIPTION = r"(?P<description>[a-z0-9]+(?:-[a-z0-9]+)*)"
_NUMBER = r"(?:0|[1-9][0-9]*)"
_ISSUE = r"PSIM-[1-9][0-9]*"
_TYPE = r"build|chore|ci|docs|feat|fix|perf|refactor|revert|style|test"

SHORT_BRANCH = re.compile(rf"(?P<type>{_TYPE})/{_ISSUE}-{_DESCRIPTION}")
BACKPORT_BRANCH = re.compile(
    rf"backport/{_NUMBER}\.{_NUMBER}/{_ISSUE}-{_DESCRIPTION}"
)
RELEASE_BRANCH = re.compile(rf"release/{_NUMBER}\.{_NUMBER}")


def list_branch_name_errors(name: str) -> list[str]:
    """Return one message for each broken rule, or an empty list."""
    errors = []
    if len(name) > MAX_LENGTH:
        errors.append(
            f"SCM.BR.08: the name has {len(name)} characters, "
            f"the limit is {MAX_LENGTH}"
        )
    if name == "main" or RELEASE_BRANCH.fullmatch(name):
        return errors

    match = SHORT_BRANCH.fullmatch(name) or BACKPORT_BRANCH.fullmatch(name)
    if match is None:
        errors.append(
            "SCM.BR.08: the name must have the form "
            "<type>/PSIM-<n>-<description>, release/<major>.<minor> or "
            "backport/<major>.<minor>/PSIM-<n>-<description>"
        )
        return errors

    words = match["description"].split("-")
    if not MIN_WORDS <= len(words) <= MAX_WORDS:
        errors.append(
            f"SCM.BR.04: the description has {len(words)} words, "
            f"it must have {MIN_WORDS} to {MAX_WORDS}"
        )
    if match.groupdict().get("type") == words[0]:
        errors.append(
            f"SCM.BR.04: the description repeats the type '{words[0]}'"
        )
    return errors


def run(argv: list[str]) -> int:
    """Check the name and return 0 for a valid name, 1 for a wrong one."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("name", help="branch name to check")
    name = parser.parse_args(argv).name
    errors = list_branch_name_errors(name)
    for error in errors:
        sys.stderr.write(f"{name!r}: {error}\n")
    return 1 if errors else 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
