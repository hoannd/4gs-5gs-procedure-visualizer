import copy
import json
from pathlib import Path

import pytest

from psim_core.model.json_schemas import build_json_schemas
from psim_core.test.sad_contract import load_sad_schemas, normalize_schema

SCHEMA_DIRECTORY = Path(__file__).resolve().parents[3] / "schemas"
MODEL_SCHEMAS = build_json_schemas()
SAD_SCHEMAS = load_sad_schemas()
ROOTS = [
    pytest.param(name, None, id=name)
    for name, schema in MODEL_SCHEMAS.items()
    if set(schema) != {"$schema", "$id", "$defs"}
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


def test_given_eight_schemas_when_exported_then_ids_match_sad() -> None:
    assert len(MODEL_SCHEMAS) == 8
    for name, schema in MODEL_SCHEMAS.items():
        assert schema["$id"] == SAD_SCHEMAS[name]["$id"]


def test_given_committed_files_when_exported_then_no_difference() -> None:
    committed = {
        path.name: json.loads(path.read_text(encoding="utf-8"))
        for path in SCHEMA_DIRECTORY.glob("*.json")
    }

    assert committed == MODEL_SCHEMAS, "run `make schemas`"
