"""All files of `content/adapters/` that S4 and S8 need."""

from collections.abc import Mapping
from dataclasses import dataclass

from psim_core.model.content_files import InterfaceRule
from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.protocol_adapter import ProtocolAdapter


@dataclass(frozen=True, slots=True)
class DecodingRules:
    """The rules of one `adapter_rev`."""

    adapter_rev: str
    dissection: DissectionRules
    adapters: tuple[ProtocolAdapter, ...]
    # The first rule that fits two nodes counts.
    interfaces: tuple[InterfaceRule, ...]

    def list_fields(self) -> Mapping[str, tuple[str, ...]]:
        """Return the fields that the adapters read, by protocol."""
        return {
            adapter.detect: adapter.list_fields() for adapter in self.adapters
        }
