#!/usr/bin/env python3
"""Write the OpenAPI file of the API, from which clients make their types."""

import argparse
import json
import sys
from pathlib import Path
from typing import Final

from psim_api.application import build_application
from psim_api.main import open_services

TOOL_NAME: Final = "export_openapi.py"


def run(argv: list[str]) -> int:
    """Write the file and return 0."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("file", type=Path, help="target file")
    file: Path = parser.parse_args(argv).file
    # The services open only when a server starts.
    document = build_application(open_services).openapi()
    text = json.dumps(document, indent=2, ensure_ascii=False)
    file.write_text(f"{text}\n", encoding="utf-8")
    sys.stdout.write(f"{file}\n")
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
