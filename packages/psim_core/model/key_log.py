"""Key log of TLS: the file with the secrets of connections (RFC 9850).

Only the stage Decipher and its neighbours need the secrets themselves. The
functions here return the labels, and no error shows a part of the file.
"""

import re
from collections.abc import Mapping
from typing import Final

from psim_core.model.errors import InputDataError

_LINE: Final = re.compile(
    rb"(?P<label>[A-Z][A-Z0-9_]*) (?P<client_random>[0-9a-fA-F]{64})"
    rb" (?:[0-9a-fA-F]{2})+"
)
_COMMENT: Final = b"#"

# The labels of the known secrets, by the client random of a connection.
type SecretLabels = Mapping[str, frozenset[str]]


def read_secret_labels(key_log: bytes) -> SecretLabels:
    """Return which secrets the key log has for each connection.

    The client random has lower-case hex digits.

    Raises:
        InputDataError: A line has another form, or there is no secret.
    """
    labels: dict[str, set[str]] = {}
    for number, line in enumerate(key_log.splitlines(), start=1):
        text = line.strip()
        if not text or text.startswith(_COMMENT):
            continue
        match = _LINE.fullmatch(text)
        if match is None:
            raise InputDataError(
                f"line {number} of the key log is not "
                "<label> <client random> <secret>"
            )
        client_random = match["client_random"].decode().lower()
        labels.setdefault(client_random, set()).add(match["label"].decode())
    if not labels:
        raise InputDataError("the key log has no secret")
    return {name: frozenset(found) for name, found in labels.items()}


def join_key_logs(key_logs: tuple[bytes, ...]) -> bytes:
    """Return one key log with the lines of all."""
    return b"".join(b"%s\n" % key_log.rstrip(b"\n") for key_log in key_logs)
