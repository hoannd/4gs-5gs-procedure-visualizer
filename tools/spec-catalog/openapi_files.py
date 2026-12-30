"""The OpenAPI files of 3GPP: operations, and references between files.

The generator of the Message Spec Catalog and the check of the table of
service operations (SAD-PSIM-001, C.5.4 and D.5.4) both use this module.
"""

import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from typing import Any, Final
from urllib.parse import unquote

from ruamel.yaml import YAML

from psim_core.model.errors import InputDataError, NotFoundError
from spec_store import SpecStore

_METHODS: Final = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE"})
_SERVER: Final = re.compile(r"^\{apiRoot\}(/.+?)/?$")
_PARAMETER: Final = re.compile(r"\{[^}]*\}")
_VERSION: Final = re.compile(r"^(/[^/]+)/v[0-9]+(?=/|$)")


@dataclass(frozen=True, slots=True)
class Node:
    """A value in a file. A reference in it starts from this file."""

    file: str
    value: Mapping[str, Any]
    # Last part of the reference that led here, such as the name of a type.
    name: str | None = None

    def get_child(self, *keys: str) -> Node:
        """Return a value below this one, or an empty one."""
        value: Any = self.value
        for key in keys:
            value = value.get(key) or {}
        return Node(self.file, value)

    def list_children(self, key: str) -> list[Node]:
        """Return the items of the list, or of the map, with this name."""
        items = self.value.get(key) or ()
        if isinstance(items, Mapping):
            items = items.values()
        return [Node(self.file, item) for item in items]


@dataclass(frozen=True, slots=True)
class Operation:
    """One method of one path. The path starts with the name of the API."""

    method: str
    path: str
    # Path without the name and the version of the API.
    resource: str
    node: Node
    # What all methods of the path have, such as parameters.
    path_item: Node

    @property
    def key(self) -> tuple[str, str]:
        """Return the method and the path to compare."""
        return self.method, normalize_path(self.path)


def normalize_path(path: str) -> str:
    """Return the path without its version and the names of parameters.

    The table of operations agrees with every version (C.5.4).
    """
    return _PARAMETER.sub("{}", _VERSION.sub(r"\1", path))


class OpenAPIFiles:
    """Read each file one time."""

    def __init__(self, store: SpecStore, directory: str = "openapi") -> None:
        """Take the store, and the directory of the files in it."""
        self._store = store
        self._directory = directory
        self._documents: dict[str, Mapping[str, Any]] = {}

    def read(self, file: str) -> Node:
        """Return a whole file, such as `openapi/TS29502_Name.yaml`.

        Raises:
            PsimError: The file is absent or different from the list.
        """
        if file not in self._documents:
            data = self._store.get_path(file).read_bytes()
            self._documents[file] = YAML(typ="safe", pure=True).load(data)
        return Node(file, self._documents[file])

    def resolve(self, node: Node) -> Node:
        """Follow the references until there is a value.

        The result has the name of the first reference.

        Raises:
            PsimError: A reference has no target.
        """
        first: str | None = node.name
        seen: set[tuple[str, str]] = set()
        while (reference := node.value.get("$ref")) is not None:
            name, _, pointer = str(reference).partition("#")
            file = f"{self._directory}/{name}" if name else node.file
            if (file, pointer) in seen:
                raise InputDataError(f"{file}: {reference} is a circle")
            seen.add((file, pointer))
            value: Any = self.read(file).value
            keys = [_unescape(key) for key in pointer.split("/")[1:]]
            for key in keys:
                try:
                    value = value[key]
                except KeyError, TypeError:
                    raise NotFoundError(
                        f"{node.file}: no target for {reference}"
                    ) from None
            first = first or keys[-1]
            node = Node(file, value)
        return Node(node.file, node.value, first)

    def list_operations(self, file: str) -> list[Operation]:
        """Return the operations of one file, in its order."""
        return list(self._iterate_operations(self.read(file)))

    def _iterate_operations(self, document: Node) -> Iterator[Operation]:
        base = _get_base(document)
        for resource, value in (document.value.get("paths") or {}).items():
            item = self.resolve(Node(document.file, value))
            for method in item.value:
                if method.upper() in _METHODS:
                    yield Operation(
                        method.upper(),
                        f"{base}{resource}",
                        resource,
                        Node(item.file, item.value[method]),
                        item,
                    )

    def list_callbacks(
        self, operation: Operation
    ) -> list[tuple[str, Operation]]:
        """Return the notifications that the operation asks for.

        Each has the name of the callback. Its path is an expression for the
        address, such as `{$request.body#/uri}`.
        """
        callbacks = operation.node.value.get("callbacks") or {}
        found = []
        for name, reference in callbacks.items():
            callback = self.resolve(Node(operation.node.file, reference))
            for address, value in callback.value.items():
                item = Node(callback.file, value)
                found += [
                    (
                        name,
                        Operation(
                            method.upper(),
                            address,
                            address,
                            Node(item.file, item.value[method]),
                            item,
                        ),
                    )
                    for method in item.value
                    if method.upper() in _METHODS
                ]
        return found


def _get_base(document: Node) -> str:
    for server in document.list_children("servers"):
        if match := _SERVER.fullmatch(str(server.value.get("url"))):
            return match[1]
    raise InputDataError(f"{document.file} has no name of an API")


def _unescape(key: str) -> str:
    """Return a key of a JSON pointer in a URI."""
    return unquote(key).replace("~1", "/").replace("~0", "~")
