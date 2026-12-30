"""Compare the Index pass in parts with the pass over the whole trace."""

import struct
from collections.abc import Sequence
from pathlib import Path

import pytest

from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.test.capture_files import (
    TCP,
    build_ipv4,
    build_ngap_downlink,
    build_ngap_fragments,
    build_ngap_frame,
    build_pcapng,
    build_tcp,
    build_udp,
)
from psim_adapters.test.worker.golden_traces import ROOT
from psim_adapters.wireshark.part_decoding import (
    DecodingProcesses,
    RecordSource,
    decode_trace,
)
from psim_adapters.wireshark.trace_lanes import PartSizes, read_lanes
from psim_adapters.wireshark.trace_parts import split_trace
from psim_adapters.wireshark.tshark_message_records_adapter import (
    build_field_request,
)
from psim_core.model import MessageRecord, TopologyMap
from psim_core.model.errors import ToolError
from psim_core.model.message_record import MessageFlag
from psim_core.test.pipeline_samples import NAS_NOTES, PLAIN_MANIFEST

pytestmark = pytest.mark.integration

SETUP = read_decoding_setup(ROOT / "content")
SOURCE = RecordSource(
    SETUP.rules,
    TopologyMap.from_document(
        {
            "schema_version": 1,
            "trace": PLAIN_MANIFEST.inputs.trace_id,
            "nodes": [
                {"name": "amf", "type": "amf", "addresses": ["192.0.2.1"]}
            ],
        }
    ),
    dict(SETUP.profile.files),
    build_field_request(SETUP),
    NAS_NOTES,
)
WHOLE = PartSizes(undivided_frames=10**9)
SMALL = PartSizes(
    undivided_frames=0, range_frames=60, connection_bytes=60_000, overlap=20
)
NAS = bytes.fromhex("7e0056000200002100000000000000000000000000000000")
VXLAN_PORT = 4789


def _allow(count: int, directory: Path) -> DecodingProcesses:
    return DecodingProcesses(count, TemporaryArea(directory / "temporary"))


def _write_index(
    directory: Path, trace: Path, processes: int, sizes: PartSizes
) -> bytes:
    index = DuckDBMessagesAdapter(FilesystemArtifactsAdapter(directory))
    index.store(
        PLAIN_MANIFEST,
        decode_trace(SOURCE, trace, _allow(processes, directory), sizes),
    )
    (part,) = directory.rglob("part-*.parquet")
    return part.read_bytes()


def _write_trace(directory: Path, packets: Sequence[bytes]) -> Path:
    path = directory / "trace.pcapng"
    path.write_bytes(build_pcapng(packets))
    return path


def _decode(trace: Path, sizes: PartSizes) -> list[MessageRecord]:
    records = decode_trace(SOURCE, trace, _allow(2, trace.parent), sizes)
    return sorted(records, key=lambda record: (record.frame, record.sub))


@pytest.mark.parametrize(
    "name",
    ["lab/4g/3a", "lab/5g/3a", "long/4g/three-ues", "long/5g/three-ues"],
)
def test_given_number_of_processes_when_indexed_then_same_bytes(
    name: str, tmp_path: Path
) -> None:
    (trace,) = (ROOT / "test/golden" / name).glob("*.pcapng")

    whole = _write_index(tmp_path / "whole", trace, 1, WHOLE)

    for count in (1, 2, 4):
        directory = tmp_path / str(count)
        assert _write_index(directory, trace, count, SMALL) == whole


def test_given_range_that_cuts_a_message_when_decoded_then_joined(
    tmp_path: Path,
) -> None:
    message = build_ngap_downlink(1, NAS)
    packets = [
        *(build_ngap_frame([message], tsn=tsn) for tsn in (1, 2, 3)),
        *build_ngap_fragments(message, tsn=4),
        build_ngap_frame([message], tsn=6),
    ]
    trace = _write_trace(tmp_path, packets)
    # The first range ends between the two fragments.
    sizes = PartSizes(0, range_frames=4, overlap=1)

    whole = _decode(trace, WHOLE)

    assert {r.frame for r in whole} == {1, 2, 3, 5, 6}
    assert _decode(trace, sizes) == whole
    # Without earlier frames, the message is lost: the range really cuts it.
    alone = PartSizes(0, range_frames=4, overlap=0, setup_frames=0)
    assert {r.frame for r in _decode(trace, alone)} == {1, 2, 3, 6}


def test_given_chunk_sent_again_far_away_when_decoded_then_not_twice(
    tmp_path: Path,
) -> None:
    message = build_ngap_downlink(1, NAS)
    # The last frame has a chunk that was sent before, and a new one.
    packets = [build_ngap_frame([message], tsn=tsn) for tsn in range(1, 10)]
    packets += [build_ngap_frame([message] * 2, tsn=3)]
    packets[3:4] = []
    trace = _write_trace(tmp_path, packets)
    sizes = PartSizes(0, range_frames=8, overlap=1, setup_frames=1)

    whole = _decode(trace, WHOLE)

    last = [r for r in whole if r.frame == len(packets)]
    assert {r.protocol for r in last} == {"ngap", "nas-5gs"}
    assert len(last) == 2
    assert all(MessageFlag.RETRANS in r.flags for r in last)
    assert _decode(trace, sizes) == whole


def test_given_connection_in_udp_tunnel_when_decoded_then_not_in_parts(
    tmp_path: Path,
) -> None:
    inner = build_ipv4(
        "198.51.100.1",
        "198.51.100.2",
        build_tcp(4000, 7777, 1, bytes(8)),
        TCP,
    )
    header = struct.pack(">II", 0x08000000, 1 << 8) + bytes(12) + b"\x08\x00"
    tunnel = build_ipv4(
        "192.0.2.1", "192.0.2.2", build_udp(4000, VXLAN_PORT, header + inner)
    )
    message = build_ngap_frame([build_ngap_downlink(1, NAS)])
    trace = _write_trace(tmp_path, [message, tunnel, tunnel])
    sizes = PartSizes(0, range_frames=1)
    (tmp_path / "parts").mkdir()
    parts = split_trace(trace, tmp_path / "parts", read_lanes(trace, sizes))

    assert _allow(2, tmp_path).decode(SOURCE, parts) is None
    assert _decode(trace, sizes) == _decode(trace, WHOLE)


def test_given_part_that_tshark_cannot_read_when_decoded_then_error(
    tmp_path: Path,
) -> None:
    trace = _write_trace(tmp_path, [build_ngap_frame([b"a"])] * 3)
    parts = split_trace(
        trace, tmp_path, read_lanes(trace, PartSizes(0, range_frames=1))
    )
    parts[1].path.write_bytes(b"damaged")

    with pytest.raises(ToolError, match="did not read each frame"):
        _allow(2, tmp_path).decode(SOURCE, parts)
