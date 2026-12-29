#!/usr/bin/env python3
"""Write or check the manifest of a release bundle.

`write` lists each file of the bundle with its hash in `manifest.json`, and
then writes `CHECKSUMS.sha256` for `sha256sum -c`. `check` compares a bundle
with its manifest: no file is absent, changed or unknown, each archive holds
the image that the manifest names, and each list of components (SBOM) has the
packages of the operating system.
"""

import argparse
import hashlib
import json
import sys
import tarfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Final

TOOL_NAME: Final = "release_manifest.py"
MANIFEST: Final = "manifest.json"
CHECKSUMS: Final = "CHECKSUMS.sha256"

# Package URL types of the operating systems that the images use.
SYSTEM_PACKAGES: Final = ("pkg:apk/", "pkg:deb/", "pkg:rpm/")


class BundleError(Exception):
    """The bundle cannot be described."""


def hash_file(path: Path) -> str:
    """Return the SHA-256 of a file."""
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def list_files(bundle: Path) -> list[str]:
    """Return the paths of all files except the manifest and the checksums."""
    names = (
        path.relative_to(bundle).as_posix()
        for path in bundle.rglob("*")
        if path.is_file()
    )
    return sorted(name for name in names if name not in {MANIFEST, CHECKSUMS})


def read_images(bundle: Path) -> dict[str, dict[str, str]]:
    """Read `env/images.env`: the name without registry, then its details.

    Raises:
        BundleError: An image has no digest.
    """
    images = {}
    for line in (bundle / "env" / "images.env").read_text().splitlines():
        reference = line.partition("=")[2]
        tagged, _, digest = reference.partition("@")
        if not digest:
            raise BundleError(f"no digest in {line}")
        name = tagged.rpartition("/")[2].partition(":")[0]
        images[name] = {
            "reference": reference,
            "digest": digest,
            "archive": f"images/{name}.tar",
            "sbom": f"sbom/{name}.spdx.json",
        }
    return images


def write_manifest(bundle: Path, facts: dict[str, Any]) -> None:
    """Write the manifest with these facts, then the checksums."""
    files = {name: hash_file(bundle / name) for name in list_files(bundle)}
    manifest = {
        "schema_version": 2,
        **facts,
        "images": read_images(bundle),
        "files": files,
    }
    path = bundle / MANIFEST
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    sums = files | {MANIFEST: hash_file(path)}
    (bundle / CHECKSUMS).write_text(
        "".join(f"{sums[name]}  {name}\n" for name in sorted(sums))
    )


def check_bundle(bundle: Path) -> list[str]:
    """Return the faults of the bundle, none when it is good."""
    manifest = json.loads((bundle / MANIFEST).read_text())
    return [
        *_find_file_faults(bundle, manifest["files"]),
        *_find_checksum_faults(bundle, manifest["files"]),
        *_find_image_faults(bundle, manifest["images"]),
        *_find_wireshark_faults(bundle, manifest),
    ]


def _find_file_faults(bundle: Path, files: dict[str, str]) -> Iterator[str]:
    present = set(list_files(bundle))
    for name in sorted(present - files.keys()):
        yield f"{name} is not in the manifest"
    for name in sorted(files.keys() - present):
        yield f"{name} is absent"
    for name in sorted(files.keys() & present):
        if hash_file(bundle / name) != files[name]:
            yield f"{name} does not have the hash of the manifest"


def _find_checksum_faults(bundle: Path, files: dict[str, str]) -> Iterator[str]:
    lines = (bundle / CHECKSUMS).read_text().splitlines()
    sums = {
        name: value for value, _, name in (x.partition("  ") for x in lines)
    }
    if sums != files | {MANIFEST: hash_file(bundle / MANIFEST)}:
        yield f"{CHECKSUMS} and the manifest are different"


def _find_image_faults(
    bundle: Path, images: dict[str, dict[str, str]]
) -> Iterator[str]:
    if images != read_images(bundle):
        yield "env/images.env and the manifest name different images"
    for name, image in sorted(images.items()):
        archive = bundle / image["archive"]
        if not archive.is_file():
            yield f"no archive of {name}"
        elif image["digest"] not in _read_archive_digests(archive):
            yield f"{image['archive']} does not hold {image['digest']}"
        packages = _read_packages(bundle / image["sbom"])
        if not any(url.startswith(SYSTEM_PACKAGES) for url in packages):
            yield f"{image['sbom']} has no package of the operating system"


def _find_wireshark_faults(
    bundle: Path, manifest: dict[str, Any]
) -> Iterator[str]:
    # The project compiles Wireshark, so no package manager knows it.
    needed = f"pkg:generic/wireshark@{manifest['pins']['wireshark']}"
    if needed not in _read_packages(bundle / "sbom/psim-worker.spdx.json"):
        yield f"the SBOM of psim-worker does not have {needed}"


def _read_archive_digests(archive: Path) -> set[str]:
    with tarfile.open(archive) as members:
        index = members.extractfile("index.json")
        if index is None:
            return set()
        return {entry["digest"] for entry in json.load(index)["manifests"]}


def _read_packages(sbom: Path) -> set[str]:
    if not sbom.is_file():
        return set()
    return {
        reference["referenceLocator"].partition("?")[0]
        for package in json.loads(sbom.read_text())["packages"]
        for reference in package.get("externalRefs", [])
        if reference["referenceType"] == "purl"
    }


def run(argv: list[str]) -> int:
    """Write or check one manifest."""
    parser = argparse.ArgumentParser(prog=TOOL_NAME, description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    write = commands.add_parser("write", help="read the facts as JSON on stdin")
    check = commands.add_parser("check")
    for command in (write, check):
        command.add_argument("bundle", type=Path)
    options = parser.parse_args(argv)

    try:
        if options.command == "write":
            write_manifest(options.bundle, json.load(sys.stdin))
            return 0
        faults = check_bundle(options.bundle)
    except (BundleError, OSError, ValueError, KeyError, tarfile.TarError) as e:
        sys.stderr.write(f"{TOOL_NAME}: {type(e).__name__}: {e}\n")
        return 1
    for fault in faults:
        sys.stderr.write(f"{TOOL_NAME}: {fault}\n")
    if not faults:
        sys.stderr.write(f"{TOOL_NAME}: {options.bundle} is complete\n")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
