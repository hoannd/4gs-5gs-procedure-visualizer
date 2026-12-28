import gzip
from pathlib import Path

import pytest

from psim_adapters.test.capture_files import (
    build_ipv4,
    build_pcap,
    build_udp,
)
from psim_adapters.test.worker.golden_traces import RULES, TRACE_4G, TRACE_5G
from psim_adapters.wireshark.programs import run_program
from psim_adapters.wireshark.wireshark_captures_adapter import (
    WiresharkCapturesAdapter,
)
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import CapturedFrame, compute_trace_id

pytestmark = pytest.mark.integration

DROP = RULES.user_plane.drop
GTP_PORT = 2152
G_PDU = 255
END_MARKER = 254


def _merge(*files: Path) -> tuple[list[CapturedFrame], tuple[int, ...], bytes]:
    adapter = WiresharkCapturesAdapter()
    with adapter.merge(files, DROP) as merged:
        return (
            list(adapter.read_frames(merged.path)),
            merged.interface_counts,
            merged.path.read_bytes(),
        )


def _build_gtp(message_type: int, payload: bytes = b"") -> bytes:
    head = bytes([0x30, message_type]) + len(payload).to_bytes(2)
    data = head + (1).to_bytes(4) + payload
    return build_ipv4(
        "192.0.2.1", "192.0.2.2", build_udp(GTP_PORT, GTP_PORT, data)
    )


def test_given_lab_trace_when_merged_then_only_user_packets_are_gone() -> None:
    adapter = WiresharkCapturesAdapter()
    assert adapter.count_packets(TRACE_4G) == 410

    frames, interface_counts, _ = _merge(TRACE_4G)

    # The four pings make 16 packets on S1-U and S5.
    assert len(frames) == 394
    assert interface_counts == (1,)
    # The times keep their nanoseconds.
    assert frames[0].ts_ns == 1798200402346427793


def test_given_same_files_when_merged_twice_then_same_bytes() -> None:
    first, second = (_merge(TRACE_4G, TRACE_5G) for _ in range(2))

    assert first == second
    assert first[1] == (1, 1)
    assert {frame.interface_id for frame in first[0]} == {0, 1}


def test_given_two_points_with_one_name_when_merged_then_stay_apart() -> None:
    # Without `-I none`, mergecap makes one interface of the two.
    frames, interface_counts, _ = _merge(TRACE_4G, TRACE_4G)

    assert interface_counts == (1, 1)
    assert {frame.interface_id for frame in frames[:2]} == {0, 1}


@pytest.mark.parametrize("file_format", ["nsecpcap", "gzip"])
def test_given_other_container_when_merged_then_same_trace_id(
    file_format: str, tmp_path: Path
) -> None:
    copy = tmp_path / "copy"
    if file_format == "gzip":
        copy.write_bytes(gzip.compress(TRACE_4G.read_bytes()))
    else:
        run_program(["editcap", "-F", file_format, str(TRACE_4G), str(copy)])

    assert WiresharkCapturesAdapter().count_packets(copy) == 410
    assert compute_trace_id(_merge(copy)[0]) == compute_trace_id(
        _merge(TRACE_4G)[0]
    )


def test_given_end_marker_when_merged_then_kept(tmp_path: Path) -> None:
    user_packet = build_ipv4("10.0.0.1", "10.0.0.2", build_udp(1, 2, b"user"))
    marker = _build_gtp(END_MARKER)
    path = tmp_path / "gtp.pcap"
    path.write_bytes(build_pcap([_build_gtp(G_PDU, user_packet), marker]))

    assert [frame.data for frame in _merge(path)[0]] == [marker]


def test_given_cut_packets_when_merged_then_both_lengths(
    tmp_path: Path,
) -> None:
    packet = build_ipv4("192.0.2.1", "192.0.2.2", build_udp(1, 2, bytes(100)))
    path = tmp_path / "cut.pcap"
    path.write_bytes(build_pcap([packet], cut_at=60))

    (frame,) = _merge(path)[0]
    assert (len(frame.data), frame.original_length) == (60, 128)


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(b"no capture file\n", id="text"),
        pytest.param(b"", id="empty"),
        pytest.param(TRACE_4G.read_bytes()[:30000], id="cut_file"),
    ],
)
def test_given_wrong_file_when_counted_then_refused(
    data: bytes, tmp_path: Path
) -> None:
    path = tmp_path / "wrong.pcap"
    path.write_bytes(data)

    with pytest.raises(InputDataError, match=r"wrong\.pcap"):
        WiresharkCapturesAdapter().count_packets(path)


def test_given_file_with_keys_when_merged_then_refused(tmp_path: Path) -> None:
    key_log = tmp_path / "keys.log"
    key_log.write_text(f"CLIENT_RANDOM {'0' * 64} {'1' * 96}\n")
    path = tmp_path / "secret.pcapng"
    run_program(
        [
            "editcap",
            "--inject-secrets",
            f"tls,{key_log}",
            str(TRACE_4G),
            str(path),
        ]
    )

    with pytest.raises(InputDataError, match="decryption keys"):
        _merge(path)
