#!/usr/bin/env python3
"""Look for the identifiers of golden traces in a log.

`make e2e` gives the log of the containers on stdin, after they worked on
these traces. The scan is layer two of the privacy filter (SAD-PSIM-001,
C.9.5). It never shows the value or the line that has it.
"""

import argparse
import json
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Final

from ruamel.yaml import YAML

from psim_adapters.input_files import read_input_file
from psim_core.model.catalog import UEIdentifier
from psim_core.model.errors import PsimError
from psim_core.model.privacy_rules import (
    PRIVACY_RULES_FILE,
    PrivacyRules,
    ValueKind,
)
from psim_core.publication.leak_scanner import LeakScanner
from psim_core.publication.real_values import RealValue, list_ue_values

TOOL_NAME: Final = "scan_log.py"

_INDEX_FILE: Final = "expected/message-index.jsonl"


def read_real_values(golden: Path, rules: PrivacyRules) -> Iterator[RealValue]:
    """Return the values of the UEs and the nodes of one golden trace."""
    lines = (golden / _INDEX_FILE).read_text(encoding="utf-8").splitlines()
    yield from list_ue_values(
        (
            UEIdentifier(
                kind=item["kind"],
                value=item["value"],
                valid_from=0,
                valid_to=0,
                evidence_key=record["key"],
            )
            for record in map(json.loads, lines)
            for item in record["ids"]
        ),
        rules,
    )
    topology = YAML(typ="safe").load(
        (golden / "topology.yaml").read_text(encoding="utf-8")
    )
    for node in topology["nodes"]:
        for address in node["addresses"]:
            yield RealValue(ValueKind.NODE_ADDRESS, address)


def list_leaks(lines: Iterable[str], scanner: LeakScanner) -> list[str]:
    """Return the number of each line with a real value, and its kinds."""
    return [
        f"line {number} ({', '.join(kinds)})"
        for number, line in enumerate(lines, start=1)
        if (kinds := scanner.scan_text(line))
    ]


def run(argv: list[str]) -> int:
    """Scan stdin and return 0, or 1 for a finding or a log without work."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("traces", type=Path, nargs="+", metavar="DIRECTORY")
    parser.add_argument("--content-dir", type=Path, default=Path("content"))
    parser.add_argument(
        "--expect",
        required=True,
        help="text that the log must have, so that an empty log fails",
    )
    args = parser.parse_args(argv)
    lines = sys.stdin.read().splitlines()
    if not any(args.expect in line for line in lines):
        sys.stderr.write(f"{TOOL_NAME}: no line has '{args.expect}'\n")
        return 1
    try:
        rules = read_input_file(
            args.content_dir / PRIVACY_RULES_FILE, PrivacyRules
        )
        scanner = LeakScanner(
            value
            for golden in args.traces
            for value in read_real_values(golden, rules)
        )
    except (PsimError, OSError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    leaks = list_leaks(lines, scanner)
    for leak in leaks:
        sys.stderr.write(f"{TOOL_NAME}: a real value in {leak}\n")
    sys.stdout.write(f"{len(lines)} lines, {len(leaks)} with a real value\n")
    return 1 if leaks else 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
