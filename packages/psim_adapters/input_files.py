"""Read the files that a person gives to a command."""

import json
from pathlib import Path
from typing import Final

from pydantic import BaseModel, JsonValue, ValidationError

from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    parse_content,
)
from psim_core.authoring.source_document import ContentSyntaxError
from psim_core.correlation.link_rule_set import LinkRuleSet
from psim_core.decoding.decoding_rules import DecodingRules
from psim_core.detection.signature_set import SignatureSet
from psim_core.model.content_files import InterfaceRules
from psim_core.model.contract import Contract
from psim_core.model.dissection_rules import (
    DISSECTION_RULES_FILE,
    DissectionRules,
)
from psim_core.model.errors import InputDataError
from psim_core.model.frame_lists import FRAME_LISTS_FILE, FrameLists
from psim_core.model.identifiers import compute_files_rev
from psim_core.model.link_rules import LinkRules
from psim_core.model.privacy_rules import PRIVACY_RULES_FILE
from psim_core.model.probe_rules import PROBE_RULES_FILE
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.signature import SignatureFile

_ADAPTER_DIRECTORY: Final = "adapters"
# These have a revision of their own, or no effect on S4 (table B5-8).
_OTHER_DIRECTORIES: Final = frozenset(
    {"correlation", "topology", "wireshark-profile"}
)
_LINK_RULES_DIRECTORY: Final = f"{_ADAPTER_DIRECTORY}/correlation"
_SIGNATURE_DIRECTORY: Final = "signatures"
_FAILURES_SUFFIX: Final = ".failures.yaml"
# Files without an effect on the result of S4.
_OTHER_FILES: Final = frozenset(
    {Path(PRIVACY_RULES_FILE).name, Path(FRAME_LISTS_FILE).name}
)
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
        if path.name not in _OTHER_FILES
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
        frame_lists=read_input_file(content_dir / FRAME_LISTS_FILE, FrameLists),
        adapters=adapters,
        interfaces=read_input_file(
            root / _INTERFACES_FILE, InterfaceRules
        ).interfaces,
    )


def read_link_rules(content_dir: Path) -> LinkRuleSet:
    """Read the files of `content/adapters/correlation/` for S5.

    Raises:
        InputDataError: A file breaks its contract, or there is none.
    """
    root = content_dir / _LINK_RULES_DIRECTORY
    files = _read_yaml_files(root)
    return LinkRuleSet(
        link_rules_rev=compute_files_rev(files),
        files=tuple(_read_root_file(root / name, LinkRules) for name in files),
    )


def read_signatures(content_dir: Path) -> SignatureSet:
    """Read the files of `content/signatures/` for S6.

    The revision covers the failure signatures too (table B5-8), although S6
    does not use them before R2.

    Raises:
        InputDataError: A file breaks its contract, or there is none.
    """
    root = content_dir / _SIGNATURE_DIRECTORY
    files = _read_yaml_files(root)
    return SignatureSet(
        signature_rev=compute_files_rev(files),
        signatures=tuple(
            _read_root_file(root / name, SignatureFile).root
            for name in files
            if not name.endswith(_FAILURES_SUFFIX)
        ),
    )


def _read_yaml_files(root: Path) -> dict[str, bytes]:
    files = {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*.yaml"))
    }
    if not files:
        raise InputDataError(f"no YAML files in {root}")
    return files


def read_input_file[C: Contract](path: Path, contract: type[C]) -> C:
    """Read a YAML 1.2 or JSON file into an object of the domain model.

    Raises:
        InputDataError: The file is missing, is not YAML or breaks the
            contract. The message has no text of the file.
    """
    document = _read_document(path)
    try:
        return contract.from_document(document)
    except InputDataError as err:
        raise InputDataError(f"{path}: {err}") from None


def _read_root_file[M: BaseModel](path: Path, model: type[M]) -> M:
    # These files are a list or a choice, so their class is no Contract.
    try:
        return model.model_validate_json(json.dumps(_read_document(path)))
    except ValidationError as err:
        places = {".".join(map(str, item["loc"])) for item in err.errors()}
        raise InputDataError(
            f"{path}: not valid at {', '.join(sorted(places))}, "
            "run `psim scenario validate`"
        ) from None


def _read_document(path: Path) -> JsonValue:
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
    return document
