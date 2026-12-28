#!/usr/bin/env python3
"""Put the built content and the built web application into one directory.

Any web server can serve the result (SAD-PSIM-001, B.7.4). The tool writes the
two pointer files for content without evidence. The publication of Evidence
Packs in R0-11 writes them for real packs.
"""

import argparse
import shutil
import sys
from pathlib import Path
from typing import Final

from psim_core.model.errors import PsimError
from psim_core.model.evidence_pack import EvidenceIndex, VariantPacks
from psim_core.model.publication import CurrentPublication
from psim_core.model.scenario import ScenarioIndex

TOOL_NAME: Final = "build_static_site.py"

_MARKER: Final = ".psim-static-site"
_MIN_APP_VERSION: Final = "0.1.0"


class SiteError(PsimError):
    """The site cannot be built from these directories."""


def build_static_site(
    publish: Path, content_rev: str, app: Path | None, site: Path
) -> None:
    """Replace the directory `site`. Without `app` it has only the data.

    Raises:
        SiteError: An input is absent, or `site` is not from this tool.
        InputDataError: The scenario index breaks its contract.
    """
    sources = [publish / part / content_rev for part in ("scenario", "spec")]
    for path in [*sources, *([app] if app else [])]:
        if not path.is_dir():
            raise SiteError(f"no directory {path}")
    index = ScenarioIndex.from_json(
        (publish / "scenario" / content_rev / "index.json").read_bytes()
    )

    if site.exists():
        if not (site / _MARKER).is_file():
            raise SiteError(f"{site} is not a site of this tool, keep it")
        shutil.rmtree(site)
    if app:
        shutil.copytree(app, site)
    static = site / "static"
    for source in sources:
        shutil.copytree(source, static / source.parent.name / content_rev)
    (site / _MARKER).touch()

    evidence = EvidenceIndex(
        schema_version=1,
        version=1,
        variants={
            item.variant: VariantPacks(default=None, packs=())
            for item in index.variants
        },
    )
    (static / "evidence").mkdir()
    (static / "evidence" / "index.json").write_bytes(evidence.to_json())
    current = CurrentPublication(
        schema_version=1,
        content_rev=content_rev,
        evidence_version=evidence.version,
        min_app_version=_MIN_APP_VERSION,
    )
    (static / "current.json").write_bytes(current.to_json())


def run(argv: list[str]) -> int:
    """Build the site and return 0, or 1 with a message on an error."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--publish-dir", type=Path, required=True)
    parser.add_argument("--content-rev", required=True)
    parser.add_argument("--app-dir", type=Path, help="built web application")
    parser.add_argument("--site-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        build_static_site(
            args.publish_dir, args.content_rev, args.app_dir, args.site_dir
        )
    except (PsimError, OSError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    sys.stdout.write(f"{args.site_dir}\n")
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
