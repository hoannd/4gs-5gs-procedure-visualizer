#!/usr/bin/env python3
"""Put the built content and the built web application into one directory.

Any web server can serve the result (SAD-PSIM-001, B.7.4). The Evidence Packs
come from `psim publish`. A publish directory without packs gets an index that
has all variants and no pack.
"""

import argparse
import shutil
import sys
from pathlib import Path
from typing import Final

from psim_core.model.errors import PsimError
from psim_core.model.evidence_pack import EvidenceIndex, VariantPacks
from psim_core.model.publication import MIN_APP_VERSION, CurrentPublication
from psim_core.model.scenario import ScenarioIndex
from psim_core.model.vocabulary import PrivacyProfile

TOOL_NAME: Final = "build_static_site.py"

_MARKER: Final = ".psim-static-site"
_INDEX_FILE: Final = "index.json"


class SiteError(PsimError):
    """The site cannot be built from these directories."""


def build_static_site(
    publish: Path, content_rev: str, app: Path | None, site: Path
) -> None:
    """Replace the directory `site`. Without `app` it has only the data.

    Raises:
        SiteError: An input is absent, a pack is raw, or `site` is not from
            this tool.
        InputDataError: The scenario index breaks its contract.
    """
    sources = [publish / part / content_rev for part in ("scenario", "spec")]
    for path in [*sources, *([app] if app else [])]:
        if not path.is_dir():
            raise SiteError(f"no directory {path}")
    index = ScenarioIndex.from_json(
        (publish / "scenario" / content_rev / "index.json").read_bytes()
    )
    published = publish / "evidence"
    evidence = _read_evidence(published / _INDEX_FILE)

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

    if evidence is not None:
        shutil.copytree(published, static / "evidence")
    else:
        evidence = _build_empty_index(index)
        (static / "evidence").mkdir()
        (static / "evidence" / _INDEX_FILE).write_bytes(evidence.to_json())
    current = CurrentPublication(
        schema_version=1,
        content_rev=content_rev,
        evidence_version=evidence.version,
        min_app_version=MIN_APP_VERSION,
    )
    (static / "current.json").write_bytes(current.to_json())


def _read_evidence(path: Path) -> EvidenceIndex | None:
    if not path.is_file():
        return None
    evidence = EvidenceIndex.from_json(path.read_bytes())
    raw = [
        pack.pack_id
        for variant in evidence.variants.values()
        for pack in variant.packs
        if pack.privacy_profile is PrivacyProfile.RAW
    ]
    if raw:
        raise SiteError(
            f"a site must not have packs with real values: {', '.join(raw)}"
        )
    return evidence


def _build_empty_index(index: ScenarioIndex) -> EvidenceIndex:
    return EvidenceIndex(
        schema_version=1,
        version=1,
        variants={
            item.variant: VariantPacks(default=None, packs=())
            for item in index.variants
        },
    )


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
