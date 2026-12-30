import copy
import json
from pathlib import Path

import pytest

from psim_core.model.json_schemas import build_json_schemas
from psim_core.model.run_records import TLSReason
from psim_core.test.sad_contract import load_sad_schemas, normalize_schema

SCHEMA_DIRECTORY = Path(__file__).resolve().parents[3] / "schemas"
MODEL_SCHEMAS = build_json_schemas()
SAD_SCHEMAS = load_sad_schemas()
# The SAD writes these with keywords that classes do not need, so the text
# differs. test_contract_examples.py compares what they accept.
CONTENT_SCHEMAS = {
    "content-files-1.json",
    "failure-signature-1.json",
    "scenario-variant-1.json",
    "signature-family-1.json",
    "spec-entry-1.json",
}
# ADR-PSIM-035 adds the rule for a lost header. Annex Z.2 gets it with the next
# version of the SAD, and then this goes away.
SAD_SCHEMAS["protocol-adapter-1.json"]["properties"]["message"]["properties"][
    "lost"
] = {
    "type": "object",
    "required": ["field", "value", "body_field"],
    "additionalProperties": False,
    "properties": {
        "field": {"$ref": "#/$defs/field"},
        "value": {"type": "string", "minLength": 1},
        "body_field": {"$ref": "#/$defs/field"},
    },
}
# ADR-PSIM-045 adds the state that a procedure leaves the UE in. Annex Z.2 gets
# it with the next version of the SAD, and then this goes away.
SAD_SCHEMAS["signature-family-1.json"]["properties"]["ue_state_after"] = {
    "type": "array",
    "minItems": 1,
    "items": {"$ref": "#/$defs/ue_state"},
}
SAD_SCHEMAS["signature-family-1.json"]["oneOf"][1]["not"]["anyOf"].append(
    {"required": ["ue_state_after"]}
)
# ADR-PSIM-046 adds the message around a message, and the interface of an
# earlier message. Annex Z.2 gets them with the next version of the SAD.
_SIGNATURE_PARTS = SAD_SCHEMAS["signature-family-1.json"]["$defs"]
_SIGNATURE_PARTS["condition"]["properties"]["inside"] = {
    "type": "array",
    "minItems": 1,
    "items": {"$ref": "#/$defs/msg_type"},
}
_SIGNATURE_PARTS["target"]["oneOf"][1]["properties"]["interface"] = {
    "type": "string"
}
# ADR-PSIM-042 adds the template of an identifier, and a list of sources. Annex
# Z.2 gets them with the next version of the SAD, and then this goes away.
_ID_SOURCE = SAD_SCHEMAS["protocol-adapter-1.json"]["$defs"]["id_source"]
_TEMPLATE_PART = r"([^{}]|\{[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*\})*"
_ID_SOURCE["oneOf"][1]["properties"]["template"] = {
    "type": "string",
    "pattern": rf"^{_TEMPLATE_PART}\{{value\}}{_TEMPLATE_PART}$",
}
# ADR-PSIM-044 adds the form of the field in `with`.
_ID_SOURCE["oneOf"][1]["properties"]["with_form"] = {"enum": ["address_bytes"]}
_ID_SOURCE["oneOf"].append(
    {
        "type": "array",
        "minItems": 1,
        "items": json.loads(json.dumps(_ID_SOURCE["oneOf"][1])),
    }
)
# ADR-PSIM-041 adds the names of notifications and of nested elements. Annex Z.2
# gets them with the next version of the SAD, and then these go away.
_FIELD = {"$ref": "#/$defs/field"}
_METHODS = {"enum": ["GET", "POST", "PUT", "PATCH", "DELETE"]}
_OPERATION = {"type": "string", "pattern": "^[A-Za-z0-9_]+$"}
_PATH_PART = {"type": "string", "pattern": "^/"}
SAD_SCHEMAS["protocol-adapter-1.json"]["properties"]["message"]["properties"][
    "notifications"
] = {
    "type": "object",
    "required": [
        "header",
        "name_field",
        "value_field",
        "authority_field",
        "body_field",
        "types",
    ],
    "additionalProperties": False,
    "properties": {
        "header": {"type": "string", "pattern": "^[a-z0-9-]+$"},
        "name_field": _FIELD,
        "value_field": _FIELD,
        "authority_field": _FIELD,
        "body_field": _FIELD,
        "types": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": [
                    "operation",
                    "method",
                    "after",
                    "uri",
                    "callbacks",
                ],
                "additionalProperties": False,
                "properties": {
                    "operation": _OPERATION,
                    "method": _METHODS,
                    "after": {
                        "type": "array",
                        "minItems": 1,
                        "items": _OPERATION,
                    },
                    "uri": _PATH_PART,
                    "endings": {"type": "array", "items": _PATH_PART},
                    "callbacks": {
                        "type": "array",
                        "minItems": 1,
                        "items": {"type": "string"},
                    },
                    "id": {"type": "string"},
                },
            },
        },
    },
}
SAD_SCHEMAS["protocol-adapter-1.json"]["properties"]["nested"]["items"][
    "properties"
]["elements"] = {
    "type": "object",
    "required": ["field", "pattern", "names"],
    "additionalProperties": False,
    "properties": {
        "field": _FIELD,
        "pattern": {"type": "string", "minLength": 1},
        "names": {
            "type": "object",
            "minProperties": 1,
            "additionalProperties": {"type": "string"},
        },
    },
}
# Z.2.12 of the SAD names the first file, but does not repeat its text.
# ADR-PSIM-028 adds the second one.
NEW_SCHEMAS = {"built-content-1.json", "spec-generation-1.json"}
# ADR-PSIM-036 adds these fields. Section Z.2.7 gets them in the next version
# of the SAD, and that version must empty this table.
# ADR-PSIM-040 adds the field `after` and the kind `assign`.
NEW_LINK_RULE_FIELDS = {"permanent", "roles", "after"}
_link_rule = SAD_SCHEMAS["link-rules-1.json"]["items"]
_link_rule["properties"]["kind"]["enum"].append("assign")
_link_rule["allOf"].append(
    {
        "if": {"properties": {"kind": {"const": "assign"}}},
        "then": {"required": ["on", "id"]},
    }
)
# ADR-PSIM-035 adds the reason of a TLS connection. Annex Z.2 gets it with the
# next version of the SAD, and then this loop goes away.
for _name in ("decipher_report", "decode_report"):
    _report = SAD_SCHEMAS["run-records-1.json"]["$defs"][_name]
    _report["properties"]["tls"]["items"]["properties"]["reason"] = {
        "enum": [reason.value for reason in TLSReason]
    }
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
    actual, expected = copy.deepcopy(MODEL_SCHEMAS[name]), SAD_SCHEMAS[name]
    if name == "link-rules-1.json":
        fields = actual["$defs"]["LinkRule"]["properties"]
        assert fields.keys() >= NEW_LINK_RULE_FIELDS
        for field in NEW_LINK_RULE_FIELDS:
            del fields[field]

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
