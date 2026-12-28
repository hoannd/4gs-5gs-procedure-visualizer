"""Fill the block `inputs` of a Decode Manifest for a trace without keys."""

from dataclasses import dataclass
from typing import Final

from psim_core.model import DecodeInputs, TopologyMap
from psim_core.model.decode_manifest import (
    DECODING_ENGINE_REV,
    DecodeTools,
    DissectionProfile,
    NASDecipherVersion,
    WiresharkVersion,
)
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

# Without a key, S3 does not run the tool, so no version of it has an effect.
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


class BuildDecodeInputsUseCase:
    """Join the trace, its Topology Map and the installation."""

    def __init__(
        self, entries: ForStoringCatalogEntries, setup: ManifestSetup
    ) -> None:
        """Take the catalog and the versions of the installation."""
        self._entries = entries
        self._setup = setup

    def execute(self, topology: TopologyMap) -> DecodeInputs:
        """Return the inputs for the trace of the Topology Map.

        Raises:
            NotFoundError: The catalog does not have the trace.
        """
        trace = self._entries.retrieve_trace(topology.trace)
        return DecodeInputs(
            trace_id=trace.trace_id,
            trace_class=trace.trace_class,
            tools=DecodeTools(
                wireshark=self._setup.wireshark,
                nas_decipher=_NO_NAS_DECIPHER,
                engine_rev=DECODING_ENGINE_REV,
            ),
            profile=self._setup.profile,
            user_plane_filter=self._setup.user_plane_filter,
            keys=(),
            nas_declared=(),
            adapter_rev=self._setup.adapter_rev,
            topology_rev=topology.compute_rev(),
        )
