"""Read the files that a person gives to a command."""

from pathlib import Path
from typing import Final

from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    parse_content,
)
from psim_core.authoring.source_document import ContentSyntaxError
from psim_core.decoding.decoding_rules import DecodingRules
from psim_core.model.content_files import InterfaceRules
from psim_core.model.contract import Contract
from psim_core.model.dissection_rules import (
    DISSECTION_RULES_FILE,
    DissectionRules,
)
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import compute_files_rev
from psim_core.model.probe_rules import PROBE_RULES_FILE
from psim_core.model.protocol_adapter import ProtocolAdapter

_ADAPTER_DIRECTORY: Final = "adapters"
# These have a revision of their own, or no effect on S4 (table B5-8).
_OTHER_DIRECTORIES: Final = frozenset({"correlation", "wireshark-profile"})
_PRIVACY_FILE: Final = "privacy.yaml"
_INTERFACES_FILE: Final = "interfaces.yaml"
# The other files of the directory are protocol adapters.
_RULE_FILES: Final = frozenset(
    {
        _INTERFACES_FILE,
        Path(PROBE_RULES_FILE).name,
        Path(DISSECTION_RULES_FILE).name,
    }
)


def read_adapter_files(content_dir: Path) -> dict[str, bytes]:
    """Return the files that `adapter_rev` covers, by their relative path.

    Raises:
        InputDataError: The content directory has no adapter files.
    """
    root = content_dir / _ADAPTER_DIRECTORY
    files = {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*.yaml"))
        if path.name != _PRIVACY_FILE
        and not _OTHER_DIRECTORIES.intersection(path.relative_to(root).parts)
    }
    if not files:
        raise InputDataError(f"no adapter files in {root}")
    return files


def read_decoding_rules(content_dir: Path) -> DecodingRules:
    """Read the files that S4 and S8 need.

    Raises:
        InputDataError: A file is missing or breaks its contract, or two
            adapters read the same protocol.
    """
    root = content_dir / _ADAPTER_DIRECTORY
    files = read_adapter_files(content_dir)
    adapters = tuple(
        read_input_file(root / name, ProtocolAdapter)
        for name in files
        if name not in _RULE_FILES
    )
    if len({adapter.detect for adapter in adapters}) != len(adapters):
        raise InputDataError(f"two adapters in {root} read one protocol")
    return DecodingRules(
        adapter_rev=compute_files_rev(files),
        dissection=read_input_file(
            content_dir / DISSECTION_RULES_FILE, DissectionRules
        ),
        adapters=adapters,
        interfaces=read_input_file(
            root / _INTERFACES_FILE, InterfaceRules
        ).interfaces,
    )


def read_input_file[C: Contract](path: Path, contract: type[C]) -> C:
    """Read a YAML 1.2 or JSON file into an object of the domain model.

    Raises:
        InputDataError: The file is missing, is not YAML or breaks the
            contract. The message has no text of the file.
    """
    try:
        document, _ = parse_content(path.read_bytes())
    except OSError as err:
        raise InputDataError(f"cannot read {path}: {err.strerror}") from err
    except ContentSyntaxError as err:
        # Its text can show a value of the file, so give only the line.
        raise InputDataError(
            f"{path}:{err.line}: not valid YAML 1.2, or a value or an alias "
            "that is not allowed"
        ) from None
    try:
        return contract.from_document(document)
    except InputDataError as err:
        raise InputDataError(f"{path}: {err}") from None
