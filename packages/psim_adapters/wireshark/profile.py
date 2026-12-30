"""The profile `psim` of tshark and sharkd (SAD C.4.1).

Both programs get the same files, so they decode a frame in the same way.
sharkd has no options for that, only a profile.
"""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Self

from psim_adapters.wireshark.programs import run_program
from psim_core.model.decode_manifest import DissectionProfile
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.model.identifiers import compute_files_sha256

PROFILE_DIRECTORY: Final = "adapters/wireshark-profile"
_PREFERENCES_FILE: Final = "preferences"
_DECODE_AS_FILE: Final = "decode_as_entries"
_FILES: Final = (_PREFERENCES_FILE, _DECODE_AS_FILE, "disabled_protos")
_NAME_COLUMN: Final = 1
_FILTER_COLUMN: Final = 2

# In place of a protocol, Wireshark looks at the bytes of each connection.
_NO_PROTOCOL: Final = "(none)"
_TCP_ENTRY: Final = re.compile(
    r"^decode_as_entry: tcp\.port,(?P<port>[0-9]+),", re.MULTILINE
)
# The form of the option `-d` of tshark, such as `tcp.port==7777,http2`.
_DECODE_AS_RULE: Final = re.compile(
    r"(?P<table>[a-z0-9_.]+)==(?P<value>[0-9]+),(?P<protocol>[a-z0-9_.-]+|\(none\))"
)


@dataclass(frozen=True, slots=True)
class WiresharkProfile:
    """The files of `content/adapters/wireshark-profile/`."""

    files: Mapping[str, bytes]

    @classmethod
    def load(cls, content_dir: Path) -> Self:
        """Read the files from the content directory.

        Raises:
            InputDataError: A file is missing.
        """
        directory = content_dir / PROFILE_DIRECTORY
        try:
            files = {name: (directory / name).read_bytes() for name in _FILES}
        except OSError as err:
            raise InputDataError(
                f"cannot read {err.filename}: {err.strerror}"
            ) from err
        return cls(files)

    def describe(self, decode_as: Sequence[str] = ()) -> DissectionProfile:
        """Return the block `profile` of a Decode Manifest.

        Args:
            decode_as: Rules of one trace, in the form of `tshark -d`.

        Raises:
            InputDataError: A rule has another form.
        """
        for rule in decode_as:
            _parse_rule(rule)
        return DissectionProfile(
            hash=compute_files_sha256(self.files),
            preferences=self.list_preferences(),
            # The order of the rules has no effect.
            decode_as=tuple(sorted(set(decode_as))),
        )

    def list_preferences(self) -> dict[str, str]:
        """Return the values of the file `preferences`."""
        lines = self.files[_PREFERENCES_FILE].decode("utf-8").splitlines()
        pairs = (
            line.partition(":")
            for line in lines
            if line.strip() and not line.startswith("#")
        )
        return {name.strip(): value.strip() for name, _, value in pairs}

    def list_free_port_rules(self) -> dict[int, str]:
        """Return a rule for each TCP port that the files give a protocol.

        The rule takes the protocol away. TLS on such a port needs it: the
        rule of the files goes around the TLS dissector.
        """
        entries = self.files[_DECODE_AS_FILE].decode("utf-8")
        ports = (int(m["port"]) for m in _TCP_ENTRY.finditer(entries))
        return {port: f"tcp.port=={port},{_NO_PROTOCOL}" for port in ports}

    def build_files(self, wanted: DissectionProfile) -> dict[str, bytes]:
        """Return the files for one Decode Manifest.

        Raises:
            ConflictError: The manifest was made with another profile.
            InputDataError: Wireshark does not know a protocol of a rule.
        """
        if wanted != self.describe(wanted.decode_as):
            raise ConflictError(
                "the Decode Manifest has another Wireshark profile than "
                "the content of this program"
            )
        files = dict(self.files)
        if wanted.decode_as:
            files[_DECODE_AS_FILE] += _build_entries(wanted.decode_as)
        return files


def _parse_rule(rule: str) -> re.Match[str]:
    match = _DECODE_AS_RULE.fullmatch(rule)
    if match is None:
        raise InputDataError(
            f"{rule!r} is not a Decode As rule such as tcp.port==7777,http2"
        )
    return match


def _build_entries(rules: Sequence[str]) -> bytes:
    # The file wants the short name, and Wireshark ignores a wrong one.
    names = {
        columns[_FILTER_COLUMN]: columns[_NAME_COLUMN]
        for line in run_program(["tshark", "-G", "protocols"]).splitlines()
        if len(columns := line.split("\t")) > _FILTER_COLUMN
    } | {_NO_PROTOCOL: _NO_PROTOCOL}
    text = ""
    for rule in rules:
        match = _parse_rule(rule)
        name = names.get(match["protocol"])
        if name is None:
            raise InputDataError(
                f"Wireshark does not know the protocol of {rule!r}"
            )
        place = f"{match['table']},{match['value']}"
        text += f"decode_as_entry: {place},(none),{name}\n"
    return text.encode()
