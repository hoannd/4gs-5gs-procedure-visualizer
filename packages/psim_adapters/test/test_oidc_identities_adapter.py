"""Test the check of the tokens with keys and a server of the test."""

import json
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

from psim_adapters.oidc_identities_adapter import (
    ClosedIdentitiesAdapter,
    OIDCIdentitiesAdapter,
    OIDCSettings,
)
from psim_core.model.errors import IdentityError, TemporaryError
from psim_core.model.jobs import Identity
from psim_core.model.vocabulary import Role

ISSUER = "https://psim.example.org/auth/realms/psim"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
SECRET = "a text that is long enough for a key of HS256"  # noqa: S105


class _KeyServer(ThreadingHTTPServer):
    """Give the public key, or what the test sets."""

    body: bytes = b""
    requests = 0


class _Handler(BaseHTTPRequestHandler):
    server: _KeyServer

    def do_GET(self) -> None:
        self.server.requests += 1
        self.send_response(200)
        self.end_headers()
        self.wfile.write(self.server.body)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        pass


@pytest.fixture
def server() -> Iterator[_KeyServer]:
    with _KeyServer(("127.0.0.1", 0), _Handler) as server:
        key = RSAAlgorithm.to_jwk(KEY.public_key(), as_dict=True)
        server.body = json.dumps(
            {"keys": [{**key, "kid": "k1", "use": "sig"}]}
        ).encode()
        Thread(target=server.serve_forever, daemon=True).start()
        yield server
        server.shutdown()


@pytest.fixture
def adapter(server: _KeyServer) -> OIDCIdentitiesAdapter:
    return OIDCIdentitiesAdapter(
        OIDCSettings(
            issuer=ISSUER,
            audience="psim-api",
            jwks_url=f"http://127.0.0.1:{server.server_port}/certs",
            roles_claim="psim_roles",
        )
    )


def _build_claims(**changes: Any) -> dict[str, Any]:
    now = datetime.now(UTC)
    claims = {
        "iss": ISSUER,
        "aud": ["psim-api", "account"],
        "iat": now,
        "exp": now + timedelta(minutes=5),
        "sub": "0f7c",
        "preferred_username": "lan",
        "sid": "s-1",
        "psim_roles": ["trace_custodian", "raw", "a_role_of_later"],
    } | changes
    return {name: value for name, value in claims.items() if value is not None}


def _sign(
    key: Any = KEY, algorithm: str = "RS256", kid: str = "k1", **changes: Any
) -> str:
    return jwt.encode(
        _build_claims(**changes),
        key,
        algorithm=algorithm,
        headers={"kid": kid},
    )


def test_given_good_token_when_checked_then_identity(
    adapter: OIDCIdentitiesAdapter, server: _KeyServer
) -> None:
    identity = adapter.validate(_sign())

    assert identity == Identity(
        subject="0f7c",
        name="lan",
        roles=frozenset({Role.TRACE_CUSTODIAN}),
        raw_permission=True,
        session_id="s-1",
    )
    adapter.validate(_sign())
    assert server.requests == 1


@pytest.mark.parametrize("roles", [None, "admin", [1, None], {"admin": 1}])
def test_given_no_list_of_roles_when_checked_then_no_role(
    adapter: OIDCIdentitiesAdapter, roles: object
) -> None:
    identity = adapter.validate(_sign(psim_roles=roles, sid=None))

    assert not identity.roles
    assert not identity.raw_permission
    assert identity.session_id is None


def _expire(seconds: int) -> datetime:
    return datetime.now(UTC) - timedelta(seconds=seconds)


# The test signs its token itself. A token from the start of the run can be too
# old when the test begins, and then its times have another meaning.
@pytest.mark.parametrize(
    "build_token",
    [
        pytest.param(lambda: _sign(exp=_expire(60)), id="expired"),
        pytest.param(lambda: _sign(exp=None), id="no_time_limit"),
        pytest.param(lambda: _sign(aud="account"), id="other_audience"),
        pytest.param(lambda: _sign(aud=None), id="no_audience"),
        pytest.param(lambda: _sign(iss=f"{ISSUER}2"), id="other_issuer"),
        pytest.param(lambda: _sign(sub=None), id="no_subject"),
        pytest.param(lambda: _sign(sub=""), id="empty_subject"),
        pytest.param(lambda: _sign(nbf=_expire(-60)), id="too_early"),
        pytest.param(lambda: _sign(key=OTHER_KEY), id="other_key"),
        pytest.param(lambda: _sign(kid="k2"), id="unknown_key"),
        pytest.param(
            lambda: _sign(key=SECRET, algorithm="HS256"), id="shared_secret"
        ),
        pytest.param(
            lambda: _sign(key=None, algorithm="none"), id="no_signature"
        ),
        pytest.param(lambda: _sign()[:-8] + "AAAAAAAA", id="changed"),
        pytest.param(lambda: "no token", id="no_token"),
        pytest.param(lambda: "a.b.c", id="no_json"),
        pytest.param(lambda: "é.é.é", id="no_ascii"),
    ],
)
def test_given_wrong_token_when_checked_then_refused(
    adapter: OIDCIdentitiesAdapter, build_token: Callable[[], str]
) -> None:
    token = build_token()

    with pytest.raises(IdentityError) as caught:
        adapter.validate(token)

    assert token not in str(caught.value)


def test_given_other_clock_when_checked_then_some_seconds_are_fine(
    adapter: OIDCIdentitiesAdapter,
) -> None:
    assert adapter.validate(_sign(exp=_expire(3))).subject == "0f7c"


def test_given_wrong_algorithm_when_checked_then_no_request(
    adapter: OIDCIdentitiesAdapter, server: _KeyServer
) -> None:
    with pytest.raises(IdentityError):
        adapter.validate(_sign(key=SECRET, algorithm="HS256"))

    assert server.requests == 0


@pytest.mark.parametrize("body", [b"<html>", b'{"keys": []}'])
def test_given_no_keys_when_checked_then_temporary_error(
    adapter: OIDCIdentitiesAdapter, server: _KeyServer, body: bytes
) -> None:
    server.body = body

    with pytest.raises(TemporaryError):
        adapter.validate(_sign())


def test_given_no_server_when_checked_then_temporary_error(
    adapter: OIDCIdentitiesAdapter, server: _KeyServer
) -> None:
    server.shutdown()
    server.server_close()

    with pytest.raises(TemporaryError):
        adapter.validate(_sign())


def test_given_installation_without_server_when_checked_then_refused() -> None:
    with pytest.raises(IdentityError):
        ClosedIdentitiesAdapter().validate(_sign())
