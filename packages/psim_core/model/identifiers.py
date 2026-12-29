"""Identifiers of SAD-PSIM-001, table B5-3, and how to calculate them.

Section B.5.6 fixes the bytes that go into each hash. A change here changes
every identifier, so the tests hold the values of the SAD.
"""

import hashlib
import json
import struct
from collections.abc import Iterable, Mapping
from typing import Annotated, Final, NamedTuple

from pydantic import Field, JsonValue
from pydantic_core import PydanticCustomError

from psim_core.model.errors import CanonicalJSONError, InputDataError

_TRACE_TAG: Final = b"psim-trace-v1\n"
_REV_LENGTH: Final = 12
# RFC 8785 uses the numbers of JavaScript, which are exact up to this value.
_INTEGER_MAX: Final = 2**53 - 1

SHA256Hex = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
PrefixedSHA256 = Annotated[str, Field(pattern=r"^sha256:[0-9a-f]{64}$")]
TraceId = PrefixedSHA256
TracePrefix = Annotated[str, Field(pattern=r"^[0-9a-f]{12}$")]
ConfigRev = Annotated[str, Field(pattern=r"^[0-9a-f]{12}$")]
ManifestId = Annotated[str, Field(pattern=r"^mf-[0-9a-f]{12}$")]
CorrelationRev = Annotated[str, Field(pattern=r"^cr-[0-9a-f]{12}$")]
DetectionRev = Annotated[str, Field(pattern=r"^dt-[0-9a-f]{12}$")]
KeyId = Annotated[str, Field(pattern=r"^k-[0-9]+$")]
UEId = Annotated[str, Field(pattern=r"^ue-[0-9a-f]{12}-[0-9]+$")]
InstanceId = Annotated[str, Field(pattern=r"^pi-[0-9a-f]{12}-m?[0-9]+$")]
PackId = Annotated[str, Field(pattern=r"^ep-[0-9a-f]{12}-[0-9]+$")]
MessageKey = Annotated[str, Field(pattern=r"^[0-9]+\.[0-9]+$")]
MessageType = Annotated[str, Field(pattern=r"^[a-z0-9-]+\.[A-Za-z0-9_.]+$")]
VariantKey = Annotated[str, Field(pattern=r"^(4g|5g)/([1-9]|1[01])[a-d]$")]
StepId = Annotated[
    str,
    Field(pattern=r"^(4g|5g)/[0-9]+[a-d]/[a-z][a-z0-9_]*/s[0-9]+[a-z]?$"),
]


class CapturedFrame(NamedTuple):
    """One frame of the merged trace, as it goes into `trace_id`."""

    ts_ns: int
    interface_id: int
    link_type: int
    original_length: int
    data: bytes


def compute_trace_id(frames: Iterable[CapturedFrame]) -> str:
    """Return the hash of the frames, in the order of the merged trace.

    Raises:
        InputDataError: A number does not fit into its field.
    """
    digest = hashlib.sha256(_TRACE_TAG)
    for number, frame in enumerate(frames, start=1):
        try:
            header = struct.pack(
                ">QIIII",
                frame.ts_ns,
                frame.interface_id,
                frame.link_type,
                frame.original_length,
                len(frame.data),
            )
        except struct.error as err:
            raise InputDataError(
                f"frame {number} has a number out of range"
            ) from err
        digest.update(header)
        digest.update(frame.data)
    return f"sha256:{digest.hexdigest()}"


def compute_json_rev(value: JsonValue) -> str:
    """Return 12 hex digits of the canonical JSON of a value.

    Raises:
        CanonicalJSONError: The value has no canonical form.
    """
    data = encode_canonical_json(value)
    return hashlib.sha256(data).hexdigest()[:_REV_LENGTH]


def encode_canonical_json(value: JsonValue) -> bytes:
    """Return the canonical JSON of a value (RFC 8785).

    Raises:
        CanonicalJSONError: The value has a float, a large integer or a key
            that is not ASCII.
    """
    _check_canonical(value)
    text = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )
    try:
        return text.encode("utf-8")
    except UnicodeEncodeError as err:
        raise CanonicalJSONError("a text is not valid Unicode") from err


def _check_canonical(value: JsonValue) -> None:
    if isinstance(value, float):
        raise CanonicalJSONError(f"{value!r} is a float")
    if isinstance(value, int) and abs(value) > _INTEGER_MAX:
        raise CanonicalJSONError(f"{value!r} is too large")
    if isinstance(value, dict):
        for key, item in value.items():
            if not key.isascii():
                raise CanonicalJSONError(f"key {key!r} is not ASCII")
            _check_canonical(item)
    if isinstance(value, list):
        for item in value:
            _check_canonical(item)


def compute_files_rev(files: Mapping[str, bytes]) -> str:
    """Return 12 hex digits of a group of files.

    Args:
        files: Content of each file by its relative path with `/`.
    """
    return _hash_files(files)[:_REV_LENGTH]


def compute_files_sha256(files: Mapping[str, bytes]) -> str:
    """Return the whole hash of a group of files, with its prefix."""
    return f"sha256:{_hash_files(files)}"


def _hash_files(files: Mapping[str, bytes]) -> str:
    lines = (
        f"{name}\t{hashlib.sha256(files[name]).hexdigest()}\n"
        for name in sorted(files)
    )
    return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()


def check_content_id(identifier: str, expected: str) -> None:
    """Refuse an identifier that is not the hash of its inputs.

    Raises:
        PydanticCustomError: The two identifiers are different.
    """
    if identifier != expected:
        raise PydanticCustomError(
            "content_id",
            "the identifier is not the hash of the inputs, expected {expected}",
            {"expected": expected},
        )


def format_message_key(frame: int, sub: int) -> str:
    """Return the message key of a PDU, such as `1532.0`."""
    return f"{frame}.{sub}"


def parse_message_key(key: str) -> tuple[int, int]:
    """Return the frame and the sub index. Use them to sort message keys.

    Raises:
        InputDataError: The text is not a message key.
    """
    frame, dot, sub = key.partition(".")
    if not (dot and key.isascii() and frame.isdigit() and sub.isdigit()):
        raise InputDataError(f"{key!r} is not a message key")
    return int(frame), int(sub)


def shorten_trace_id(trace_id: str) -> str:
    """Return the first 12 hex digits of a trace ID, for logs and pack IDs."""
    return trace_id.removeprefix("sha256:")[:_REV_LENGTH]


def parse_run_counter(identifier: str) -> tuple[bool, int]:
    """Return the counter of a UE or instance ID. Use it to sort the IDs.

    Instances that a person made, such as `pi-836107c15578-m1`, come last.

    Raises:
        InputDataError: The text has no counter.
    """
    counter = identifier.rpartition("-")[2]
    digits = counter.removeprefix("m")
    if not (digits.isascii() and digits.isdigit()):
        raise InputDataError(f"{identifier!r} has no counter")
    return digits != counter, int(digits)
