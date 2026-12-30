"""Inputs of S3 without keys, for the tests of the pipeline."""

from psim_core.model import DecodeManifest, MessageRecord, TopologyMap
from psim_core.model.artifact_paths import get_probe_report_path
from psim_core.model.decode_manifest import DECODING_ENGINE_REV
from psim_core.model.nas_notes import NASNotes
from psim_core.model.run_records import (
    AlgorithmSource,
    NASContextReport,
    RadioSystem,
    TLSConnectionReport,
    TLSState,
)
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import ProbeReport
from psim_core.test.catalog_samples import MANIFEST
from psim_core.test.probe_samples import RULES
from psim_core.test.sad_contract import load_json_example, load_yaml_example

TOPOLOGY = TopologyMap.from_document(load_yaml_example("C01", "nodes"))
# The example of the SAD has a key, and the first version of the engine.
INPUTS = MANIFEST.inputs.model_copy(
    update={
        "keys": (),
        "tools": MANIFEST.inputs.tools.model_copy(
            update={"engine_rev": DECODING_ENGINE_REV}
        ),
    }
)
PLAIN_MANIFEST = DecodeManifest.from_inputs(INPUTS)
RULES_REV = RULES.compute_rev()
PROBE_INPUTS = ProbeInputs.from_decode_inputs(INPUTS, RULES_REV)
PROBE_PATH = get_probe_report_path(INPUTS.trace_id, PROBE_INPUTS.compute_key())
PROBE_REPORT = ProbeReport(
    schema_version=1,
    inputs=PROBE_INPUTS,
    protocols=(),
    unknown_ports=(),
    nas=(
        NASContextReport(
            context="nas-0001",
            ue_ref="link:1/1",
            rat=RadioSystem.EPS,
            ciphering="EEA2",
            integrity="EIA2",
            source=AlgorithmSource.SMC,
            first_frame=3,
            last_frame=9,
            deciphered=0,
            ciphered=4,
        ),
    ),
    nas_without_context=0,
    tls=(
        TLSConnectionReport(
            stream=0,
            client="192.0.2.1:40000",
            server="192.0.2.2:80",
            state=TLSState.CLEARTEXT,
        ),
    ),
)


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


NAS_NOTES = NASNotes(
    schema_version=1, manifest_id=PLAIN_MANIFEST.manifest_id, notes=()
)
