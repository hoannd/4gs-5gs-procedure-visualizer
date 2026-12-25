#!/usr/bin/env python3
"""Write the JSON Schema files of the domain model into one directory."""

import argparse
import json
import sys
from pathlib import Path
from typing import Final

from psim_core.model.json_schemas import build_json_schemas

TOOL_NAME: Final = "export_schemas.py"


def export_schemas(directory: Path) -> list[Path]:
    """Write all schemas, remove old ones and return the written paths."""
    schemas = build_json_schemas()
    for path in directory.glob("*.json"):
        if path.name not in schemas:
            path.unlink()
    paths = []
    for name, schema in schemas.items():
        path = directory / name
        text = json.dumps(schema, indent=2, ensure_ascii=False)
        path.write_text(f"{text}\n", encoding="utf-8")
        paths.append(path)
    return paths


def run(argv: list[str]) -> int:
    """Write the files and return 0, or 1 if there is no such directory."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("directory", type=Path, help="target directory")
    directory: Path = parser.parse_args(argv).directory
    if not directory.is_dir():
        sys.stderr.write(f"{TOOL_NAME}: no directory {directory}\n")
        return 1
    for path in export_schemas(directory):
        sys.stdout.write(f"{path}\n")
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
