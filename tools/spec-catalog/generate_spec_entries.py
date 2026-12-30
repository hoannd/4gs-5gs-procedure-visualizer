#!/usr/bin/env python3
"""Write the Spec Entries that come from the 3GPP files on this machine.

These are steps 1 to 3 of table D5-5 in SAD-PSIM-001. The 3GPP files stay
outside the repository, so the results are in Git: `psim spec build` and the
CI have only the results.
"""

import argparse
import json
import sys
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path, PurePosixPath
from typing import Final

import asn1_entries
import avp_entries
import nas_entries
import openapi_entries
import tlv_entries
from entry_file import format_entry
from generation import Generation
from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    FilesystemContentSourcesAdapter,
)
from psim_core.authoring.source_document import ContentSyntaxError
from psim_core.model.contract import Contract
from psim_core.model.errors import ConflictError, InputDataError, PsimError
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.spec_generation import (
    ASN1Catalog,
    AVPCatalog,
    Layer3Catalog,
    OpenAPICatalog,
    SpecDifference,
    SpecDifferences,
    TLVCatalog,
)
from psim_core.model.spec_sources import SpecSources
from spec_store import SpecStore

TOOL_NAME: Final = "generate_spec_entries.py"

_CATALOG: Final = PurePosixPath("spec-catalog")

type _Generate = Callable[
    [FilesystemContentSourcesAdapter, SpecStore], Generation
]


def _bind[C: Contract](
    name: str, model: type[C], generate: Callable[[C, SpecStore], Generation]
) -> _Generate:
    """Return a generator that reads its own list of messages."""

    def run_generator(
        content: FilesystemContentSourcesAdapter, store: SpecStore
    ) -> Generation:
        path = _CATALOG / f"generators/{name}.yaml"
        return generate(_read(content, path, model), store)

    return run_generator


def _generate_openapi(
    content: FilesystemContentSourcesAdapter, store: SpecStore
) -> Generation:
    """Run the generator that also reads the table of a protocol adapter."""
    path = _CATALOG / "generators/openapi.yaml"
    catalog = _read(content, path, OpenAPICatalog)
    path = PurePosixPath("adapters") / f"{catalog.adapter}.yaml"
    adapter = _read(content, path, ProtocolAdapter)
    return openapi_entries.generate(catalog, adapter, store)


# One line for each kind of source. The name is that of two files:
# generators/<name>.yaml and differences/<name>.yaml.
GENERATORS: Final[Mapping[str, _Generate]] = {
    "asn1": _bind("asn1", ASN1Catalog, asn1_entries.generate),
    "layer3": _bind("layer3", Layer3Catalog, nas_entries.generate),
    "tlv": _bind("tlv", TLVCatalog, tlv_entries.generate),
    "avp": _bind("avp", AVPCatalog, avp_entries.generate),
    "openapi": _generate_openapi,
}


def _read[C: Contract](
    content: FilesystemContentSourcesAdapter,
    path: PurePosixPath,
    model: type[C],
) -> C:
    try:
        return model.from_json(json.dumps(content.retrieve(path).value))
    except ContentSyntaxError as err:
        raise InputDataError(f"{path}:{err.line}: {err}") from err


def list_unexplained(
    found: Iterable[SpecDifference], known: Iterable[SpecDifference]
) -> list[str]:
    """Return one message for each difference that is on one side only."""
    actual, explained = set(found), set(known)
    return [
        f"{text}: {_describe(item)}"
        for text, items in (
            ("no reason for a difference", actual - explained),
            ("the difference is not there", explained - actual),
        )
        for item in sorted(items, key=_describe)
    ]


def _describe(item: SpecDifference) -> str:
    """Return the difference in the form that the YAML file has."""
    fields = item.model_dump(mode="json", exclude_none=True)
    return json.dumps(fields, ensure_ascii=False)


def generate_files(
    content_directory: Path, store: SpecStore
) -> dict[str, bytes]:
    """Return the name and the bytes of each file.

    Raises:
        PsimError: A generator failed, or a difference has no reason.
    """
    content = FilesystemContentSourcesAdapter(content_directory)
    files: dict[str, bytes] = {}
    errors: list[str] = []
    for name, generate in GENERATORS.items():
        result = generate(content, store)
        path = _CATALOG / f"differences/{name}.yaml"
        known = _read(content, path, SpecDifferences).list_differences()
        errors += [
            f"{path}: {error}"
            for error in list_unexplained(result.differences, known)
        ]
        for entry in result.entries:
            file = f"{entry.spec_key}.yaml"
            if file in files:
                raise ConflictError(f"two generators make {entry.spec_key}")
            files[file] = format_entry(entry)
    if errors:
        raise ConflictError("\n".join(errors))
    return files


def write_files(directory: Path, files: Mapping[str, bytes]) -> list[str]:
    """Make the directory have these files only, and return the changes."""
    directory.mkdir(exist_ok=True)
    old = {path.name: path for path in directory.glob("*.yaml")}
    changes = []
    for name in sorted(old.keys() - files.keys()):
        old[name].unlink()
        changes.append(f"removed {name}")
    for name, data in sorted(files.items()):
        if name not in old:
            changes.append(f"added {name}")
        elif old[name].read_bytes() != data:
            changes.append(f"changed {name}")
        else:
            continue
        (directory / name).write_bytes(data)
    return changes


def run(argv: list[str]) -> int:
    """Write the files and return 0, or 1 if there is an error."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--content-dir", type=Path, required=True)
    parser.add_argument("--spec-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    content_directory: Path = args.content_dir
    try:
        sources = _read(
            FilesystemContentSourcesAdapter(content_directory),
            _CATALOG / "sources.yaml",
            SpecSources,
        )
        files = generate_files(
            content_directory, SpecStore(sources, args.spec_dir)
        )
    except PsimError as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    changes = write_files(content_directory / _CATALOG / "generated", files)
    for change in changes:
        sys.stdout.write(f"{change}\n")
    sys.stdout.write(f"{len(files)} entries, {len(changes)} changes\n")
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
