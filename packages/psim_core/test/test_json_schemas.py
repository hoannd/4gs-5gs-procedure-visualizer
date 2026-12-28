import copy
import json
from pathlib import Path
from typing import Any

import pytest

from psim_core.model.json_schemas import build_json_schemas
from psim_core.test.sad_contract import load_sad_schemas, normalize_schema

SCHEMA_DIRECTORY = Path(__file__).resolve().parents[3] / "schemas"
MODEL_SCHEMAS = build_json_schemas()
SAD_SCHEMAS = load_sad_schemas()
FIELD = {"$ref": "#/$defs/field"}
TYPED = {"$ref": "#/$defs/typed"}
TEXT = {"type": "string"}
TEXTS = {"type": "array", "items": TEXT}
NAMES = {"type": "object", "additionalProperties": TEXT}
NON_EMPTY_TEXTS = TEXTS | {"minItems": 1}


def _apply_adr_012(schemas: dict[str, dict[str, Any]]) -> None:
    """Add what ADR-PSIM-012 proposes, until the SAD has it."""
    schemas["message-record-1.json"]["properties"] |= {
        "parent_frame": {"type": "integer", "minimum": 1},
        "body_sub": {"type": "integer", "minimum": 0},
    }
    adapter = schemas["protocol-adapter-1.json"]
    definitions, properties = adapter["$defs"], adapter["properties"]
    del properties["json_paths"]
    definitions["typed"]["properties"]["name"] = TEXT
    properties["message"]["properties"] |= {
        "ciphered": TYPED,
        "keyless": TYPED,
        "parts": {
            "type": "object",
            "required": ["field", "start", "body", "last"],
            "additionalProperties": False,
            "properties": {
                "field": FIELD,
                "start": NON_EMPTY_TEXTS,
                "body": NON_EMPTY_TEXTS,
                "last": FIELD,
            },
        },
    }
    definitions["id_source"]["oneOf"][1]["properties"] |= {
        "roles": NAMES,
        "pattern": {"type": "string", "minLength": 1},
        "prefix": TEXT,
        "omit": TEXTS,
        "scope": {
            "oneOf": [
                {"enum": ["sender", "receiver", "server"]},
                {
                    "type": "object",
                    "required": ["node"],
                    "additionalProperties": False,
                    "properties": {
                        "node": {
                            "type": "string",
                            "pattern": "^[a-z][a-z0-9_]*$",
                        }
                    },
                },
            ]
        },
    }
    properties["cause"]["properties"]["names"] = {
        "type": "object",
        "additionalProperties": False,
        "patternProperties": {definitions["field"]["pattern"]: NAMES},
    }
    attribute = properties["attrs"]["additionalProperties"]["oneOf"][1]
    attribute["required"].remove("map")
    attribute["properties"]["pattern"] = {"type": "string", "minLength": 1}


_apply_adr_012(SAD_SCHEMAS)
# The SAD writes these with keywords that classes do not need, so the text
# differs. test_contract_examples.py compares what they accept.
CONTENT_SCHEMAS = {
    "content-files-1.json",
    "failure-signature-1.json",
    "scenario-variant-1.json",
    "signature-family-1.json",
    "spec-entry-1.json",
}
# Z.2.12 of the SAD names this file, but does not repeat its text.
NEW_SCHEMAS = {"built-content-1.json"}
ROOTS = [
    pytest.param(name, None, id=name)
    for name, schema in MODEL_SCHEMAS.items()
    if name not in CONTENT_SCHEMAS | NEW_SCHEMAS
    and set(schema) != {"$schema", "$id", "$defs"}
] + [
    pytest.param(name, definition, id=f"{name}-{definition}")
    for name, definitions in {
        "evidence-pack-1.json": (
            "pack_json",
            "bindings_json",
            "annotations_json",
            "index_json",
        ),
        "run-records-1.json": (
            "decipher_report",
            "decode_report",
            "run_json",
            "correlation_json",
            "detection_json",
        ),
    }.items()
    for definition in definitions
]


@pytest.mark.parametrize(("name", "definition"), ROOTS)
def test_given_sad_contract_when_schema_exported_then_same_rules(
    name: str, definition: str | None
) -> None:
    actual, expected = MODEL_SCHEMAS[name], SAD_SCHEMAS[name]

    if definition is None:
        actual_root, expected_root = actual, expected
    else:
        actual_root = actual["$defs"][definition]
        expected_root = expected["$defs"][definition]

    assert normalize_schema(actual_root, actual) == normalize_schema(
        expected_root, expected
    )


def test_given_lost_rule_when_normalized_then_difference_visible() -> None:
    schema = SAD_SCHEMAS["link-rules-1.json"]
    weaker = copy.deepcopy(schema)
    del weaker["items"]["allOf"][2]

    assert normalize_schema(weaker, weaker) != normalize_schema(schema, schema)


def test_given_all_schemas_when_exported_then_ids_match_sad() -> None:
    assert MODEL_SCHEMAS.keys() - NEW_SCHEMAS == SAD_SCHEMAS.keys()
    for name, schema in SAD_SCHEMAS.items():
        assert MODEL_SCHEMAS[name]["$id"] == schema["$id"]


def test_given_committed_files_when_exported_then_no_difference() -> None:
    committed = {
        path.name: json.loads(path.read_text(encoding="utf-8"))
        for path in SCHEMA_DIRECTORY.glob("*.json")
    }

    assert committed == MODEL_SCHEMAS, "run `make schemas`"
