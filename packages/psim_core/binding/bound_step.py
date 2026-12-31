"""Result of S7 for one step of a scenario (SAD C.8.2)."""

from dataclasses import dataclass
from typing import Final

from psim_core.model import MessageRecord
from psim_core.model.evidence_pack import HiddenConnection
from psim_core.model.scenario import MessageStep
from psim_core.model.vocabulary import (
    BindingMethod,
    BindingState,
    CipherState,
    DecodeQuality,
)

# Table C8-2.
_CONFIDENCE: Final = {
    BindingMethod.ANCHOR: 1.0,
    BindingMethod.TYPED: 0.9,
    BindingMethod.TYPED_FIRST: 0.6,
    BindingMethod.TYPED_WEAK: 0.5,
    BindingMethod.POSITIONAL: 0.4,
    BindingMethod.WINDOW: 0.2,
    # The machine is sure that it did not find a message.
    BindingMethod.NONE: 1.0,
}


@dataclass(frozen=True, slots=True)
class BoundStep:
    """Result for one step of kind `message`."""

    screen: str
    step: MessageStep
    method: BindingMethod
    messages: tuple[MessageRecord, ...] = ()
    # Other messages that a person can choose for the step.
    alternatives: tuple[MessageRecord, ...] = ()
    reason: str | None = None
    # The TLS connections that can have the message.
    connections: tuple[HiddenConnection, ...] = ()

    @property
    def state(self) -> BindingState:
        """Return the state that fits the method and the messages."""
        if self.method is BindingMethod.WINDOW or any(
            record.cipher_state is CipherState.CIPHERED
            for record in self.messages
        ):
            return BindingState.CIPHERED
        if not self.messages:
            return BindingState.NO_PACKET
        if len(self.messages) == 1:
            return BindingState.BOUND
        return BindingState.BOUND_MULTI

    @property
    def confidence(self) -> float:
        """Return the first confidence of the method."""
        return _CONFIDENCE[self.method]

    @property
    def decode_quality(self) -> DecodeQuality | None:
        """Return the lowest quality of the messages."""
        if not self.messages:
            return None
        if any(
            record.decode_quality is DecodeQuality.PARTIAL
            for record in self.messages
        ):
            return DecodeQuality.PARTIAL
        return DecodeQuality.FULL
