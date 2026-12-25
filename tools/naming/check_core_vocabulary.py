#!/usr/bin/env python3
"""Check that psim_core names no field and no protocol of the traces.

Names of protocols and of tshark fields belong in content/ (SAD-PSIM-001,
principle N5). The check finds a field such as "gtpv2.message_type" and a
string that is only the name of a protocol, such as "ngap".
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Final

TOOL_NAME: Final = "check_core_vocabulary.py"

_PROTOCOL = (
    r"(?:s1ap|ngap|x2ap|xnap|f1ap|e1ap|gtpv2|gtp|pfcp|diameter|http2"
    r"|nas[-_]eps|nas[-_]5gs|lte[-_]rrc|nr[-_]rrc|gsm_a|e212)"
)
# The name of the transport layer alone is a value of the Message Record
# (SAD-PSIM-001, Z.2.3). A field of it is still a field of a trace.
_FIELD_NAME = re.compile(rf"\b(?:{_PROTOCOL}|sctp|udp|tcp)\.[a-z]")
_PROTOCOL_STRING = re.compile(rf"(?P<quote>[\"']){_PROTOCOL}(?P=quote)")


def list_vocabulary_errors(name: str, text: str) -> list[str]:
    """Return one message for each line that names a protocol or a field."""
    return [
        f"{name}:{number}: a protocol or field name belongs in content/: "
        f"{line.strip()}"
        for number, line in enumerate(text.splitlines(), start=1)
        if _FIELD_NAME.search(line) or _PROTOCOL_STRING.search(line)
    ]


def run(argv: list[str]) -> int:
    """Check all modules and return 0 for no finding, 1 for a finding."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("directory", type=Path, help="directory to check")
    directory: Path = parser.parse_args(argv).directory
    modules = sorted(directory.rglob("*.py"))
    if not modules:
        sys.stderr.write(f"{TOOL_NAME}: no Python module in {directory}\n")
        return 1
    errors = [
        error
        for path in modules
        for error in list_vocabulary_errors(
            str(path), path.read_text(encoding="utf-8")
        )
    ]
    for error in errors:
        sys.stderr.write(f"{error}\n")
    return 1 if errors else 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
