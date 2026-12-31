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
# ADR-PSIM-083 adds where the parts of a block came from, and what is a text.
_COUNT = {"type": "integer", "minimum": 0}
_detail = SAD_SCHEMAS["message-detail-1.json"]["properties"]
_detail["sources"]["items"]["properties"] |= {
    "fragments": {
        "type": "array",
        "minItems": 1,
        "items": {
            "type": "object",
            "required": ["frame", "offset", "length"],
            "additionalProperties": False,
            "properties": {
                "frame": _COUNT,
                "offset": _COUNT,
                "length": _COUNT,
                "place": {
                    "type": "object",
                    "required": ["source", "offset"],
                    "additionalProperties": False,
                    "properties": {"source": _COUNT, "offset": _COUNT},
                },
            },
        },
    },
    "note": {"type": "string"},
}
_detail["bodies"] = {
    "type": "array",
    "minItems": 1,
    "items": {
        "type": "object",
        "required": ["source", "offset", "length", "format"],
        "additionalProperties": False,
        "properties": {
            "source": _COUNT,
            "offset": _COUNT,
            "length": _COUNT,
            "format": {"enum": ["json"]},
        },
    },
}
# ADR-PSIM-085 adds the version of Wireshark, for the facts about the frame.
_pack = SAD_SCHEMAS["evidence-pack-1.json"]["$defs"]["pack_json"]
_pack["properties"]["wireshark"] = {"type": "string"}
# ADR-PSIM-087 adds what is known about TLS data that nobody can read.
for _report in ("decipher_report", "decode_report"):
    _tls = SAD_SCHEMAS["run-records-1.json"]["$defs"][_report]["properties"]
    _activity = _tls["tls"]["items"]["properties"]["activity"]["items"]
    _activity["properties"] |= {"records": _COUNT, "size": _COUNT}
_bindings = SAD_SCHEMAS["evidence-pack-1.json"]["$defs"]["bindings_json"]
_bindings["properties"]["bindings"]["items"]["properties"] |= {
    "hidden_connections": {
        "type": "array",
        "minItems": 1,
        "items": {
            "type": "object",
            "required": ["client", "server"],
            "additionalProperties": False,
            "properties": {
                "client": {"type": "string"},
                "server": {"type": "string"},
                "server_name": {"type": "string"},
                "version": {"type": "string"},
                "records": _COUNT,
                "size": _COUNT,
            },
        },
    }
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
