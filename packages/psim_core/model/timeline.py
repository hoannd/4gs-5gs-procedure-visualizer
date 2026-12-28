"""UE Timeline: which UE each message belongs to (table C6-6)."""

from typing import Self

from pydantic import model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import Contract
from psim_core.model.identifiers import MessageKey, UEId
from psim_core.model.link_rules import LinkRuleKind, LinkStrength


class TimelineEntry(Contract):
    """One message, and the link that gave it to its UE.

    A message of a node, such as a test of a connection, has no UE.
    """

    message_key: MessageKey
    ue_id: UEId | None = None
    link: LinkRuleKind | None = None
    strength: LinkStrength | None = None

    @model_validator(mode="after")
    def _check_link(self) -> Self:
        parts = (self.ue_id, self.link, self.strength)
        if any(part is None for part in parts) and parts != (None, None, None):
            raise PydanticCustomError(
                "timeline", "a message has a UE and its link, or none of them"
            )
        return self
