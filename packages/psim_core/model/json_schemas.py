"""JSON Schema files of `schemas/`, made from the classes of the model.

R0-05 covers the files that the pipeline reads and writes. R0-10a adds the
files that a Content Author writes (Z.2.1, Z.2.6, Z.2.9 and Z.2.10).
"""

import json
from collections.abc import Mapping
from typing import Any, Final

from pydantic import BaseModel
from pydantic.json_schema import (
    GenerateJsonSchema,
    JsonSchemaValue,
    models_json_schema,
)
from pydantic_core import core_schema

from psim_core.model.decode_manifest import DecodeManifest
from psim_core.model.evidence_pack import (
    AnnotationsDocument,
    BindingsDocument,
    EvidenceIndex,
    EvidencePack,
)
from psim_core.model.link_rules import LinkRules
from psim_core.model.message_detail import MessageDetail
from psim_core.model.message_record import MessageRecord
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.run_records import (
    CorrelationRun,
    DecodeReport,
    DetectionRun,
    RunRecord,
)
from psim_core.model.topology_map import TopologyMap

_DIALECT: Final = "https://json-schema.org/draft/2020-12/schema"
_BASE_URL: Final = "https://psim.example/schemas"

_DOCUMENTS: Final[Mapping[str, type[BaseModel]]] = {
    "decode-manifest-1": DecodeManifest,
    "message-record-1": MessageRecord,
    "message-detail-1": MessageDetail,
    "topology-map-1": TopologyMap,
    "protocol-adapter-1": ProtocolAdapter,
    "link-rules-1": LinkRules,
}

# One schema file for several small files. Each has its own name in `$defs`.
_GROUPS: Final[Mapping[str, Mapping[str, type[BaseModel]]]] = {
    "evidence-pack-1": {
        "pack_json": EvidencePack,
        "bindings_json": BindingsDocument,
        "annotations_json": AnnotationsDocument,
        "index_json": EvidenceIndex,
    },
    "run-records-1": {
        "decode_report": DecodeReport,
        "run_json": RunRecord,
        "correlation_json": CorrelationRun,
        "detection_json": DetectionRun,
    },
}


class _ContractJsonSchema(GenerateJsonSchema):
    """Leave out titles of fields and the default `null`."""

    def field_title_should_be_set(self, schema: Any) -> bool:  # noqa: ARG002 - from the base class
        """Return False: the name of the field is enough."""
        return False

    def default_schema(
        self, schema: core_schema.WithDefaultSchema
    ) -> JsonSchemaValue:
        """Return the schema of the value, without a default of `null`."""
        result = super().default_schema(schema)
        if result.get("default", ...) is None:
            del result["default"]
        return result


def build_json_schemas() -> dict[str, dict[str, Any]]:
    """Return each JSON Schema by the name of its file."""
    schemas = {
        name: model.model_json_schema(schema_generator=_ContractJsonSchema)
        for name, model in _DOCUMENTS.items()
    }
    schemas |= {name: _build_group(group) for name, group in _GROUPS.items()}
    return {
        f"{name}.json": {
            "$schema": _DIALECT,
            "$id": f"{_BASE_URL}/{name}.json",
            **schema,
        }
        for name, schema in sorted(schemas.items())
    }


def _build_group(group: Mapping[str, type[BaseModel]]) -> dict[str, Any]:
    _, schema = models_json_schema(
        [(model, "validation") for model in group.values()],
        schema_generator=_ContractJsonSchema,
    )
    # The classes have Python names. The contract has the names of the files.
    text = json.dumps(schema)
    for name, model in group.items():
        text = text.replace(f'"#/$defs/{model.__name__}"', f'"#/$defs/{name}"')
    definitions = json.loads(text)["$defs"]
    names = {model.__name__: name for name, model in group.items()}
    return {
        "$defs": {
            names.get(name, name): definition
            for name, definition in definitions.items()
        }
    }
