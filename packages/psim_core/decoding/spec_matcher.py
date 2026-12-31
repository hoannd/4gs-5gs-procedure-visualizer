"""Choose the Spec Entry of a message, and match its IEs (D.5.7)."""

from typing import Final

from psim_core.decoding.message_ends import UE_NODE
from psim_core.decoding.ports.for_retrieving_spec_entries import (
    ForRetrievingSpecEntries,
)
from psim_core.decoding.spec_matching import match_spec_ies
from psim_core.model.message_detail import MessageDetail
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.vocabulary import CipherState

# `direction` of an entry that is only for one direction of a NAS message.
_FROM_UE: Final = "ue to network"
_TO_UE: Final = "network to ue"


class SpecMatcher:
    """Give each node of a message the IE of the spec that it shows."""

    def __init__(self, entries: ForRetrievingSpecEntries) -> None:
        """Read the rules once. The port reads each entry when needed."""
        self._entries = entries
        self._rules = entries.retrieve_rules()

    def match(self, detail: MessageDetail) -> MessageDetail:
        """Return the message with its IEs, or the same object if it has them.

        Raises:
            InputDataError: A file of the spec catalog is wrong.
        """
        return match_spec_ies(detail, self.find_entry(detail), self._rules)

    def find_entry(self, detail: MessageDetail) -> SpecEntry | None:
        """Return the entry of a message, or None when there is none.

        Raises:
            InputDataError: A file of the spec catalog is wrong.
        """
        if detail.cipher_state is CipherState.CIPHERED:
            # The bytes of a ciphered message have no meaning.
            return None
        summary = detail.summary
        entries = self._entries.retrieve_entries(summary.msg_type)
        for entry in entries:
            if entry.spec_key == summary.msg_type:
                return entry
        # Two messages of NAS have one name and one code, but another content
        # in each direction.
        direction = _FROM_UE if summary.src_node == UE_NODE else _TO_UE
        for entry in entries:
            if (entry.direction or "").casefold() == direction:
                return entry
        return None
