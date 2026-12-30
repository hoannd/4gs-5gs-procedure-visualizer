import gzip
from collections.abc import Sequence
from pathlib import Path
from tempfile import gettempdir

import pytest

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.input_files import read_decoding_rules
from psim_adapters.test.capture_files import (
    TCP,
    build_ipv4,
    build_ipv6,
    build_pcap,
    build_tcp,
    build_udp,
    split_ipv4,
    split_ipv6,
)
from psim_adapters.test.worker.golden_traces import (
    ROOT,
    RULES,
    TRACE_4G,
    TRACE_5G,
)
from psim_adapters.wireshark.pcapng_reader import read_frames
from psim_adapters.wireshark.programs import run_program
from psim_adapters.wireshark.wireshark_captures_adapter import (
    WiresharkCapturesAdapter,
)
from psim_core.intake.clock_alignment import PointClock, align_clocks
from psim_core.intake.usecases.ingest_trace_use_case import (
    IngestTraceUseCase,
    UploadedFile,
)
from psim_core.model.artifact_paths import get_ingest_report_path
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import CapturedFrame, compute_trace_id
from psim_core.model.trace_reports import IngestReport
from psim_core.model.vocabulary import TraceClass
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)

pytestmark = pytest.mark.integration

DROP = RULES.user_plane.drop
MESSAGE_FIELDS = read_decoding_rules(ROOT / "content").list_udp_numbers()
GTP_PORT = 2152
GTP_CONTROL_PORT = 2123
USER_DATA = b"PRIVATE-DATA-OF-A-USER--"
G_PDU = 255
END_MARKER = 254
AREA = TemporaryArea(Path(gettempdir(), "psim-test"))


def _merge(
    *files: Path, offsets_ns: Sequence[int] = ()
) -> tuple[list[CapturedFrame], tuple[int, ...], bytes]:
    adapter = WiresharkCapturesAdapter(AREA)
    with adapter.merge(files, offsets_ns or [0] * len(files), DROP) as merged:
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
    adapter = WiresharkCapturesAdapter(AREA)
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

    assert WiresharkCapturesAdapter(AREA).count_packets(copy) == 410
    assert compute_trace_id(_merge(copy)[0]) == compute_trace_id(
        _merge(TRACE_4G)[0]
    )


def test_given_end_marker_when_merged_then_kept(tmp_path: Path) -> None:
    user_packet = build_ipv4("10.0.0.1", "10.0.0.2", build_udp(1, 2, b"user"))
    marker = _build_gtp(END_MARKER)
    path = tmp_path / "gtp.pcap"
    path.write_bytes(build_pcap([_build_gtp(G_PDU, user_packet), marker]))

    assert [frame.data for frame in _merge(path)[0]] == [marker]


@pytest.mark.parametrize("version", [4, 6])
@pytest.mark.parametrize("lost", [None, 0, 1, 3])
def test_given_user_packet_in_fragments_when_merged_then_no_byte_is_left(
    version: int, lost: int | None, tmp_path: Path
) -> None:
    user_packet = build_ipv4(
        "10.0.0.1", "10.0.0.2", build_udp(1, 2, USER_DATA * 20)
    )
    head = bytes([0x30, G_PDU]) + len(user_packet).to_bytes(2) + bytes(4)
    echo = bytes([0x40, 1, 0, 204, 0, 0, 9, 0, 3, 0, 196, 0]) + bytes(196)
    parts = []
    for number, (port, data) in enumerate(
        ((GTP_PORT, head + user_packet), (GTP_CONTROL_PORT, echo))
    ):
        payload = build_udp(port, port, data)
        if version == 4:
            packet = build_ipv4(
                "192.0.2.1", "192.0.2.2", payload, identification=number
            )
            parts.append(split_ipv4(packet, 120))
        else:
            packet = build_ipv6("2001:db8::1", "2001:db8::2", payload)
            parts.append(split_ipv6(packet, 120, number))
    user, signalling = parts
    if lost is not None:
        del user[lost]
    path = tmp_path / "fragments.pcap"
    # The fragments of the user come in both orders.
    path.write_bytes(build_pcap([*user[::-1], *signalling, *user]))

    frames = [frame.data for frame in _merge(path)[0]]

    assert len(signalling) > 1
    assert frames == signalling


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
        WiresharkCapturesAdapter(AREA).count_packets(path)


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


OFFSET_US = 750_000
TRAVEL_US = 300


def _build_packets(hop_limit: int) -> list[bytes]:
    """Build TCP and GTPv2-C packets, as one of two points sees them."""
    packets = []
    for number in range(20):
        # Many systems send UDP packets with the number 0 in their IP header.
        echo = bytes([0x40, 1, 0, 9]) + number.to_bytes(3) + bytes([0, 3, 0, 1])
        echo += bytes([0, number])
        packets += [
            build_ipv4(
                "192.0.2.1",
                "192.0.2.2",
                build_tcp(40000, 7777, 1000 + number * 4, b"data"),
                TCP,
                identification=number,
                hop_limit=hop_limit,
            ),
            build_ipv4(
                "192.0.2.2",
                "192.0.2.1",
                build_udp(2123, 2123, echo),
                identification=0,
                hop_limit=hop_limit,
            ),
        ]
    return packets


@pytest.fixture
def two_points(tmp_path: Path) -> tuple[Path, Path]:
    """Return captures of the same packets. The second clock is ahead."""
    times = [10**12 + number * 5_000 for number in range(40)]
    first, second = tmp_path / "first.pcap", tmp_path / "second.pcap"
    first.write_bytes(build_pcap(_build_packets(64), times_us=times))
    second.write_bytes(
        build_pcap(
            # The second point lost some packets.
            _build_packets(63)[6:],
            times_us=[
                time + OFFSET_US + TRAVEL_US + (number % 3) * 10
                for number, time in enumerate(times)
            ][6:],
        )
    )
    return first, second


def _estimate_clock(first: Path, second: Path) -> PointClock:
    adapter = WiresharkCapturesAdapter(AREA)
    marks = {
        name: adapter.read_marks(path, MESSAGE_FIELDS)
        for name, path in (("first", first), ("second", second))
    }
    return align_clocks(marks, {})["second"]


def test_given_content_when_read_then_numbers_of_udp_messages() -> None:
    assert MESSAGE_FIELDS == ("gtpv2.seq", "pfcp.seqno")


def test_given_clock_750_ms_ahead_when_estimated_then_error_below_1_ms(
    two_points: tuple[Path, Path],
) -> None:
    clock = _estimate_clock(*two_points)

    assert clock.common_packets == 34
    assert abs(clock.offset_ns - OFFSET_US * 1000) < 10**6


def test_given_two_orders_when_ingested_then_one_trace_with_true_times(
    two_points: tuple[Path, Path], tmp_path: Path
) -> None:
    uploads = [
        UploadedFile(point, path)
        for point, path in zip(("ran", "core"), two_points, strict=True)
    ]
    trace_ids = []
    for name, files in (("a", uploads), ("b", uploads[::-1])):
        traces = FilesystemTracesAdapter(tmp_path / name)
        artifacts = FilesystemArtifactsAdapter(tmp_path / name)
        use_case = IngestTraceUseCase(
            WiresharkCapturesAdapter(AREA),
            traces,
            FakeCatalogEntriesAdapter(),
            artifacts,
            RULES.user_plane,
            MESSAGE_FIELDS,
        )
        trace_id = use_case.execute(files, TraceClass.LAB).identifier
        trace_ids.append(trace_id)
        report = IngestReport.from_json(
            artifacts.retrieve(get_ingest_report_path(trace_id))
        )
        # The point "core" comes first, so its fast clock is the reference.
        core, ran = report.files
        assert (core.capture_point, core.clock_offset_ns) == ("core", 0)
        assert abs(ran.clock_offset_ns + OFFSET_US * 1000) < 10**6
        # Each packet stands beside its copy, not 750 ms away from it.
        frames = list(read_frames(traces.retrieve(trace_id)))
        assert len(frames) == 74
        assert frames[-1].ts_ns - frames[-2].ts_ns < 10**6

    assert trace_ids[0] == trace_ids[1]


def test_given_clock_offset_when_merged_then_times_are_exact(
    two_points: tuple[Path, Path],
) -> None:
    before = _merge(two_points[1])[0]

    after = _merge(two_points[1], offsets_ns=[750_310_000])[0]

    assert [f.ts_ns - 750_310_000 for f in before] == [f.ts_ns for f in after]
    assert [f.data for f in before] == [f.data for f in after]


@pytest.mark.parametrize("offset_ns", [1, -1_500_000_001])
def test_given_nanoseconds_when_clock_corrected_then_none_is_lost(
    offset_ns: int,
) -> None:
    frames, _, _ = _merge(TRACE_4G, offsets_ns=[offset_ns])

    assert frames[0].ts_ns == 1798200402346427793 - offset_ns


def test_given_lab_trace_when_compared_with_itself_then_no_offset() -> None:
    clock = _estimate_clock(TRACE_5G, TRACE_5G)

    assert clock.offset_ns == 0
    assert clock.common_packets > 100


def test_given_two_labs_when_compared_then_no_common_packet() -> None:
    assert _estimate_clock(TRACE_4G, TRACE_5G).common_packets == 0
