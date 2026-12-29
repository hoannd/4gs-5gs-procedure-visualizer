"""Fill the block `inputs` of a Decode Manifest."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from psim_core.decoding.probe_reports import retrieve_probe_report
from psim_core.model import DecodeInputs, TopologyMap
from psim_core.model.decode_manifest import (
    DECODING_ENGINE_REV,
    DecodeTools,
    DissectionProfile,
    NASDecipherVersion,
    WiresharkVersion,
)
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.run_records import TLSState
from psim_core.model.trace_reports import ProbeReport
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

# Without a NAS key, S3 does not run the tool, so its version has no effect.
_NO_NAS_DECIPHER: Final = NASDecipherVersion(
    version="none", pycrate="none", cryptomobile="none"
)


@dataclass(frozen=True, slots=True)
class ManifestSetup:
    """The part of the inputs that comes from the installation."""

    wireshark: WiresharkVersion
    profile: DissectionProfile
    user_plane_filter: str
    adapter_rev: str
    # A rule for each port to which the profile gives a protocol. The rule
    # lets the decoder look at the bytes instead.
    free_port_rules: Mapping[int, str]


class BuildDecodeInputsUseCase:
    """Join the trace, its Topology Map and the installation."""

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        rules: ProbeRules,
        setup: ManifestSetup,
    ) -> None:
        """Take the stores, the Probe rules and the installed versions."""
        self._entries = entries
        self._artifacts = artifacts
        self._rules = rules
        self._setup = setup

    def execute(
        self, topology: TopologyMap, key_ids: Sequence[str] = ()
    ) -> DecodeInputs:
        """Return the inputs for the trace of the Topology Map.

        Raises:
            NotFoundError: The catalog does not have the trace or a key, or
                the trace has no Probe report for these keys.
        """
        trace = self._entries.retrieve_trace(topology.trace)
        inputs = DecodeInputs(
            trace_id=trace.trace_id,
            trace_class=trace.trace_class,
            tools=DecodeTools(
                wireshark=self._setup.wireshark,
                nas_decipher=_NO_NAS_DECIPHER,
                engine_rev=DECODING_ENGINE_REV,
            ),
            profile=self._setup.profile,
            user_plane_filter=self._setup.user_plane_filter,
            keys=tuple(
                self._entries.retrieve_key_reference(key_id)
                for key_id in sorted(set(key_ids))
            ),
            nas_declared=(),
            adapter_rev=self._setup.adapter_rev,
            topology_rev=topology.compute_rev(),
        )
        # The profile has no effect on S2, so the report fits already.
        report = retrieve_probe_report(
            self._artifacts, inputs, self._rules.compute_rev()
        )
        return inputs.model_copy(update={"profile": self._fit_profile(report)})

    def _fit_profile(self, report: ProbeReport) -> DissectionProfile:
        """Let the decoder see TLS on a port of the profile."""
        profile = self._setup.profile
        ports = {
            int(item.server.rpartition(":")[2])
            for item in report.tls
            if item.state is not TLSState.CLEARTEXT
        }
        new = {
            rule
            for port, rule in self._setup.free_port_rules.items()
            # A rule that a person declared for the port stays.
            if port in ports
            and not any(
                known.startswith(f"{rule.partition(',')[0]},")
                for known in profile.decode_as
            )
        }
        return profile.model_copy(
            update={"decode_as": tuple(sorted({*profile.decode_as, *new}))}
        )
