"""Find the Probe report that belongs to the inputs of a manifest."""

from psim_core.model import DecodeInputs
from psim_core.model.artifact_paths import get_probe_report_path
from psim_core.model.errors import NotFoundError
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import ProbeReport
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts


def retrieve_probe_report(
    artifacts: ForStoringArtifacts, inputs: DecodeInputs, rules_rev: str
) -> ProbeReport:
    """Return the report of S2 for the same trace, keys and versions.

    Raises:
        NotFoundError: S2 did not run with these inputs.
    """
    probe_inputs = ProbeInputs.from_decode_inputs(inputs, rules_rev)
    path = get_probe_report_path(inputs.trace_id, probe_inputs.compute_key())
    if not artifacts.exists(path):
        raise NotFoundError(
            "the trace has no Probe report for these inputs, "
            "run `psim probe` first, with the same keys"
        )
    return ProbeReport.from_json(artifacts.retrieve(path))
