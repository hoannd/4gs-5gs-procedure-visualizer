"""Read the files that a person gives to a command."""

from pathlib import Path

from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

from psim_core.model.contract import Contract
from psim_core.model.errors import InputDataError


def read_input_file[C: Contract](path: Path, contract: type[C]) -> C:
    """Read a YAML 1.2 or JSON file into an object of the domain model.

    Raises:
        InputDataError: The file is missing, is not YAML or breaks the
            contract. The message has no text of the file.
    """
    try:
        document = YAML(typ="safe", pure=True).load(path.read_bytes())
    except OSError as err:
        raise InputDataError(f"cannot read {path}: {err.strerror}") from err
    except YAMLError, ValueError, RecursionError:
        raise InputDataError(f"{path} is not a valid YAML file") from None
    try:
        return contract.from_document(document)
    except InputDataError as err:
        raise InputDataError(f"{path}: {err}") from None
