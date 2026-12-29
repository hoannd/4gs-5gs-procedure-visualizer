"""Divide the large trace into one file for each protocol.

All frames of the transport go with the protocol, also those without a
message, such as the acknowledgements of SCTP. Only then can tshark follow the
connections as in the whole trace.
"""

import struct
from collections.abc import Mapping
from pathlib import Path
from typing import BinaryIO, Final

from trace_sites import list_networks

_BLOCK_HEAD: Final = struct.Struct("<II")
_PACKET_BLOCK: Final = 6
# Bytes 23 to 37 of the frame, after the head of the block (28): the protocol
# of IPv4, its checksum, the two addresses and the two ports.
_HEADERS: Final = struct.Struct(">B2x4s4sHH")
_HEADERS_OFFSET: Final = 28 + 23
_SCTP: Final = 132

_PROTOCOLS_BY_PORT: Final = {
    3868: "diameter",
    2123: "gtpv2",
    8805: "pfcp",
    7777: "sbi",
}
# The build gives S1AP and NGAP other ports, because those of the standard are
# in the range of the clients. The network shows which one it is.
_RADIO_PROTOCOLS: Final = {"4g": "s1ap", "5g": "ngap"}
PROTOCOLS: Final = (*_RADIO_PROTOCOLS.values(), *_PROTOCOLS_BY_PORT.values())


def split_trace(trace: Path, directory: Path, size_limit: int) -> list[Path]:
    """Write the files and return them, in the order of `PROTOCOLS`.

    A file ends when it has `size_limit` bytes.
    """
    directory.mkdir(parents=True, exist_ok=True)
    paths = {name: directory / f"{name}.pcapng" for name in PROTOCOLS}
    files = {name: path.open("wb") for name, path in paths.items()}
    try:
        with trace.open("rb") as source:
            _copy_blocks(source, files, size_limit)
    finally:
        for file in files.values():
            file.close()
    return list(paths.values())


def _copy_blocks(
    source: BinaryIO, files: Mapping[str, BinaryIO], size_limit: int
) -> None:
    radio_protocols = {
        bytes(int(part) for part in network[:-1].split(".")): protocol
        for name, protocol in _RADIO_PROTOCOLS.items()
        for network in list_networks(name)
    }
    while head := source.read(_BLOCK_HEAD.size):
        kind, length = _BLOCK_HEAD.unpack(head)
        block = head + source.read(length - _BLOCK_HEAD.size)
        if kind != _PACKET_BLOCK:
            for file in files.values():
                file.write(block)
            continue
        transport, address, _, *ports = _HEADERS.unpack_from(
            block, _HEADERS_OFFSET
        )
        name = _PROTOCOLS_BY_PORT.get(ports[0]) or _PROTOCOLS_BY_PORT.get(
            ports[1]
        )
        if name is None and transport == _SCTP:
            name = radio_protocols.get(address[:3])
        if name is not None and files[name].tell() < size_limit:
            files[name].write(block)
