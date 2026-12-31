"""Port to the Spec Entries of the content directory."""

from collections.abc import Sequence
from typing import Protocol

from psim_core.model.identifiers import MessageType
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_match_rules import SpecMatchRules


class ForRetrievingSpecEntries(Protocol):
    """Read the Spec Entries, and how to find their IEs in a message."""

    def retrieve_rules(self) -> SpecMatchRules:
        """Return the rules of `match-rules.yaml`.

        Raises:
            InputDataError: The file is missing or wrong.
        """
        ...

    def retrieve_entries(self, msg_type: MessageType) -> Sequence[SpecEntry]:
        """Return the entry of a message type, with the additions to it.

        A message type without an entry of its own can have one for each
        form, such as `<msg_type>.<form>`. Then the result has all of these,
        and it is empty when there is none.

        Raises:
            InputDataError: A file is wrong.
        """
        ...
