from collections.abc import Mapping, Sequence
from types import MappingProxyType

from psim_core.model.identifiers import MessageType
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_match_rules import MatchingRule, SpecMatchRules

_NO_RULES: Mapping[str, MatchingRule] = MappingProxyType({})


class FakeSpecEntriesAdapter:
    """Keep the entries in memory. Without any, no message has an IE."""

    def __init__(
        self,
        protocols: Mapping[str, MatchingRule] = _NO_RULES,
        entries: Sequence[SpecEntry] = (),
    ) -> None:
        self._rules = SpecMatchRules(schema_version=1, protocols=protocols)
        self.entries = tuple(entries)

    def retrieve_rules(self) -> SpecMatchRules:
        return self._rules

    def retrieve_entries(self, msg_type: MessageType) -> Sequence[SpecEntry]:
        own = [item for item in self.entries if item.spec_key == msg_type]
        return own or [
            item
            for item in self.entries
            if item.spec_key.startswith(f"{msg_type}.")
        ]
