"""Check the access tokens of an OIDC server (SAD G.1.2)."""

import logging
from collections.abc import Mapping
from typing import Any, Final

import jwt
from jwt.exceptions import (
    ExpiredSignatureError,
    PyJWKClientConnectionError,
    PyJWKSetError,
    PyJWTError,
)

from psim_core.model.contract import Contract
from psim_core.model.errors import IdentityError, TemporaryError
from psim_core.model.jobs import Identity
from psim_core.model.vocabulary import Role

_LOG: Final = logging.getLogger(__name__)
# Signatures with a public key only. With HS256, each program that can check
# a token could also make one.
_ALGORITHMS: Final = ("RS256", "PS256", "ES256")
_REQUIRED_CLAIMS: Final = ("iss", "aud", "exp", "iat", "sub")
# The clocks of two servers are never equal.
_LEEWAY_SECONDS: Final = 10
_TIMEOUT_SECONDS: Final = 5
# A value of the same claim as the roles, but not a role (table G1-4).
_RAW_PERMISSION: Final = "raw"


class OIDCSettings(Contract):
    """Which tokens PSIM accepts."""

    issuer: str
    audience: str
    # The address of the public keys. It can be another one than below the
    # issuer, for example in the network of the containers.
    jwks_url: str
    # The IdP makes this claim from the groups of the organization.
    roles_claim: str


class OIDCIdentitiesAdapter:
    """Adapter of ForValidatingIdentities. Many threads can use it."""

    def __init__(self, settings: OIDCSettings) -> None:
        """Keep the settings. The first token loads the public keys."""
        self._settings = settings
        self._keys = jwt.PyJWKClient(
            settings.jwks_url, timeout=_TIMEOUT_SECONDS
        )

    def validate(self, token: str) -> Identity:
        """Check the signature, the issuer, the audience and the time limit.

        Raises:
            IdentityError: The token is not valid.
            TemporaryError: The OIDC server does not give its public keys.
        """
        try:
            claims = self._read_claims(token)
        except ExpiredSignatureError:
            raise IdentityError("the token is too old, log in again") from None
        except (PyJWTError, ValueError) as err:
            # The type says enough. The text can hold a part of the token.
            _LOG.info("a token is not valid: %s", type(err).__name__)
            raise IdentityError("the token is not valid") from None
        return _build_identity(claims, self._settings.roles_claim)

    def _read_claims(self, token: str) -> Mapping[str, Any]:
        header = jwt.get_unverified_header(token)
        # Before the keys: a wrong token must not start a request.
        if header.get("alg") not in _ALGORITHMS or not header.get("kid"):
            raise jwt.InvalidAlgorithmError
        return jwt.decode(
            token,
            self._find_key(header["kid"]),
            algorithms=_ALGORITHMS,
            issuer=self._settings.issuer,
            audience=self._settings.audience,
            leeway=_LEEWAY_SECONDS,
            options={"require": list(_REQUIRED_CLAIMS)},
        )

    def _find_key(self, key_id: str) -> jwt.PyJWK:
        try:
            return self._keys.get_signing_key(key_id)
        except (PyJWKClientConnectionError, PyJWKSetError, ValueError) as err:
            _LOG.warning("the public keys are not available: %s", err)
            raise TemporaryError(
                "the OIDC server does not give its public keys"
            ) from None


def _build_identity(claims: Mapping[str, Any], roles_claim: str) -> Identity:
    if not claims["sub"]:
        raise IdentityError("the token is not valid")
    values = claims.get(roles_claim)
    names = set()
    if isinstance(values, list):
        names = {value for value in values if isinstance(value, str)}
    return Identity(
        subject=claims["sub"],
        name=_read_text(claims, "preferred_username"),
        # The IdP can have roles that this version does not know.
        roles=frozenset(role for role in Role if role in names),
        raw_permission=_RAW_PERMISSION in names,
        session_id=_read_text(claims, "sid"),
    )


def _read_text(claims: Mapping[str, Any], name: str) -> str | None:
    value = claims.get(name)
    return value if isinstance(value, str) and value else None


class ClosedIdentitiesAdapter:
    """Adapter for an installation without an OIDC server: nobody gets in."""

    def validate(self, token: str) -> Identity:
        """Refuse each token.

        Raises:
            IdentityError: Always.
        """
        del token
        raise IdentityError("this installation has no OIDC server")
