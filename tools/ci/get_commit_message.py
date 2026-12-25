#!/usr/bin/env python3
"""Get the commit message that a pull request will become.

GitHub joins the title and the description of the pull request when it
does a squash merge. The project tool adds attribution lines around the
description. They are not part of the commit message, so this script
removes them before commitlint reads the text.

The title and the description come from the environment variables
PR_TITLE and PR_BODY. Text from a pull request must never be part of a
shell command.
"""

import argparse
import os
import re
import sys
from typing import Final

TOOL_NAME: Final = "get_commit_message.py"

_ATTRIBUTION_LINES = (
    re.compile(r"<!-- claude-projects-attribution: .*-->"),
    re.compile(r"_Requested by \*\*.*\*\* .*_"),
    re.compile(r"\U0001f916 Generated with \[Claude Code\]\(\S+\)"),
    re.compile(r"https://claude\.ai/code/session_\w+"),
)


def compose_commit_message(title: str, body: str) -> str:
    """Return title and description without the attribution lines."""
    lines = [
        line.rstrip()
        for line in body.splitlines()
        if not any(p.fullmatch(line.strip()) for p in _ATTRIBUTION_LINES)
    ]
    text = "\n".join(lines).strip("\n")
    return f"{title}\n\n{text}\n" if text else f"{title}\n"


def run(argv: list[str]) -> int:
    """Write the message to standard output and return the exit code."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.parse_args(argv)
    message = compose_commit_message(
        os.environ["PR_TITLE"], os.environ.get("PR_BODY", "")
    )
    sys.stdout.write(message)
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
