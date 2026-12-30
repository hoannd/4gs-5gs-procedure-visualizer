"""Port to the program that reads the fields of the stage Probe."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple, Protocol

from psim_core.model.probe_rules import ProbeRules
from psim_core.model.trace_reports import Transport


class Endpoint(NamedTuple):
    """One end of a connection."""

    address: str
    port: int

    def __str__(self) -> str:
        """Return the address and the port, with brackets for IPv6."""
        if ":" in self.address:
            return f"[{self.address}]:{self.port}"
        return f"{self.address}:{self.port}"


@dataclass(frozen=True, slots=True)
class ProbeFrame:
    """The part of a frame that Probe needs."""

    number: int
    transport: Transport
    source: Endpoint
    destination: Endpoint
    # Only TCP has a number for each connection.
    stream: int | None
    # The first packet of a connection. Its destination is the server.
    is_opening: bool
    has_payload: bool
    # Whether a dissector knows the protocol of the payload.
    is_decoded: bool
    # Values of the wanted fields. A field without a value is absent.
    fields: Mapping[str, tuple[str, ...]]
    # The same values by signalling message, when the frame has NAS messages
    # and names more than one UE. Otherwise there is nothing to divide.
    messages: tuple[Mapping[str, tuple[str, ...]], ...] = ()


class ForDecodingProbeFrames(Protocol):
    """Read the merged trace once for the stage S2."""

    def decode(
        self,
        trace: Path,
        rules: ProbeRules,
        more_fields: Sequence[str] = (),
        key_log: bytes | None = None,
    ) -> Iterable[ProbeFrame]:
        """Return the frames that have a port number, in their order.

        Args:
            trace: The merged trace.
            rules: The Probe rules, with the fields that a frame gets.
            more_fields: Other fields that a frame gets.
            key_log: Secrets of TLS connections (C.3.6).

        Raises:
            ToolError: The decoder failed, or it does not know a field.
        """
        ...
