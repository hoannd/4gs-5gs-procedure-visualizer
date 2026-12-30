"""Port to the secrets of the pseudonyms (ADR-PSIM-054)."""

from typing import Protocol


class ForStoringPseudonymSecrets(Protocol):
    """Keep one random secret for each trace, apart from other data.

    Who has the secret and a pack can find the real identifiers by trial. So
    no copy of a secret goes into a backup, and the secret goes with its
    trace.
    """

    def create(self, trace_id: str) -> bytes:
        """Make a secret for a trace, or return the one that it has.

        Two processes that call this at the same time get the same secret.
        """
        ...

    def retrieve(self, trace_id: str) -> bytes:
        """Return the secret of a trace.

        Raises:
            NotFoundError: The trace has no secret.
            InputDataError: The secret in the store is damaged.
        """
        ...

    def remove(self, trace_id: str) -> None:
        """Delete the secret of a trace. A missing one is not an error."""
        ...
