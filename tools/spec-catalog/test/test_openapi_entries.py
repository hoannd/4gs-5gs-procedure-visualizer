import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

import openapi_entries
from generation import Generation
from openapi_files import OpenAPIFiles, normalize_path
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.spec_entry import SpecIE
from psim_core.model.spec_generation import DifferenceKind, OpenAPICatalog
from psim_core.model.spec_sources import SpecSources
from spec_store import SpecStore

PROSE = "This text belongs to the source file."

API = """
openapi: 3.0.0
info: {title: Sample, description: TEXT}
servers:
  - url: '{apiRoot}/sample/v2'
paths:
  /items/{itemId}:
    parameters:
      - name: itemId
        in: path
        required: true
        description: TEXT
        schema: {type: string}
    put:
      summary: TEXT
      parameters:
        - name: mode
          in: query
          schema: {$ref: 'Common.yaml#/components/schemas/Mode'}
        - {name: If-Match, in: header, schema: {type: string}}
      requestBody:
        required: true
        content:
          application/json:
            schema: {$ref: '#/components/schemas/Item'}
          multipart/related:
            schema:
              type: object
              properties:
                jsonData: {$ref: '#/components/schemas/Item'}
                binaryPart: {type: string, format: binary}
            encoding:
              binaryPart: {contentType: application/sample}
      responses:
        '204': {description: TEXT}
        '201':
          description: TEXT
          headers:
            Location:
              required: true
              description: TEXT
              schema: {type: string}
          content:
            application/json:
              schema: {$ref: '#/components/schemas/Item'}
        '404': {$ref: 'Common.yaml#/components/responses/404'}
      callbacks:
        onChange:
          '{$request.body#/notifyUri}':
            post:
              requestBody:
                content:
                  application/json:
                    schema:
                      type: array
                      items: {$ref: '#/components/schemas/Leaf'}
              responses:
                '204': {description: TEXT}
    delete:
      responses:
        '204': {description: TEXT}
  /things/{itemId}:
    $ref: 'Common.yaml#/paths/~1things~1%7BitemId%7D'
components:
  schemas:
    Item:
      description: TEXT
      type: object
      required: [name]
      properties:
        name: {type: string, description: TEXT}
        notifyUri: {$ref: 'Common.yaml#/components/schemas/Uri'}
        leaves: {type: array, items: {$ref: '#/components/schemas/Leaf'}}
        index:
          type: object
          additionalProperties: {$ref: '#/components/schemas/Leaf'}
        either:
          oneOf:
            - $ref: '#/components/schemas/Leaf'
            - $ref: '#/components/schemas/Other'
        whole:
          allOf:
            - $ref: '#/components/schemas/Leaf'
            - $ref: '#/components/schemas/Other'
        self: {$ref: '#/components/schemas/Item'}
    Leaf:
      type: object
      properties:
        left: {type: integer}
        right: {type: integer}
        both: {type: boolean}
        free: {type: boolean}
      oneOf:
        - required: [left, both]
        - required: [right, both]
    Other:
      type: object
      required: [other]
      properties:
        other: {type: string}
""".replace("TEXT", PROSE)

COMMON = """
paths:
  /things/{itemId}:
    get:
      responses:
        '200':
          content:
            application/json:
              schema: {$ref: '#/components/schemas/Mode'}
components:
  responses:
    '404': {}
  schemas:
    Uri: {type: string}
    Mode:
      anyOf:
        - {type: string, enum: [ONE]}
        - {type: string}
    ProblemDetails:
      type: object
      properties:
        cause: {type: string}
    Round: {$ref: '#/components/schemas/Trip'}
    Trip: {$ref: '#/components/schemas/Round'}
"""

UPDATE = {
    "method": "PUT",
    "path": "/sample/v1/items/{id}",
    "operation": "Sample_Update",
}


@pytest.fixture
def store(tmp_path: Path) -> SpecStore:
    (tmp_path / "openapi").mkdir()
    sources = []
    for name, text in (("Api", API), ("Common", COMMON)):
        path = tmp_path / f"openapi/{name}.yaml"
        path.write_text(text, encoding="utf-8")
        sources.append(
            {
                "doc": "TS 99.001",
                "version": "19.1.0",
                "file": f"openapi/{name}.yaml",
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "fetched_on": "2026-12-29",
            }
        )
    return SpecStore(
        SpecSources.from_document(
            {"schema_version": 1, "baseline_release": 19, "sources": sources}
        ),
        tmp_path,
    )


def _generate(
    store: SpecStore,
    *operations: dict[str, Any],
    notifications: tuple[dict[str, Any], ...] = (),
    **service: object,
) -> Generation:
    catalog = OpenAPICatalog.from_document(
        {
            "schema_version": 1,
            "adapter": "sample",
            "services": [
                {"file": "openapi/Api.yaml", "producer": "SRV"} | service
            ],
            "parts": {"application/sample": "inner.Message"},
            "notifications": notifications,
            "problem": {
                "file": "openapi/Common.yaml",
                "type": "ProblemDetails",
            },
        }
    )
    adapter = ProtocolAdapter.from_document(
        {
            "adapter": "sample",
            "transport": "tcp",
            "detect": "sample",
            "message": {
                "key": ["sample.method", "sample.path", "sample.status"],
                "operations": operations,
            },
            "ids": {},
        }
    )
    return openapi_entries.generate(catalog, adapter, store)


def _map_ies(result: Generation, key: str) -> dict[str, SpecIE]:
    entry = next(item for item in result.entries if item.spec_key == key)
    return {ie.id: ie for ie in entry.ies}


def _get_attributes(ie: SpecIE) -> dict[str, Any]:
    return {} if ie.attrs is None else ie.attrs.model_dump(exclude_unset=True)


def test_given_operation_when_generated_then_two_entries_and_problem(
    store: SpecStore,
) -> None:
    result = _generate(store, UPDATE)

    assert [(item.spec_key, item.direction) for item in result.entries] == [
        ("sample.Sample_Update", "NF Service Consumer to SRV"),
        ("sample.Sample_Update.response", "SRV to NF Service Consumer"),
        ("sample.ProblemDetails", None),
    ]
    source = result.entries[0].source
    assert (source.kind, source.file) == ("openapi", "openapi/Api.yaml")


def test_given_schema_when_generated_then_names_types_and_presence(
    store: SpecStore,
) -> None:
    ies = _map_ies(_generate(store, UPDATE), "sample.Sample_Update")

    assert {name: (ie.presence, ie.type) for name, ie in ies.items()} == {
        "itemId": ("M", "string"),
        "mode": ("O", "Mode"),
        "name": ("M", "string"),
        "notifyUri": ("O", "Uri"),
        "leaves": ("O", "array(Leaf)"),
        "index": ("O", "map(Leaf)"),
        "either": ("O", "oneOf(Leaf, Other)"),
        "whole": ("O", "allOf(Leaf, Other)"),
        "self": ("O", "Item"),
        "binaryPart": ("O", "binary"),
    }
    assert _get_attributes(ies["itemId"]) == {
        "in": "path",
        "json_type": "string",
    }
    assert _get_attributes(ies["mode"])["json_type"] == "string"
    assert _get_attributes(ies["binaryPart"]) == {
        "content_type": "application/sample",
        "contains": "inner.Message",
    }


def test_given_combination_when_generated_then_forms(store: SpecStore) -> None:
    ies = _map_ies(_generate(store, UPDATE), "sample.Sample_Update")

    # `both` is in every form, and `left` in only one of them.
    leaf = {"left": "C", "right": "C", "both": "M", "free": "O"}
    for name in ("leaves", "index"):
        found = {ie.id: ie.presence for ie in ies[name].children}
        assert found == leaf
    whole = {ie.id: ie.presence for ie in ies["whole"].children}
    assert whole == leaf | {"other": "M"}
    branches = ies["either"].children
    assert [(ie.id, ie.presence) for ie in branches] == [
        ("Leaf", "C"),
        ("Other", "C"),
    ]
    assert _get_attributes(branches[0]) == {"branch": "oneOf"}


@pytest.mark.parametrize("depth", [0, 1, 3])
def test_given_circle_when_generated_then_depth_stops_it(
    store: SpecStore, depth: int
) -> None:
    result = _generate(store, UPDATE, depth=depth)

    ie = _map_ies(result, "sample.Sample_Update")["self"]
    levels = 0
    while ie.children:
        levels += 1
        ie = next(child for child in ie.children if child.id == "self")
    assert levels == depth


def test_given_two_statuses_when_generated_then_header_has_condition(
    store: SpecStore,
) -> None:
    result = _generate(store, UPDATE)

    ies = _map_ies(result, "sample.Sample_Update.response")
    location = ies["Location"]
    assert (location.presence, location.condition) == ("C", "status 201")
    assert ies["name"].presence == "M"


def test_given_two_paths_with_one_name_when_generated_then_branches(
    store: SpecStore,
) -> None:
    get = {
        "method": "GET",
        "path": "/sample/v2/things/{id}",
        "operation": "Sample_Update",
    }

    result = _generate(store, UPDATE, get)

    ies = _map_ies(result, "sample.Sample_Update.response")
    assert list(ies) == ["PUT /items/{itemId}", "GET /things/{itemId}"]
    branch = ies["GET /things/{itemId}"]
    assert (branch.presence, branch.type) == ("C", "Mode")
    # The body is not an object, so it is an IE.
    assert [ie.id for ie in branch.children] == ["body"]


def test_given_notification_when_generated_then_from_callback(
    store: SpecStore,
) -> None:
    notify = {"operation": "Sample_Notify", "callback": "onChange"}
    notify |= {"method": "PUT", "path": "/sample/v2/items/{itemId}"}

    result = _generate(store, UPDATE, notifications=(notify,))

    entry = next(
        item
        for item in result.entries
        if item.spec_key == "sample.Sample_Notify"
    )
    assert entry.direction == "SRV to NF Service Consumer"
    assert [(ie.id, ie.type) for ie in entry.ies] == [("body", "array(Leaf)")]


def test_given_table_when_generated_then_differences(store: SpecStore) -> None:
    notify = {"operation": "Sample_Notify", "callback": "onChange"}
    notify |= {"method": "PUT", "path": "/sample/v2/items/{itemId}"}
    line = {"method": "POST", "path": "/own", "operation": "Sample_Notify"}

    without = _generate(store, UPDATE, notifications=(notify,))
    with_line = _generate(store, UPDATE, line, notifications=(notify,))

    version, added = without.differences
    assert (version.kind, version.spec, version.reference) == (
        DifferenceKind.CODE,
        "/sample/v2",
        "/sample/v1",
    )
    assert added.kind is DifferenceKind.ADDED
    assert [(item.ie, item.kind) for item in with_line.differences[1:]] == [
        ("POST /own", DifferenceKind.REMOVED)
    ]


def test_given_unknown_path_when_generated_then_error(
    store: SpecStore,
) -> None:
    line = UPDATE | {"path": "/sample/v2/other"}

    with pytest.raises(NotFoundError, match="/sample/v2/other"):
        _generate(store, line)


def test_given_descriptions_when_generated_then_not_in_entries(
    store: SpecStore,
) -> None:
    result = _generate(store, UPDATE)

    for entry in result.entries:
        assert PROSE not in json.dumps(entry.model_dump(mode="json"))


def test_given_file_when_listed_then_each_method_of_each_path(
    store: SpecStore,
) -> None:
    operations = OpenAPIFiles(store).list_operations("openapi/Api.yaml")

    assert [(item.method, item.path) for item in operations] == [
        ("PUT", "/sample/v2/items/{itemId}"),
        ("DELETE", "/sample/v2/items/{itemId}"),
        ("GET", "/sample/v2/things/{itemId}"),
    ]


@pytest.mark.parametrize(
    ("name", "error"), [("Round", InputDataError), ("Absent", NotFoundError)]
)
def test_given_bad_reference_when_resolved_then_error(
    store: SpecStore, name: str, error: type[Exception]
) -> None:
    files = OpenAPIFiles(store)
    document = files.read("openapi/Common.yaml")
    node = document.get_child("components")
    reference = {"$ref": f"#/components/schemas/{name}"}

    with pytest.raises(error):
        files.resolve(type(node)(node.file, reference))


def test_given_path_when_normalized_then_no_version_and_no_names() -> None:
    assert normalize_path("/sample/v12/a/{one}/b") == "/sample/a/{}/b"
