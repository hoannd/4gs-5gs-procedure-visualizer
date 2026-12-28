"""Content files of a Content Author, in YAML 1.2 on a local disk."""

from collections.abc import Sequence
from pathlib import Path, PurePosixPath
from typing import Any

from pydantic import JsonValue
from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.composer import Composer
from ruamel.yaml.error import MarkedYAMLError, YAMLError
from ruamel.yaml.events import AliasEvent

from psim_core.authoring.source_document import (
    ContentSyntaxError,
    Location,
    SourceDocument,
)
from psim_core.model.errors import NotFoundError


class FilesystemContentSourcesAdapter:
    """Adapter of ForRetrievingContentSources."""

    def __init__(self, root: Path) -> None:
        """Use the content directory, such as `content/`.

        Raises:
            NotFoundError: The directory does not exist.
        """
        if not root.is_dir():
            raise NotFoundError(f"no content directory {root}")
        self._root = root

    def list_paths(self) -> Sequence[PurePosixPath]:
        """Return the path of each YAML file, sorted by name."""
        return sorted(
            PurePosixPath(path.relative_to(self._root).as_posix())
            for path in self._root.rglob("*")
            if path.suffix in {".yaml", ".yml"} and path.is_file()
        )

    def retrieve(self, path: PurePosixPath) -> SourceDocument:
        """Read one file, and refuse what JSON does not have."""
        try:
            data = (self._root / path).read_bytes()
        except FileNotFoundError:
            raise NotFoundError(f"no content file {path}") from None
        value, lines = parse_content(data)
        return SourceDocument(path, value, lines)


class _NoAliasComposer(Composer):
    """Stop at the first alias.

    D.1.1 wants a copy in the text. A few aliases can also make a document
    of any size, and the loader turns a value inside itself into null.
    """

    def compose_node(self, parent: Any, index: Any) -> Any:
        if self.parser.check_event(AliasEvent):
            line = self.parser.peek_event().start_mark.line + 1
            raise ContentSyntaxError("a YAML alias is not allowed", line)
        return super().compose_node(parent, index)


def parse_content(data: bytes) -> tuple[JsonValue, dict[Location, int]]:
    """Return the data of a YAML text, and the line of each value.

    Raises:
        ContentSyntaxError: The text is not YAML 1.2, or it has a value that
            JSON does not have, or an alias.
    """
    # Only this loader keeps the line of each value. It makes no object of
    # a class that the file names, so it is as safe as the safe loader.
    loader = YAML(typ="rt")
    loader.Composer = _NoAliasComposer
    try:
        document = loader.load(data)
    except MarkedYAMLError as err:
        mark = err.problem_mark
        reason = err.problem or "the file is not YAML"
        raise ContentSyntaxError(
            reason.splitlines()[0], mark.line + 1 if mark else 1
        ) from None
    except (YAMLError, ValueError) as err:
        # A byte that is not text, or a date that does not exist.
        reason = str(err).splitlines()[0]
        raise ContentSyntaxError(f"not YAML: {reason}", 1) from None
    except RecursionError:
        raise ContentSyntaxError("the data is nested too deep", 1) from None
    lines: dict[Location, int] = {}
    return _convert(document, (), 1, lines), lines


def _convert(
    value: Any,
    location: Location,
    line: int,
    lines: dict[Location, int],
) -> JsonValue:
    """Return plain data, and write the line of each value into `lines`."""
    lines[location] = line
    if isinstance(value, CommentedMap):
        if value.merge:
            raise ContentSyntaxError("a YAML merge key is not allowed", line)
        result: dict[str, JsonValue] = {}
        for key, item in value.items():
            item_line = value.lc.key(key)[0] + 1
            if not isinstance(key, str):
                raise ContentSyntaxError(
                    f"put the key {key} in quotes", item_line
                )
            result[str(key)] = _convert(
                item, (*location, str(key)), item_line, lines
            )
        return result
    if isinstance(value, CommentedSeq):
        # The loader keeps no line of an item when it does not know the tag.
        if value and value.lc.data is None:
            raise ContentSyntaxError("a tag on a list is not allowed", line)
        return [
            _convert(
                item,
                (*location, index),
                value.lc.item(index)[0] + 1,
                lines,
            )
            for index, item in enumerate(value)
        ]
    return _convert_scalar(value, line)


def _convert_scalar(value: Any, line: int) -> JsonValue:
    # The loader has its own classes of numbers and strings.
    if value is None or isinstance(value, bool):
        return value
    for kind in (str, int, float):
        if isinstance(value, kind):
            return kind(value)
    raise ContentSyntaxError(f"put the value {value} in quotes", line)
