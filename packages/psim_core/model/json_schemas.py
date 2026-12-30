"""JSON Schema files of `schemas/`, made from the classes of the model."""

import json
from collections.abc import Mapping
from typing import Any, Final

from pydantic import BaseModel
from pydantic.json_schema import (
    GenerateJsonSchema,
    JsonSchemaMode,
    JsonSchemaValue,
    models_json_schema,
)
from pydantic_core import core_schema

from psim_core.model.content_files import (
    InterfaceRules,
    LifelinesFile,
    PackManifest,
    StatesFile,
    StoryFile,
    TopologyFile,
    VerificationFile,
)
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
from psim_core.model.nas_notes import NASNotes
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.publication import CurrentPublication
from psim_core.model.run_records import (
    CorrelationRun,
    DecipherReport,
    DecodeReport,
    DetectionRun,
    RunRecord,
)
from psim_core.model.scenario import (
    BuiltVariant,
    ScenarioIndex,
    ScenarioVariant,
)
from psim_core.model.signature import FailureSignatureFile, SignatureFile
from psim_core.model.spec_entry import SpecEntry, SpecIndex
from psim_core.model.spec_generation import (
    ASN1Catalog,
    AVPCatalog,
    Layer3Catalog,
    OpenAPICatalog,
    SpecDifferences,
    TLVCatalog,
)
from psim_core.model.spec_override import SpecOverride
from psim_core.model.spec_sources import SpecSources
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
    "scenario-variant-1": ScenarioVariant,
    "spec-entry-1": SpecEntry,
    "signature-family-1": SignatureFile,
    "failure-signature-1": FailureSignatureFile,
    "spec-sources-1": SpecSources,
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
        "decipher_report": DecipherReport,
        "decode_report": DecodeReport,
        "nas_notes": NASNotes,
        "run_json": RunRecord,
        "correlation_json": CorrelationRun,
        "detection_json": DetectionRun,
    },
    "spec-generation-1": {
        "asn1_yaml": ASN1Catalog,
        "avp_yaml": AVPCatalog,
        "layer3_yaml": Layer3Catalog,
        "tlv_yaml": TLVCatalog,
        "openapi_yaml": OpenAPICatalog,
        "differences_yaml": SpecDifferences,
        "override_yaml": SpecOverride,
    },
    "content-files-1": {
        "lifelines_yaml": LifelinesFile,
        "topology_yaml": TopologyFile,
        "story_yaml": StoryFile,
        "states_yaml": StatesFile,
        "verification_yaml": VerificationFile,
        "pack_yaml": PackManifest,
        "interfaces_yaml": InterfaceRules,
    },
}

# The build writes these files, so the schema describes the written form.
_BUILT_GROUPS: Final[Mapping[str, Mapping[str, type[BaseModel]]]] = {
    "built-content-1": {
        "variant_json": BuiltVariant,
        "scenario_index_json": ScenarioIndex,
        "spec_index_json": SpecIndex,
        "current_json": CurrentPublication,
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

    def dict_schema(self, schema: core_schema.DictSchema) -> JsonSchemaValue:
        """Refuse a key that breaks the pattern of the keys."""
        result = super().dict_schema(schema)
        if "patternProperties" in result:
            result["additionalProperties"] = False
        return result


def build_json_schemas() -> dict[str, dict[str, Any]]:
    """Return each JSON Schema by the name of its file."""
    schemas = {
        name: model.model_json_schema(schema_generator=_ContractJsonSchema)
        for name, model in _DOCUMENTS.items()
    }
    schemas |= {
        name: _build_group(group, "validation")
        for name, group in _GROUPS.items()
    }
    schemas |= {
        name: _build_group(group, "serialization")
        for name, group in _BUILT_GROUPS.items()
    }
    return {
        f"{name}.json": {
            "$schema": _DIALECT,
            "$id": f"{_BASE_URL}/{name}.json",
            **schema,
        }
        for name, schema in sorted(schemas.items())
    }


def _build_group(
    group: Mapping[str, type[BaseModel]], mode: JsonSchemaMode
) -> dict[str, Any]:
    _, schema = models_json_schema(
        [(model, mode) for model in group.values()],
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
