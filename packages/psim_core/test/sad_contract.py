"""Read the schemas and the examples of SAD-PSIM-001 from its own text.

The tests compare the model with the approved document, not with a copy.
"""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from ruamel.yaml import YAML

SAD = Path(__file__).resolve().parents[3] / "docs/architecture/SAD-PSIM-001"
_ANNOTATIONS = {"$schema", "$id", "$defs", "title", "description", "default"}


def _list_blocks(part: str, language: str) -> Iterator[str]:
    (path,) = SAD.glob(f"{part}_*.md")
    lines: list[str] | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if lines is None:
            if line == f"```{language}":
                lines = []
        elif line == "```":
            yield "\n".join(lines)
            lines = None
        else:
            lines.append(line)


def _load_yaml(text: str) -> Any:
    # The round trip through JSON gives plain lists and dictionaries.
    return json.loads(json.dumps(YAML(typ="safe").load(text)))


def load_sad_schemas() -> dict[str, dict[str, Any]]:
    """Return each schema of annex Z.2 by the name of its file."""
    schemas = {}
    for block in _list_blocks("Z02", "yaml"):
        document = _load_yaml(block)
        if isinstance(document, dict) and "$id" in document:
            schemas[document["$id"].rsplit("/", maxsplit=1)[1]] = document
    return schemas


def load_json_example(part: str, field: str) -> Any:
    """Return the only JSON example of a part that has this field."""
    examples = [
        document
        for document in map(json.loads, _list_blocks(part, "json"))
        if field in document
    ]
    (example,) = examples
    return example


def load_yaml_example(part: str, field: str) -> Any:
    """Return the only YAML example of a part that has this field.

    For an example that is a list, the first item must have the field.
    """
    (example,) = load_yaml_examples(part, field)
    return example


def load_yaml_examples(part: str, field: str) -> list[Any]:
    """Return all YAML examples of a part that have this field."""
    examples = []
    for document in map(_load_yaml, _list_blocks(part, "yaml")):
        head = document[0] if isinstance(document, list) else document
        if isinstance(head, dict) and field in head:
            examples.append(document)
    return examples


def normalize_schema(schema: Any, root: dict[str, Any]) -> Any:
    """Return a form in which two equal contracts are equal data.

    It follows references, drops texts for people and writes each choice in
    one way. Every other keyword stays, so a lost rule is visible.
    """
    return _normalize(schema, root, ())


def _normalize(schema: Any, root: Any, stack: tuple[str, ...]) -> Any:
    if not isinstance(schema, dict):
        return schema
    if "$ref" in schema:
        name = schema["$ref"].removeprefix("#/$defs/")
        if name in stack:
            return {"recursion": len(stack) - stack.index(name)}
        siblings = {k: v for k, v in schema.items() if k != "$ref"}
        return _normalize(root["$defs"][name] | siblings, root, (*stack, name))

    node = {k: v for k, v in schema.items() if k not in _ANNOTATIONS}
    choices = _split_choices(node)
    if choices is not None:
        branches = [_normalize(choice, root, stack) for choice in choices]
        return {"anyOf": sorted(branches, key=json.dumps)}
    return _normalize_keywords(node, root, stack)


def _split_choices(node: dict[str, Any]) -> list[Any] | None:
    """Return the branches if the node is a choice between types."""
    if isinstance(node.get("type"), list):
        rest = {k: v for k, v in node.items() if k != "type"}
        return [
            {"type": "null"} if name == "null" else rest | {"type": name}
            for name in node["type"]
        ]
    if None in node.get("enum", []):
        values = [value for value in node["enum"] if value is not None]
        return [{"enum": values}, {"type": "null"}]
    for keyword in ("anyOf", "oneOf"):
        siblings = {k: v for k, v in node.items() if k != keyword}
        if keyword in node and siblings in ({}, {"type": "string"}):
            return [siblings | branch for branch in node[keyword]]
    return None


def _normalize_keywords(
    node: dict[str, Any], root: Any, stack: tuple[str, ...]
) -> dict[str, Any]:
    if "enum" in node or "const" in node:
        node.pop("type", None)
    result: dict[str, Any] = {}
    for keyword, value in node.items():
        match keyword:
            case "properties":
                result[keyword] = {
                    name: _normalize(item, root, stack)
                    for name, item in value.items()
                }
            case "items" | "if" | "then":
                result[keyword] = _normalize(value, root, stack)
            case "additionalProperties":
                rest = _normalize(value, root, stack)
                if rest not in (True, {}):
                    result[keyword] = rest
            case "allOf" | "anyOf":
                rules = [
                    _normalize(rule, root, stack)
                    for item in value
                    for rule in _expand_condition(item)
                ]
                result[keyword] = sorted(rules, key=json.dumps)
            case "required" | "enum":
                result[keyword] = sorted(value)
            case _:
                result[keyword] = value
    _drop_covered_properties(result)
    return dict(sorted(result.items()))


def _drop_covered_properties(node: dict[str, Any]) -> None:
    """Drop a property that says the same as `additionalProperties`."""
    rest = node.get("additionalProperties")
    if isinstance(rest, dict) and "properties" in node:
        properties = {
            name: item
            for name, item in node.pop("properties").items()
            if item != rest
        }
        if properties:
            node["properties"] = properties


def _expand_condition(rule: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Write `if kind is one of a, b` as one rule for a and one for b."""
    properties = rule.get("if", {}).get("properties", {})
    for name, condition in properties.items():
        if "enum" in condition:
            for value in condition["enum"]:
                yield rule | {"if": {"properties": {name: {"const": value}}}}
            return
    yield rule


def load_sad_table(part: str, name: str) -> list[dict[str, str]]:
    """Return the rows of a table, each by the titles of its columns."""
    (path,) = SAD.glob(f"{part}_*.md")
    text = path.read_text(encoding="utf-8")
    table = text.split(f"\n**{name} ", maxsplit=1)[1].split("\n\n")[1]
    titles, _, *rows = (
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in table.splitlines()
    )
    return [dict(zip(titles, row, strict=True)) for row in rows]
