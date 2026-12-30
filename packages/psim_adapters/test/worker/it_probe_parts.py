"""Compare S2 on the parts of a trace with S2 on the whole trace."""

import struct
from collections.abc import Sequence
from pathlib import Path

import pytest

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.input_files import read_input_file
from psim_adapters.test.capture_files import (
    ICMP,
    IP_IN_IP,
    TCP,
    build_ciphered_nas,
    build_ipv4,
    build_ngap_downlink,
    build_ngap_fragments,
    build_ngap_frame,
    build_pcapng,
    build_security_mode_command,
    build_tcp,
    build_udp,
)
from psim_adapters.test.worker.golden_traces import (
    KEY_LOG,
    ROOT,
    RULES,
    TRACE_TLS,
)
from psim_adapters.wireshark.part_decoding import DecodingProcesses
from psim_adapters.wireshark.probe_frame_reader import ProbeFrameReader
from psim_adapters.wireshark.probe_parts import read_parts
from psim_adapters.wireshark.trace_lanes import PartSizes, read_lanes
from psim_adapters.wireshark.trace_parts import split_trace
from psim_adapters.wireshark.tshark_probe_frames_adapter import (
    TsharkProbeFramesAdapter,
)
from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.model.artifact_paths import get_probe_report_path
from psim_core.model.errors import ToolError
from psim_core.model.node_type_rules import NODE_TYPE_RULES_FILE, NodeTypeRules
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_keys_adapter import FakeKeysAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.pipeline_samples import INPUTS

pytestmark = pytest.mark.integration

GOLDEN = sorted((ROOT / "test/golden").rglob("*.pcapng"))
NODE_RULES = read_input_file(
    ROOT / "content" / NODE_TYPE_RULES_FILE, NodeTypeRules
)
WHOLE = PartSizes(undivided_frames=10**9)
SMALL = PartSizes(
    undivided_frames=0, range_frames=60, connection_bytes=60_000, overlap=20
)
VXLAN_PORT = 4789
A, B, C = "192.0.2.1", "192.0.2.2", "192.0.2.3"
NOISE = build_ipv4(A, B, build_udp(4000, 9, b"noise"))
COMMAND = build_ngap_frame(
    [build_ngap_downlink(1, build_security_mode_command(0, algorithms=0x22))]
)


def _allow(count: int, directory: Path) -> DecodingProcesses:
    return DecodingProcesses(count, TemporaryArea(directory / "temporary"))


def _get_key_log(trace: Path) -> bytes | None:
    return KEY_LOG.read_bytes() if trace == TRACE_TLS else None


def _decode(
    trace: Path, sizes: PartSizes, key_log: bytes | None = None
) -> list[ProbeFrame]:
    adapter = TsharkProbeFramesAdapter(_allow(2, trace.parent), sizes)
    return list(adapter.decode(trace, RULES, NODE_RULES.list_fields(), key_log))


def _probe(
    directory: Path, trace: Path, processes: int, sizes: PartSizes
) -> tuple[bytes, bytes]:
    """Run S2, and return the files of the report and of the draft."""
    directory.mkdir()
    traces, keys = FakeTracesAdapter(), FakeKeysAdapter()
    artifacts = FakeArtifactsAdapter(directory)
    traces.store(TRACE_ID, trace, [])
    key_log = _get_key_log(trace)
    if key_log is not None:
        keys.store("k-1", key_log)
    use_case = ProbeTraceUseCase(
        TsharkProbeFramesAdapter(_allow(processes, directory), sizes),
        traces,
        artifacts,
        keys,
        RULES,
        NODE_RULES,
        INPUTS.tools.wireshark,
    )
    key, _ = use_case.execute(TRACE_ID, () if key_log is None else ("k-1",))
    return (
        artifacts.retrieve(get_probe_report_path(TRACE_ID, key)),
        use_case.retrieve_draft(TRACE_ID, key).to_json(),
    )


def _write_trace(directory: Path, packets: Sequence[bytes]) -> Path:
    path = directory / "trace.pcapng"
    path.write_bytes(build_pcapng(packets))
    return path


def _fits(trace: Path, sizes: PartSizes) -> bool:
    """Tell whether S2 can use the parts of the trace."""
    directory = trace.parent / "parts"
    directory.mkdir()
    return (
        read_parts(
            ProbeFrameReader(RULES, (), None),
            split_trace(trace, directory, read_lanes(trace, sizes)),
            _allow(2, trace.parent),
        )
        is not None
    )


def _tcp(port: int, target: str = B, sequence: int = 1) -> bytes:
    # The start of an HTTP/2 connection, so that S2 reports it.
    preface = b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n" + bytes([0, 0, 0, 4, 0])
    data = build_tcp(port, 7777, sequence, preface + bytes(4))
    return build_ipv4(A, target, data, TCP)


def _icmp_error(packet: bytes) -> bytes:
    return build_ipv4(B, A, bytes([3, 1, 0, 0, 0, 0, 0, 0]) + packet, ICMP)


def _put_in_ip(packet: bytes) -> bytes:
    return build_ipv4("10.0.0.1", "10.0.0.2", packet, IP_IN_IP)


def _put_in_vxlan(packet: bytes) -> bytes:
    header = struct.pack(">II", 0x08000000, 1 << 8) + bytes(12) + b"\x08\x00"
    return build_ipv4(
        "10.0.0.1", "10.0.0.2", build_udp(4000, VXLAN_PORT, header + packet)
    )


def _cipher(sequence: int) -> bytes:
    return build_ngap_downlink(1, build_ciphered_nas(sequence))


@pytest.mark.parametrize(
    "trace", GOLDEN, ids=lambda path: str(path.parent.relative_to(ROOT))
)
def test_given_golden_trace_when_read_in_parts_then_same_frames(
    trace: Path, tmp_path: Path
) -> None:
    path = tmp_path / trace.name
    path.symlink_to(trace)
    key_log = _get_key_log(trace)

    assert _decode(path, SMALL, key_log) == _decode(path, WHOLE, key_log)


@pytest.mark.parametrize(
    "name",
    [
        "lab/4g/3a",
        "lab/5g/3a",
        "long/4g/three-ues",
        "long/5g/three-ues",
        "long/5g/sbi-tls",
    ],
)
def test_given_number_of_processes_when_probed_then_same_files(
    name: str, tmp_path: Path
) -> None:
    (trace,) = (ROOT / "test/golden" / name).glob("*.pcapng")

    whole = _probe(tmp_path / "whole", trace, 1, WHOLE)

    for count in (1, 2, 4):
        assert _probe(tmp_path / str(count), trace, count, SMALL) == whole


@pytest.mark.parametrize(
    ("packets", "fits"),
    [
        pytest.param(
            [
                COMMAND,
                *build_ngap_fragments(_cipher(1), tsn=2),
                NOISE,
                build_ngap_frame([_cipher(2), _cipher(3)], tsn=4),
                COMMAND,
            ],
            True,
            id="fragments_and_repeated_chunk",
        ),
        pytest.param(
            [_tcp(1), _tcp(2), _icmp_error(_tcp(1)), _tcp(3, C), _tcp(2)],
            True,
            id="error_about_older_connection",
        ),
        pytest.param(
            [_tcp(1), _icmp_error(_tcp(2)), _tcp(3, C)],
            True,
            id="error_about_unseen_connection",
        ),
        pytest.param(
            [_tcp(1), _icmp_error(_tcp(2)), _tcp(3, C), _tcp(2)],
            False,
            id="error_before_connection",
        ),
        pytest.param(
            [_tcp(1), _put_in_ip(_tcp(2)), _tcp(3, C)],
            True,
            id="connection_in_ip_tunnel",
        ),
        pytest.param(
            [_tcp(1), _put_in_ip(_tcp(1)), _tcp(3, C)],
            False,
            id="connection_in_and_outside_tunnel",
        ),
        pytest.param(
            [NOISE, _put_in_vxlan(_tcp(1)), _tcp(3, C)],
            False,
            id="connection_in_udp_tunnel",
        ),
        pytest.param(
            [NOISE, _put_in_ip(COMMAND), _put_in_ip(COMMAND)],
            True,
            id="association_in_ip_tunnel",
        ),
        pytest.param(
            [NOISE, COMMAND, _put_in_ip(COMMAND)],
            False,
            id="association_in_and_outside_tunnel",
        ),
    ],
)
def test_given_packets_when_read_in_parts_then_same_frames(
    packets: list[bytes], *, fits: bool, tmp_path: Path
) -> None:
    trace = _write_trace(tmp_path, packets)
    sizes = PartSizes(0, range_frames=2, connection_bytes=1, overlap=1)

    whole = _decode(trace, WHOLE)

    assert whole
    assert _fits(trace, sizes) == fits
    assert _decode(trace, sizes) == whole


def test_given_part_that_tshark_cannot_read_when_probed_then_error(
    tmp_path: Path,
) -> None:
    trace = _write_trace(tmp_path, [COMMAND] * 3)
    parts = split_trace(
        trace, tmp_path, read_lanes(trace, PartSizes(0, range_frames=1))
    )
    parts[1].path.write_bytes(b"damaged")

    with pytest.raises(ToolError, match="did not read each frame"):
        read_parts(
            ProbeFrameReader(RULES, (), None), parts, _allow(2, tmp_path)
        )
