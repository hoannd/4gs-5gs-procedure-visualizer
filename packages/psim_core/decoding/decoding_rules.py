"""All files of `content/adapters/` that S4 and S8 need."""

from collections.abc import Mapping
from dataclasses import dataclass

from psim_core.model.content_files import InterfaceRule
from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.frame_lists import FrameLists
from psim_core.model.protocol_adapter import AdapterTransport, ProtocolAdapter


@dataclass(frozen=True, slots=True)
class DecodingRules:
    """The rules of one `adapter_rev`."""

    adapter_rev: str
    dissection: DissectionRules
    # These have no effect on the result, so `adapter_rev` does not cover them.
    frame_lists: FrameLists
    adapters: tuple[ProtocolAdapter, ...]
    # The first rule that fits two nodes counts.
    interfaces: tuple[InterfaceRule, ...]

    def list_fields(self) -> Mapping[str, tuple[str, ...]]:
        """Return the fields that the adapters read, by protocol."""
        return {
            adapter.detect: adapter.list_fields() for adapter in self.adapters
        }

    def list_udp_numbers(self) -> tuple[str, ...]:
        """Return the fields that number the messages in UDP.

        SCTP and TCP number their data. UDP does not, so S1 needs the number
        that the protocol in it gives to a transaction.
        """
        return tuple(
            field
            for adapter in self.adapters
            if AdapterTransport.UDP in _list_transports(adapter)
            for field in adapter.txn or ()
        )


def _list_transports(adapter: ProtocolAdapter) -> tuple[AdapterTransport, ...]:
    if isinstance(adapter.transport, AdapterTransport):
        return (adapter.transport,)
    return adapter.transport
