"""Run the examples of SAD-PSIM-001 on the model and on the JSON Schema.

Tables Z2-4 and Z2-8 of the SAD list the examples. The rows on scenarios,
signatures and other content files belong to R0-10a.
"""

import copy
import json
from collections.abc import Callable, Iterator
from datetime import datetime
from typing import Any, NamedTuple

import jsonschema
import pytest
from pydantic import BaseModel, ValidationError

from psim_core.model import (
    AnnotationsDocument,
    BindingsDocument,
    CorrelationRun,
    DecodeManifest,
    DecodeReport,
    DetectionRun,
    EvidenceIndex,
    EvidencePack,
    LinkRules,
    MessageDetail,
    MessageRecord,
    ProtocolAdapter,
    RunRecord,
    TopologyMap,
)
from psim_core.model.json_schemas import build_json_schemas
from psim_core.test.sad_contract import (
    load_json_example,
    load_sad_schemas,
    load_yaml_example,
)

type Change = Callable[[Any], object]

HASH = "a" * 64
COUNTS = {"BOUND": 2, "BOUND_MULTI": 0, "CIPHERED": 0, "NO_PACKET": 1}
# The SAD names these files in its tables but does not print them.
PACK = {
    "schema_version": 1,
    "pack_id": "ep-3f9a0c11d2e7-1",
    "variant": "4g/3a",
    "instance_id": "pi-4321f0659171-3",
    "outcome": "success::normal",
    "content_rev": "c0ffee1",
    "manifest_id": "mf-dffc48baa107",
    "trace_id12": "3f9a0c11d2e7",
    "trace_class": "lab",
    "privacy_profile": "pseudonymized",
    "status": "published",
    "supersedes": None,
    "prepared_by": "custodian01",
    "approved_by": "reviewer02",
    "approved_at": "2026-12-01T08:00:00Z",
    "counts": COUNTS,
    "files": [{"path": "bindings.json", "sha256": HASH}],
}
ANNOTATIONS = {
    "schema_version": 1,
    "pack_id": "ep-3f9a0c11d2e7-1",
    "annotations": [
        {
            "target": "step:4g/3a/main/s2",
            "origin": "human",
            "author": "custodian01",
            "text": "A note",
        },
        {
            "target": "message:1532.0",
            "origin": "ai_draft",
            "author": "model",
            "accepted_by": "reviewer02",
            "text": "A checked draft",
        },
    ],
}
INDEX = {
    "schema_version": 1,
    "version": 3,
    "variants": {
        "4g/3a": {
            "default": "ep-3f9a0c11d2e7-1",
            "packs": [
                {
                    "pack_id": "ep-3f9a0c11d2e7-1",
                    "outcome": "success::normal",
                    "privacy_profile": "pseudonymized",
                    "content_rev": "c0ffee1",
                    "status": "published",
                    "label": "Normal",
                    "counts": COUNTS,
                }
            ],
        },
        "4g/1a": {"default": None, "packs": []},
    },
}
RUN = {
    "schema_version": 1,
    "manifest_id": "mf-dffc48baa107",
    "created_at": "2026-12-01T08:00:00.5+07:00",
    "image": f"psim-worker@sha256:{HASH}",
    "stage_seconds": {"index": 12.5},
}


class Example(NamedTuple):
    """A valid document, its class and its schema."""

    model: type[BaseModel]
    schema: str
    definition: str | None
    document: Any


EXAMPLES = {
    "manifest": Example(
        DecodeManifest,
        "decode-manifest-1.json",
        None,
        load_json_example("C01", "inputs"),
    ),
    "record": Example(
        MessageRecord,
        "message-record-1.json",
        None,
        load_json_example("Z02", "sub"),
    ),
    "pack": Example(EvidencePack, "evidence-pack-1.json", "pack_json", PACK),
    "bindings": Example(
        BindingsDocument,
        "evidence-pack-1.json",
        "bindings_json",
        load_json_example("Z02", "bindings"),
    ),
    "annotations": Example(
        AnnotationsDocument,
        "evidence-pack-1.json",
        "annotations_json",
        ANNOTATIONS,
    ),
    "index": Example(
        EvidenceIndex, "evidence-pack-1.json", "index_json", INDEX
    ),
    "detail": Example(
        MessageDetail,
        "message-detail-1.json",
        None,
        load_json_example("Z02", "tree"),
    ),
    "topology": Example(
        TopologyMap,
        "topology-map-1.json",
        None,
        load_yaml_example("C01", "nodes"),
    ),
    "adapter": Example(
        ProtocolAdapter,
        "protocol-adapter-1.json",
        None,
        load_yaml_example("C05", "adapter"),
    ),
    "link_rules": Example(
        LinkRules,
        "link-rules-1.json",
        None,
        load_yaml_example("C06", "rule"),
    ),
    "decode_report": Example(
        DecodeReport,
        "run-records-1.json",
        "decode_report",
        load_json_example("C01", "nas"),
    ),
    "run": Example(RunRecord, "run-records-1.json", "run_json", RUN),
    "correlation": Example(
        CorrelationRun,
        "run-records-1.json",
        "correlation_json",
        load_json_example("Z02", "correlation_rev"),
    ),
    "detection": Example(
        DetectionRun,
        "run-records-1.json",
        "detection_json",
        load_json_example("Z02", "detection_rev"),
    ),
}

FORMATS = jsonschema.FormatChecker(())


@FORMATS.checks("date-time", raises=ValueError)
def _is_date_time(value: object) -> bool:
    if not isinstance(value, str):
        return True
    return datetime.fromisoformat(value).tzinfo is not None


def _make_validator(
    schema: dict[str, Any], definition: str | None
) -> jsonschema.Draft202012Validator:
    if definition is not None:
        schema = schema | {"$ref": f"#/$defs/{definition}"}
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema, format_checker=FORMATS)


MODEL_SCHEMAS = build_json_schemas()
SAD_SCHEMAS = load_sad_schemas()
VALIDATORS = {
    name: (
        _make_validator(MODEL_SCHEMAS[example.schema], example.definition),
        _make_validator(SAD_SCHEMAS[example.schema], example.definition),
    )
    for name, example in EXAMPLES.items()
}


def _model_accepts(model: type[BaseModel], document: Any) -> bool:
    """Ask the model, but accept what a JSON Schema cannot express."""
    try:
        model.model_validate_json(json.dumps(document))
    except ValidationError as err:
        kinds = {error["type"] for error in err.errors()}
        if "base64" in kinds:
            # A tuple does not count an item that has an error.
            kinds.discard("too_short")
        # A value error means a number that has no canonical JSON.
        return kinds <= {"content_id", "base64", "value_error"}
    return True


@pytest.mark.parametrize("name", EXAMPLES)
def test_given_valid_example_when_checked_then_accepted(name: str) -> None:
    example = EXAMPLES[name]
    exported, contract = VALIDATORS[name]

    exported.validate(example.document)
    contract.validate(example.document)
    example.model.model_validate_json(json.dumps(example.document))


@pytest.mark.parametrize("name", EXAMPLES)
def test_given_valid_example_when_written_then_file_is_valid(
    name: str,
) -> None:
    example = EXAMPLES[name]

    model = example.model.model_validate_json(json.dumps(example.document))
    written = model.model_dump(mode="json")

    VALIDATORS[name][1].validate(written)
    assert example.model.model_validate(model) == model
    assert example.model.model_validate_json(json.dumps(written)) == model


@pytest.mark.parametrize(
    ("name", "change"),
    [
        pytest.param(
            "bindings",
            lambda d: d["bindings"][2]["message_keys"].append("1540.0"),
            id="z2_4_row_09_no_packet_with_message",
        ),
        pytest.param(
            "bindings",
            lambda d: d["bindings"][0]["message_keys"].clear(),
            id="z2_4_row_10_bound_without_message",
        ),
        pytest.param(
            "annotations",
            lambda d: d["annotations"][1].pop("accepted_by"),
            id="z2_4_row_12_draft_without_acceptance",
        ),
        pytest.param(
            "manifest",
            lambda d: d.update(created_at="2026-12-01T00:00:00Z"),
            id="z2_4_row_16_manifest_with_time",
        ),
        pytest.param(
            "manifest",
            lambda d: d["inputs"]["keys"][0].update(value="00"),
            id="z2_4_row_17_manifest_with_key_value",
        ),
        pytest.param(
            "pack",
            lambda d: d.update(instance_id="pi-42"),
            id="z2_4_row_18_old_instance_id",
        ),
        pytest.param(
            "topology",
            lambda d: d["nodes"][0].update(
                address=d["nodes"][0].pop("addresses")
            ),
            id="z2_8_row_02_address_misspelled",
        ),
        pytest.param(
            "adapter",
            lambda d: d["message"]["types"]["12,0"].update(kind="answer"),
            id="z2_8_row_04_unknown_kind",
        ),
        pytest.param(
            "link_rules",
            lambda d: d.append(
                {
                    "rule": "by-time",
                    "kind": "adjacent",
                    "adapters": ["a"],
                    "within": "2s",
                    "strength": "strong",
                }
            ),
            id="z2_8_row_06_strong_link_by_time",
        ),
        pytest.param(
            "correlation",
            lambda d: d["inputs"].update(contexts=3),
            id="z2_8_row_11_count_in_inputs",
        ),
        pytest.param(
            "bindings",
            lambda d: d["bindings"][0].update(state="BOUND_MULTI"),
            id="bound_multi_with_one_message",
        ),
        pytest.param(
            "bindings",
            lambda d: d["bindings"][0].update(state="CIPHERED"),
            id="ciphered_with_method_anchor",
        ),
        pytest.param(
            "bindings",
            lambda d: d["bindings"][2].pop("reason"),
            id="no_packet_without_reason",
        ),
        pytest.param(
            "adapter",
            lambda d: d["message"].pop("types"),
            id="adapter_without_message_names",
        ),
        pytest.param(
            "link_rules",
            lambda d: d[1].pop("expire"),
            id="expire_rule_without_identifiers",
        ),
    ],
)
def test_given_wrong_example_when_checked_then_refused(
    name: str, change: Change
) -> None:
    example = EXAMPLES[name]
    document = copy.deepcopy(example.document)
    change(document)

    assert [validator.is_valid(document) for validator in VALIDATORS[name]] == [
        False,
        False,
    ]
    assert not _model_accepts(example.model, document)


WRONG_VALUES: tuple[Any, ...] = (
    None,
    "x",
    "",
    -1,
    0,
    1.5,
    True,
    [],
    {},
    [None],
    {"x": 1},
)


def _list_changed_documents(document: Any) -> Iterator[tuple[str, Any]]:
    """Change one place at a time: drop, replace, add and repeat."""
    for path in _list_paths(document):
        name = "/".join(map(str, path))
        for value in WRONG_VALUES:
            yield f"{name} = {value!r}", _change_at(document, path, value)
        yield f"{name} dropped", _change_at(document, path, ...)
        parent = _get_at(document, path)
        if isinstance(parent, dict):
            more: Any = parent | {"unknown": 1}
            yield f"{name} extended", _change_at(document, path, more)
        if isinstance(parent, list) and parent:
            more = [*parent, parent[0]]
            yield f"{name} repeated", _change_at(document, path, more)


def _list_paths(value: Any) -> Iterator[tuple[str | int, ...]]:
    items: list[tuple[str | int, Any]] = []
    if isinstance(value, dict):
        items = list(value.items())
    elif isinstance(value, list):
        items = list(enumerate(value))
    for key, item in items:
        yield (key,)
        yield from ((key, *path) for path in _list_paths(item))


def _get_at(document: Any, path: tuple[str | int, ...]) -> Any:
    for key in path:
        document = document[key]
    return document


def _change_at(document: Any, path: tuple[str | int, ...], value: Any) -> Any:
    changed = copy.deepcopy(document)
    parent = _get_at(changed, path[:-1])
    if value is ...:
        del parent[path[-1]]
    else:
        parent[path[-1]] = value
    return changed


@pytest.mark.parametrize("name", EXAMPLES)
def test_given_changed_example_when_checked_then_model_agrees_with_schema(
    name: str,
) -> None:
    model = EXAMPLES[name].model
    exported, _ = VALIDATORS[name]

    differences = [
        change
        for change, document in _list_changed_documents(EXAMPLES[name].document)
        if exported.is_valid(document) != _model_accepts(model, document)
    ]

    assert differences == []
