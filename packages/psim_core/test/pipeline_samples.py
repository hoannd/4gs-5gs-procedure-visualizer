"""Inputs of S3 without keys, for the tests of the pipeline."""

from psim_core.model import DecodeManifest, MessageRecord, TopologyMap
from psim_core.test.catalog_samples import MANIFEST
from psim_core.test.sad_contract import load_json_example, load_yaml_example

TOPOLOGY = TopologyMap.from_document(load_yaml_example("C01", "nodes"))
INPUTS = MANIFEST.inputs.model_copy(update={"keys": ()})
PLAIN_MANIFEST = DecodeManifest.from_inputs(INPUTS)


def build_records() -> list[MessageRecord]:
    """Build three messages, one of them damaged."""
    document = load_json_example("Z02", "sub")
    return [
        MessageRecord.from_document(document | changes)
        for changes in (
            {"frame": 1532, "sub": 0},
            {"frame": 1532, "sub": 1, "flags": ["malformed"]},
            {"frame": 1540, "sub": 0},
        )
    ]
