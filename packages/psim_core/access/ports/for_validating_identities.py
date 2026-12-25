"""Port to the identity provider."""

from typing import Protocol

from psim_core.model.jobs import Identity


class ForValidatingIdentities(Protocol):
    """Find out who sends a request."""

    def validate(self, token: str) -> Identity:
        """Check a token and return its owner.

        Raises:
            IdentityError: The token is not valid.
        """
        ...
