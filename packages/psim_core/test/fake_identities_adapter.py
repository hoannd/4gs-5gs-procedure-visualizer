from psim_core.model.errors import IdentityError
from psim_core.model.jobs import Identity


class FakeIdentitiesAdapter:
    """Know the tokens that the test sets."""

    def __init__(self, identities: dict[str, Identity]) -> None:
        self.identities = identities

    def validate(self, token: str) -> Identity:
        try:
            return self.identities[token]
        except KeyError:
            raise IdentityError("the token is not valid") from None
