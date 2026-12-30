"""Spec Entries from the OpenAPI files of 3GPP (SAD-PSIM-001, D.5.4).

The entry has names, types and presence only. This module does not read a
description, a summary or an example of the file.
"""

import json
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any, Final, Literal

from generation import Generation
from openapi_files import Node, OpenAPIFiles, Operation, normalize_path
from operation_table import find_rule, list_table_errors
from psim_core.model.errors import ConflictError
from psim_core.model.protocol_adapter import (
    NotificationRule,
    ProtocolAdapter,
    ServiceOperation,
)
from psim_core.model.spec_entry import (
    SpecEntry,
    SpecIE,
    SpecIEAttributes,
    SpecSource,
)
from psim_core.model.spec_generation import (
    DifferenceKind,
    OpenAPICatalog,
    OpenAPIService,
    SpecDifference,
)
from spec_store import SpecStore
from word_headings import ClauseIndex, read_clauses

TOOL_REV: Final = "openapi-1"

# Lists of lists that a type can have. A longer chain is a circle.
_LIST_LEVELS: Final = 4
_CONSUMER: Final = "NF Service Consumer"
_JSON: Final = "application/json"
_CHOICES: Final = ("oneOf", "anyOf")
# Parameters in a header are those of HTTP, such as If-None-Match.
_PARAMETER_PLACES: Final = frozenset({"path", "query"})
type Presence = Literal["M", "O", "C"]


@dataclass(slots=True)
class _Shape:
    """The properties of an object, after all combinations of schemas."""

    properties: dict[str, Node] = field(default_factory=dict)
    required: set[str] = field(default_factory=set)
    # Properties that only one form of the object must have.
    conditional: set[str] = field(default_factory=set)
    branches: list[tuple[str, Node]] = field(default_factory=list)

    def add(self, other: _Shape) -> None:
        """Add a schema that applies at the same time."""
        self.properties |= other.properties
        self.required |= other.required
        self.conditional |= other.conditional
        self.branches += other.branches


@dataclass(frozen=True, slots=True)
class _Exchange:
    """A request and its response, with the name from the table."""

    name: str
    operation: Operation
    service: OpenAPIService
    is_notification: bool = False


@dataclass(frozen=True, slots=True)
class _Form:
    """The IEs of one path, with the type of its body and the clause."""

    label: str
    type: str | None
    ies: tuple[SpecIE, ...]
    clause: str | None = None


class _TreeBuilder:
    """Make the IEs of one message from the schemas."""

    def __init__(
        self,
        files: OpenAPIFiles,
        parts: Mapping[str, str],
        clauses: Mapping[str, ClauseIndex],
        depth: int,
    ) -> None:
        self._depth = depth
        self._files = files
        self._parts = parts
        self._clauses = clauses

    def _find_clause(self, node: Node) -> str | None:
        """Return the clause of a type, if its document is in the store."""
        target = self._files.resolve(node)
        index = self._clauses.get(target.file)
        if index is None or target.name is None:
            return None
        clause = index.find(f"Type: {target.name}", "6")
        return None if clause is None else clause.number

    def combine(self, forms: list[_Form]) -> _Form:
        """Return one form. Paths with the same name become branches of it."""
        if len(forms) == 1:
            return forms[0]
        ies = [
            _build_branch("path", form.label, form.type, form.ies)
            for form in forms
        ]
        return _Form("", None, tuple(ies))

    def _create_form(
        self, operation: Operation, body: Node | None, ies: Iterable[SpecIE]
    ) -> _Form:
        label = f"{operation.method} {operation.resource}"
        if body is None:
            return _Form(label, None, tuple(ies))
        kind = self._get_type_name(body)
        return _Form(label, kind, tuple(ies), self._find_clause(body))

    def build_request(self, operation: Operation) -> _Form:
        """Return the parameters, the properties and the binary parts."""
        body = self._files.resolve(operation.node.get_child("requestBody"))
        ies = (
            *self._build_parameters(operation),
            *self._build_content(body, is_required=_is_required(body)),
        )
        return self._create_form(operation, self._get_body(body), ies)

    def build_response(self, operation: Operation) -> _Form:
        """Return the headers and the body of the successful responses."""
        responses = {
            status: self._files.resolve(Node(operation.node.file, value))
            for status, value in operation.node.value["responses"].items()
            if status.startswith("2")
        }
        ies = list(self._build_headers(responses))
        # Two statuses with the same type are one form.
        bodies: dict[str, tuple[str, Node, Node]] = {}
        for status, response in sorted(responses.items()):
            if (schema := self._get_body(response)) is not None:
                name = self._get_type_name(schema)
                bodies.setdefault(name, (status, response, schema))
        if len(bodies) == 1:
            _, response, schema = next(iter(bodies.values()))
            ies += self._build_content(response, is_required=True)
            return self._create_form(operation, schema, ies)
        for name, (status, response, _) in bodies.items():
            content = self._build_content(response, is_required=True)
            ies.append(_build_branch("status", status, name, content))
        return self._create_form(operation, None, ies)

    def _get_body(self, message: Node) -> Node | None:
        """Return the schema of the JSON part, or None without a body."""
        contents = message.get_child("content").value
        if not contents:
            return None
        kind = _JSON if _JSON in contents else next(iter(contents))
        schema = message.get_child("content", kind, "schema")
        if kind.startswith("multipart/"):
            for part in schema.list_children("properties"):
                if part.value.get("format") != "binary":
                    return part
        return schema

    def build_type(self, node: Node) -> tuple[SpecIE, ...]:
        """Return the IEs of a message that is one object."""
        return self._build_properties(node, self._depth + 1)

    def _build_parameters(self, operation: Operation) -> list[SpecIE]:
        # A parameter of the method replaces that of the path.
        found = {}
        for item in (operation.path_item, operation.node):
            for child in item.list_children("parameters"):
                node = self._files.resolve(child)
                place, name = node.value["in"], node.value["name"]
                if place in _PARAMETER_PLACES:
                    found[place, name] = node
        result = []
        for (place, name), node in found.items():
            schema = node.get_child("schema")
            if not schema.value:
                schema = node.get_child("content", _JSON, "schema")
            presence: Presence = "M" if _is_required(node) else "O"
            result.append(
                self._build(name, schema, presence, self._depth, {"in": place})
            )
        return result

    def _build_headers(self, responses: Mapping[str, Node]) -> Iterable[SpecIE]:
        found: dict[str, dict[str, Node]] = defaultdict(dict)
        for status, response in responses.items():
            for name, value in response.get_child("headers").value.items():
                node = self._files.resolve(Node(response.file, value))
                found[name][status] = node
        for name, nodes in found.items():
            statuses = sorted(
                status for status, node in nodes.items() if _is_required(node)
            )
            presence: Presence = "C" if statuses else "O"
            if len(statuses) == len(responses):
                presence = "M"
            condition = (
                f"status {', '.join(statuses)}" if presence == "C" else None
            )
            schema = next(iter(nodes.values())).get_child("schema")
            ie = self._build(
                name, schema, presence, self._depth, {"in": "header"}
            )
            yield ie.model_copy(update={"condition": condition})

    def _build_content(
        self, message: Node, *, is_required: bool
    ) -> tuple[SpecIE, ...]:
        """Return the properties of the JSON part, then each binary part."""
        ies: list[SpecIE] = []
        schema = self._get_body(message)
        if schema is not None:
            properties = self.build_type(schema)
            value = self._files.resolve(schema).value
            if value.get("type") == "array" or not properties:
                # The body is not one object, so it is an IE itself.
                presence: Presence = "M" if is_required else "O"
                extra = {"branch": "body"}
                ies.append(
                    self._build("body", schema, presence, self._depth, extra)
                )
            else:
                ies += properties
        for kind in message.get_child("content").value:
            if kind.startswith("multipart/"):
                ies += self._build_binary_parts(
                    message.get_child("content", kind)
                )
        return tuple(ies)

    def _build_binary_parts(self, content: Node) -> Iterable[SpecIE]:
        """Return an IE for each part that another protocol describes."""
        schema = self._files.resolve(content.get_child("schema"))
        for name, value in schema.get_child("properties").value.items():
            if value.get("format") != "binary":
                continue
            encoding = content.get_child("encoding", name).value
            attributes = {}
            if kind := encoding.get("contentType"):
                attributes["content_type"] = kind
                if target := self._parts.get(kind):
                    attributes["contains"] = target
            required = schema.value.get("required", ())
            presence: Presence = "M" if name in required else "O"
            ie = SpecIE(id=name, name=name, presence=presence, type="binary")
            yield _add_attributes(ie, attributes)

    def _build(
        self,
        name: str,
        schema: Node,
        presence: Presence,
        depth: int,
        extra: Mapping[str, Any] | None = None,
    ) -> SpecIE:
        attributes = dict(extra or {})
        if kind := self._get_json_type(schema):
            attributes["json_type"] = kind
        ie = SpecIE(
            id=name,
            name=name,
            presence=presence,
            type=self._get_type_name(schema),
            ref=self._find_clause(self._get_item(schema)),
            children=self._build_properties(schema, depth),
        )
        return _add_attributes(ie, attributes)

    def _build_properties(self, node: Node, depth: int) -> tuple[SpecIE, ...]:
        """Return the properties of an object, or of the items of a list."""
        if depth == 0:
            return ()
        shape = self._read_shape(self._get_item(node))
        result = []
        for name, schema in shape.properties.items():
            presence: Presence = "O"
            if name in shape.required:
                presence = "M"
            elif name in shape.conditional:
                presence = "C"
            ie = self._build(name, schema, presence, depth - 1)
            if presence == "C":
                ie = ie.model_copy(update={"condition": "required in one form"})
            result.append(ie)
        for keyword, schema in shape.branches:
            children = self._build_properties(schema, depth - 1)
            kind = self._get_type_name(schema)
            result.append(_build_branch(keyword, kind, kind, children))
        return tuple(result)

    def _get_item(self, node: Node) -> Node:
        """Return the type of the items of a list or of a map."""
        for _ in range(_LIST_LEVELS):
            target = self._files.resolve(node)
            value, file = target.value, target.file
            if value.get("type") == "array":
                node = Node(file, value.get("items") or {})
            elif "properties" not in value and isinstance(
                value.get("additionalProperties"), Mapping
            ):
                node = Node(file, value["additionalProperties"])
            else:
                break
        return node

    def _read_shape(self, node: Node) -> _Shape:
        node = self._files.resolve(node)
        shape = _Shape(required=set(node.value.get("required") or ()))
        for name, value in node.get_child("properties").value.items():
            shape.properties[name] = Node(node.file, value)
        for part in node.list_children("allOf"):
            shape.add(self._read_shape(part))
        for keyword in _CHOICES:
            self._add_choice(shape, keyword, node.list_children(keyword))
        shape.conditional -= shape.required
        return shape

    def _add_choice(
        self, shape: _Shape, keyword: str, options: list[Node]
    ) -> None:
        """Add schemas of which one applies.

        A form with a type is a branch. A form without a type only says
        which properties of the object must be there.
        """
        rules = []
        for option in options:
            form = self._read_shape(option)
            has_type = "$ref" in option.value or "type" in option.value
            if form.properties or form.branches or has_type:
                item = self._read_shape(self._get_item(option))
                if item.properties or item.branches:
                    shape.branches.append((keyword, option))
            else:
                rules.append(form)
        if rules:
            always = set.intersection(*(rule.required for rule in rules))
            shape.required |= always
            for rule in rules:
                shape.conditional |= rule.required | rule.conditional

    def _get_type_name(self, node: Node) -> str:
        """Return the name of the type as the entries of R0 have it."""
        value = node.value
        if (reference := value.get("$ref")) is not None:
            return str(reference).rsplit("/", 1)[-1]
        if value.get("type") == "array":
            item = Node(node.file, value.get("items") or {})
            return f"array({self._get_type_name(item)})"
        if "properties" in value:
            return "object"
        extra = value.get("additionalProperties")
        if isinstance(extra, Mapping):
            return f"map({self._get_type_name(Node(node.file, extra))})"
        return self._get_combined_name(node) or str(value.get("type", "any"))

    def _get_combined_name(self, node: Node) -> str | None:
        """Return the types of a combination, or None if there is none."""
        for keyword in ("allOf", *_CHOICES):
            names = {
                self._get_type_name(item): None
                for item in node.list_children(keyword)
                if _has_type(item)
            }
            if names:
                text = ", ".join(names)
                return text if len(names) == 1 else f"{keyword}({text})"
        return None

    def _get_json_type(self, node: Node) -> str | None:
        """Return the JSON type, or None if there is more than one."""
        node = self._files.resolve(node)
        if (kind := node.value.get("type")) is not None:
            return str(kind)
        if "properties" in node.value:
            return "object"
        kinds = {
            self._get_json_type(item)
            for keyword in ("allOf", *_CHOICES)
            for item in node.list_children(keyword)
            if _has_type(item)
        }
        return kinds.pop() if len(kinds) == 1 else None


def _has_type(node: Node) -> bool:
    keys = {"$ref", "type", "properties", "allOf", *_CHOICES}
    return not keys.isdisjoint(node.value)


def _is_required(node: Node) -> bool:
    return node.value.get("required") is True


def _add_attributes(ie: SpecIE, attributes: Mapping[str, Any]) -> SpecIE:
    if not attributes:
        return ie
    return ie.model_copy(update={"attrs": SpecIEAttributes(**attributes)})


def _build_branch(
    keyword: str, name: str, kind: str | None, children: Iterable[SpecIE]
) -> SpecIE:
    """Return an IE that is one form of a message, not a part of the JSON."""
    ie = SpecIE(
        id=name,
        name=name,
        presence="C",
        type=kind,
        condition=f"one form, by {keyword}",
        children=tuple(children),
    )
    return _add_attributes(ie, {"branch": keyword})


class _EntryBuilder:
    """Make the entries of all exchanges."""

    def __init__(
        self,
        catalog: OpenAPICatalog,
        files: OpenAPIFiles,
        store: SpecStore,
        protocol: str,
    ) -> None:
        self._catalog = catalog
        self._files = files
        self._store = store
        self._protocol = protocol
        self._clauses = {
            service.file: read_clauses(store.get_path(service.text))
            for service in catalog.services
            if service.text is not None
        }

    def _create_trees(self, depth: int) -> _TreeBuilder:
        return _TreeBuilder(
            self._files, self._catalog.parts, self._clauses, depth
        )

    def build_exchange(self, exchanges: list[_Exchange]) -> list[SpecEntry]:
        """Return the entries of one name: the request and the response."""
        first = exchanges[0]
        trees = self._create_trees(first.service.depth)
        sender, receiver = _CONSUMER, first.service.producer
        if first.is_notification:
            sender, receiver = receiver, sender
        operations = [item.operation for item in exchanges]
        file = first.service.file
        return [
            self._build_entry(
                first.name,
                f"{first.name} Request",
                file,
                trees.combine([trees.build_request(it) for it in operations]),
                f"{sender} to {receiver}",
            ),
            self._build_entry(
                f"{first.name}.response",
                f"{first.name} Response",
                file,
                trees.combine([trees.build_response(it) for it in operations]),
                f"{receiver} to {sender}",
            ),
        ]

    def build_problem(self) -> SpecEntry:
        """Return the one entry of all responses with an error."""
        problem = self._catalog.problem
        node = Node(
            problem.file, {"$ref": f"#/components/schemas/{problem.type}"}
        )
        ies = self._create_trees(1).build_type(node)
        form = _Form("", None, ies)
        return self._build_entry(
            problem.type, problem.type, problem.file, form, None
        )

    def _build_entry(
        self,
        name: str,
        title: str,
        file: str,
        form: _Form,
        direction: str | None,
    ) -> SpecEntry:
        source = self._store.get_source(file)
        return SpecEntry(
            schema_version=1,
            spec_key=f"{self._protocol}.{name}",
            protocol=self._protocol,
            name=title,
            release=self._store.release,
            direction=direction,
            source=SpecSource(
                doc=source.doc,
                version=source.version,
                clause=form.clause,
                kind="openapi",
                file=file,
            ),
            ies=form.ies,
            generated=self._store.describe_generation(file, TOOL_REV),
        )


class _OperationIndex:
    """Find an operation by its method and path, in the files of the list."""

    def __init__(self, catalog: OpenAPICatalog, files: OpenAPIFiles) -> None:
        self._known = {
            operation.key: (operation, service)
            for service in catalog.services
            for operation in files.list_operations(service.file)
        }

    def find(
        self, method: str, path: str
    ) -> tuple[Operation, OpenAPIService] | None:
        return self._known.get((method, normalize_path(path)))


def _read_table(
    table: Iterable[ServiceOperation],
    index: _OperationIndex,
    protocol: str,
) -> tuple[list[_Exchange], list[SpecDifference]]:
    """Return the operation of each line, and the lines that differ."""
    exchanges = []
    differences = []
    for line in table:
        difference = SpecDifference(
            spec_key=f"{protocol}.{line.operation}",
            ie=f"{line.method} {line.path}",
            kind=DifferenceKind.REMOVED,
        )
        found = index.find(line.method, line.path)
        if found is None:
            differences.append(difference)
            continue
        operation, service = found
        exchanges.append(_Exchange(line.operation, operation, service))
        base = _get_base(line.path)
        if _get_base(operation.path) != base:
            changes = {
                "kind": DifferenceKind.CODE,
                "spec": _get_base(operation.path),
                "reference": base,
            }
            differences.append(difference.model_copy(update=changes))
    return exchanges, differences


def _list_notifications(
    exchanges: Iterable[_Exchange],
    rules: Iterable[NotificationRule],
    files: OpenAPIFiles,
) -> list[_Exchange]:
    """Return each notification that a rule of the adapter names.

    Two operations can ask for the same notification. It is there once.
    """
    rules = tuple(rules)
    found: dict[str, _Exchange] = {}
    for exchange in exchanges:
        for _, callback in files.list_callbacks(exchange.operation):
            rule = find_rule(rules, exchange.name, callback)
            if rule is None:
                continue
            body = callback.node.value.get("requestBody")
            key = json.dumps([rule.operation, callback.path, body])
            found.setdefault(
                key,
                _Exchange(
                    rule.operation,
                    callback,
                    exchange.service,
                    is_notification=True,
                ),
            )
    return list(found.values())


def _get_base(path: str) -> str:
    """Return the name and the version of the API, such as `/name/v1`."""
    return "/".join(path.split("/")[:3])


def generate(
    catalog: OpenAPICatalog, adapter: ProtocolAdapter, store: SpecStore
) -> Generation:
    """Return two entries for each name in the table of the adapter.

    The differences are those between the table and the files.

    Raises:
        PsimError: A file is absent, or the table and the files do not have
            the same operations.
    """
    files = OpenAPIFiles(store)
    errors = list_table_errors(catalog, adapter, files, store)
    if errors:
        raise ConflictError("\n".join(errors))
    exchanges, differences = _read_table(
        adapter.message.operations or (),
        _OperationIndex(catalog, files),
        adapter.adapter,
    )
    if (notifications := adapter.message.notifications) is not None:
        exchanges += _list_notifications(exchanges, notifications.types, files)
    groups: dict[str, list[_Exchange]] = defaultdict(list)
    for exchange in exchanges:
        groups[exchange.name].append(exchange)
    builder = _EntryBuilder(catalog, files, store, adapter.adapter)
    entries = [
        entry
        for group in groups.values()
        for entry in builder.build_exchange(group)
    ]
    return Generation((*entries, builder.build_problem()), tuple(differences))
