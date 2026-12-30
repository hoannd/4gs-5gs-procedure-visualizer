import copy
import json
from pathlib import Path

import pytest

from psim_core.model.json_schemas import build_json_schemas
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
# ADR-PSIM-051 adds the mark of a message about many UEs.
_ADAPTER_PARTS = SAD_SCHEMAS["protocol-adapter-1.json"]["$defs"]
_ADAPTER_PARTS["typed"]["properties"]["multi_ue"] = {"type": "boolean"}
# ADR-PSIM-052 adds the reason why nobody can read a message.
_RECORD = SAD_SCHEMAS["message-record-1.json"]
_RECORD["properties"]["cipher_reason"] = {
    "enum": [
        "nas_no_key",
        "nas_no_context",
        "nas_fragmented",
        "nas_partly_ciphered",
    ]
}
# ADR-PSIM-056 adds when a TLS connection has data, and on which interface.
for _report in ("decipher_report", "decode_report"):
    _records = SAD_SCHEMAS["run-records-1.json"]["$defs"][_report]
    _records["properties"]["tls"]["items"]["properties"] |= {
        "interface": {"type": "string"},
        "activity": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["first_ts", "last_ts", "frames"],
                "additionalProperties": False,
                "properties": {
                    "first_ts": {"$ref": "#/$defs/count"},
                    "last_ts": {"$ref": "#/$defs/count"},
                    "frames": {"$ref": "#/$defs/count"},
                },
            },
        },
    }
# Z.2.12 of the SAD names these files, but does not repeat their text.
NEW_SCHEMAS = {"built-content-1.json", "spec-generation-1.json"}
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
