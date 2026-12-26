"""Read the files that a person gives to a command."""

from pathlib import Path

from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    parse_content,
)
from psim_core.authoring.source_document import ContentSyntaxError
from psim_core.model.contract import Contract
from psim_core.model.errors import InputDataError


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
