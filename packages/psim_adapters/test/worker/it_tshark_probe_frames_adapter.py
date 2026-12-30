from collections import Counter
from pathlib import Path
from tempfile import gettempdir

import pytest

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.test.capture_files import (
    ICMP,
    IP_IN_IP,
    build_ciphered_nas,
    build_ipv4,
    build_ipv6,
    build_ngap_downlink,
    build_ngap_frame,
    build_pcapng,
    build_security_mode_command,
    build_udp,
)
from psim_adapters.test.worker.golden_traces import (
    KEY_LOG,
    RULES,
    TRACE_4G,
    TRACE_5G,
    TRACE_TLS,
    load_checklist,
)
from psim_adapters.wireshark.part_decoding import DecodingProcesses
from psim_adapters.wireshark.programs import run_program
from psim_adapters.wireshark.tshark_fields import read_field_rows
from psim_adapters.wireshark.tshark_probe_frames_adapter import (
    TsharkProbeFramesAdapter,
)
from psim_core.decoding.nas_contexts import NASContexts
from psim_core.decoding.probe_analysis import build_probe_report
from psim_core.model.errors import ToolError
from psim_core.model.key_log import read_secret_labels
from psim_core.model.run_records import TLSConnectionReport, TLSReason, TLSState
from psim_core.model.trace_reports import ProbeReport
from psim_core.test.pipeline_samples import PROBE_INPUTS

pytestmark = pytest.mark.integration

PROCESSES = DecodingProcesses(2, TemporaryArea(Path(gettempdir(), "psim-test")))


def _probe(trace: Path, key_log: bytes | None = None) -> ProbeReport:
    frames = TsharkProbeFramesAdapter(PROCESSES).decode(
        trace, RULES, key_log=key_log
    )
    secrets = {} if key_log is None else read_secret_labels(key_log)
    return build_probe_report(PROBE_INPUTS, RULES, frames, secrets)


@pytest.mark.parametrize(
    ("trace", "ports"),
    [
        (
            TRACE_4G,
            {
                "diameter": ("sctp", 3868),
                "gtpv2": ("udp", 2123),
                "pfcp": ("udp", 8805),
                "s1ap": ("sctp", 36412),
            },
        ),
        (
            TRACE_5G,
            {
                "http2": ("tcp", 7777),
                "ngap": ("sctp", 38412),
                "pfcp": ("udp", 8805),
            },
        ),
    ],
)
def test_given_lab_trace_when_probed_then_protocols_fit_checklist(
    trace: Path, ports: dict[str, tuple[str, int]]
) -> None:
    report = _probe(trace)

    # The trace has packets of the users too. S1 has not run here.
    found = {i.protocol: i for i in report.protocols if i.protocol != "gtp"}
    assert {
        name: (item.transport.value, item.port) for name, item in found.items()
    } == ports
    assert {
        name: (item.frames, item.messages) for name, item in found.items()
    } == {
        name: (item["frames"], item["pdus"])
        for name, item in load_checklist(trace)["protocols"].items()
    }
    assert report.unknown_ports == ()
    assert report.nas_without_context == 0


@pytest.mark.parametrize(
    ("trace", "ue_ref", "ciphering", "integrity", "ciphered"),
    [
        (TRACE_4G, "s1ap:1/1", "EEA0", "EIA2", 7),
        (TRACE_5G, "ngap:1/1", "NEA0", "NIA2", 6),
    ],
)
def test_given_lab_trace_when_probed_then_algorithms_fit_handover_sheet(
    trace: Path, ue_ref: str, ciphering: str, integrity: str, ciphered: int
) -> None:
    (context,) = _probe(trace).nas

    assert context.ue_ref == ue_ref
    assert (context.ciphering, context.integrity) == (ciphering, integrity)
    assert context.ciphered == ciphered


def test_given_lab_trace_when_probed_then_sbi_is_cleartext() -> None:
    connections = _probe(TRACE_5G).tls

    assert connections
    assert {item.state.value for item in connections} == {"cleartext"}
    assert {item.server.rpartition(":")[2] for item in connections} == {"7777"}


def test_given_trace_without_start_when_probed_then_port_is_unknown(
    tmp_path: Path,
) -> None:
    # Without the start of a connection, tshark cannot find HTTP/2 in it.
    late = tmp_path / "late.pcapng"
    run_program(["editcap", "-r", str(TRACE_5G), str(late), "500-867"])

    report = _probe(late)

    assert [(i.transport.value, i.port) for i in report.unknown_ports] == [
        ("tcp", 7777)
    ]


def test_given_tunnel_and_icmp_error_when_decoded_then_right_addresses(
    tmp_path: Path,
) -> None:
    inner = build_ipv4("192.0.2.1", "192.0.2.2", build_udp(40000, 9, b"data"))
    tunnel = build_ipv4("10.0.0.1", "10.0.0.2", inner, IP_IN_IP)
    error = bytes([3, 3, 0, 0, 0, 0, 0, 0]) + inner
    unreachable = build_ipv4("192.0.2.2", "192.0.2.1", error, ICMP)
    ipv6 = build_ipv6("2001:db8::1", "2001:db8::2", build_udp(1, 2, b"data"))
    path = tmp_path / "packets.pcapng"
    path.write_bytes(build_pcapng([tunnel, unreachable, ipv6]))

    frames = list(TsharkProbeFramesAdapter(PROCESSES).decode(path, RULES))

    assert [(f.number, str(f.source), str(f.destination)) for f in frames] == [
        (1, "192.0.2.1:40000", "192.0.2.2:9"),
        (3, "[2001:db8::1]:1", "[2001:db8::2]:2"),
    ]


def test_given_two_ues_in_one_frame_when_probed_then_each_has_its_nas(
    tmp_path: Path,
) -> None:
    first = build_security_mode_command(0, algorithms=0x22)
    second = build_security_mode_command(0, algorithms=0x12)
    commands = [build_ngap_downlink(1, first), build_ngap_downlink(2, second)]
    others = [
        build_ngap_downlink(ue, build_ciphered_nas(sequence))
        for ue, sequence in ((2, 1), (1, 1), (2, 2))
    ]
    path = tmp_path / "two.pcapng"
    path.write_bytes(
        build_pcapng(
            [build_ngap_frame(commands), build_ngap_frame(others, tsn=3)]
        )
    )

    report = _probe(path)

    assert [(i.ue_ref, i.ciphering, i.ciphered) for i in report.nas] == [
        ("ngap:1/1", "NEA2", 1),
        ("ngap:2/2", "NEA1", 2),
    ]
    assert report.nas_without_context == 0


def test_given_ciphered_bytes_like_command_when_read_then_no_new_context(
    tmp_path: Path,
) -> None:
    command = build_security_mode_command(0, algorithms=0x22)
    # Header type 2, and below it bytes that look like a command with NEA0.
    guess = build_security_mode_command(1, algorithms=0x02)
    guess = guess[:1] + b"\x02" + guess[2:]
    path = tmp_path / "guess.pcapng"
    path.write_bytes(
        build_pcapng(
            [
                build_ngap_frame([build_ngap_downlink(1, command)]),
                build_ngap_frame(
                    [
                        build_ngap_downlink(1, guess),
                        build_ngap_downlink(1, build_ciphered_nas(2)),
                    ],
                    tsn=2,
                ),
            ]
        )
    )
    rules = RULES.build_decipher_rules()
    contexts = NASContexts(rules.nas)

    frames = list(TsharkProbeFramesAdapter(PROCESSES).decode(path, rules))
    for frame in frames:
        contexts.add(frame)

    # tshark reads the command, so the test is about the code of PSIM.
    assert len(frames[1].messages) == 2
    (context,) = contexts.build_reports()
    assert (context.ciphering, context.ciphered) == ("NEA2", 2)


def test_given_command_sent_again_when_probed_then_one_context(
    tmp_path: Path,
) -> None:
    messages = [
        build_security_mode_command(0, algorithms=0x22),
        build_security_mode_command(1, algorithms=0x22),
        build_ciphered_nas(2),
        # A second capture point has the last command after the answer.
        build_security_mode_command(1, algorithms=0x22),
        build_ciphered_nas(3),
    ]
    path = tmp_path / "again.pcapng"
    path.write_bytes(
        build_pcapng(
            [
                build_ngap_frame([build_ngap_downlink(1, nas)], tsn=number)
                for number, nas in enumerate(messages, start=1)
            ]
        )
    )

    (context,) = _probe(path).nas

    assert (context.first_frame, context.last_frame) == (1, 5)
    assert context.ciphered == 2


def test_given_unknown_field_when_decoded_then_tool_error() -> None:
    tls = RULES.tls.model_copy(update={"record_field": "tls.no_such_field"})
    rules = RULES.model_copy(update={"tls": tls})

    with pytest.raises(ToolError, match="no_such_field"):
        list(TsharkProbeFramesAdapter(PROCESSES).decode(TRACE_4G, rules))


def _find_client_hellos() -> dict[int, tuple[int, str]]:
    """Return the frame and the client random of each TCP stream."""
    rows = read_field_rows(
        TRACE_TLS,
        ("frame.number", "tcp.stream", "tls.handshake.random"),
        ("-Y", f"tls.handshake.type == {RULES.tls.client_hello}"),
    )
    return {
        int(row["tcp.stream"][0]): (
            int(row["frame.number"][0]),
            row["tls.handshake.random"][0],
        )
        for row in rows
    }


def _find_first(report: ProbeReport, version: str) -> TLSConnectionReport:
    return next(item for item in report.tls if item.version == version)


def test_given_key_log_when_probed_then_both_versions_are_open() -> None:
    report = _probe(TRACE_TLS, KEY_LOG.read_bytes())

    assert Counter((i.version, i.state) for i in report.tls) == {
        ("TLS 1.2", TLSState.DECRYPTED): 4,
        ("TLS 1.3", TLSState.DECRYPTED): 20,
    }
    assert {item.reason for item in report.tls} == {None}
    found = {i.protocol: (i.frames, i.messages) for i in report.protocols}
    http2 = load_checklist(TRACE_TLS)["protocols"]["http2"]
    assert found["http2"] == (http2["frames"], http2["pdus"])


def test_given_no_key_log_when_probed_then_version_and_reason() -> None:
    report = _probe(TRACE_TLS)

    assert Counter((i.version, i.reason) for i in report.tls) == {
        ("TLS 1.2", TLSReason.NO_SECRET): 4,
        ("TLS 1.3", TLSReason.NO_SECRET): 20,
    }
    assert "http2" not in {item.protocol for item in report.protocols}


@pytest.mark.parametrize("version", ["TLS 1.2", "TLS 1.3"])
def test_given_lost_client_hello_when_probed_then_reason(
    version: str, tmp_path: Path
) -> None:
    key_log = KEY_LOG.read_bytes()
    stream = _find_first(_probe(TRACE_TLS, key_log), version).stream
    path = tmp_path / "lost.pcapng"
    frame, _ = _find_client_hellos()[stream]
    run_program(["editcap", str(TRACE_TLS), str(path), str(frame)])

    states = {i.stream: (i.state, i.reason) for i in _probe(path, key_log).tls}

    assert states.pop(stream) == (
        TLSState.NO_HANDSHAKE,
        TLSReason.NO_CLIENT_HELLO,
    )
    assert set(states.values()) == {(TLSState.DECRYPTED, None)}


def test_given_late_capture_when_probed_then_reason_is_missing_start(
    tmp_path: Path,
) -> None:
    path = tmp_path / "late.pcapng"
    run_program(["editcap", "-r", str(TRACE_TLS), str(path), "700-1271"])

    report = _probe(path, KEY_LOG.read_bytes())

    results = Counter((item.state, item.reason) for item in report.tls)
    assert results.keys() == {
        (TLSState.DECRYPTED, None),
        (TLSState.NO_HANDSHAKE, TLSReason.NO_HANDSHAKE),
    }


@pytest.mark.parametrize(
    ("version", "label"),
    [
        ("TLS 1.2", "CLIENT_RANDOM"),
        ("TLS 1.3", "CLIENT_TRAFFIC_SECRET_0"),
        ("TLS 1.3", "SERVER_TRAFFIC_SECRET_0"),
    ],
)
def test_given_missing_line_when_probed_then_reason_is_no_secret(
    version: str, label: str
) -> None:
    key_log = KEY_LOG.read_text(encoding="ascii")
    stream = _find_first(_probe(TRACE_TLS, key_log.encode()), version).stream
    _, client_random = _find_client_hellos()[stream]
    lines = key_log.splitlines(keepends=True)
    # The other direction of TLS 1.3 stays readable, and that is not enough.
    kept = [
        line
        for line in lines
        if not line.lower().startswith(f"{label} {client_random}".lower())
    ]
    assert len(kept) == len(lines) - 1

    report = _probe(TRACE_TLS, "".join(kept).encode())

    (item,) = (item for item in report.tls if item.stream == stream)
    assert (item.state, item.reason) == (
        TLSState.NO_SECRET,
        TLSReason.NO_SECRET,
    )


def test_given_wrong_secret_when_probed_then_failed() -> None:
    text = KEY_LOG.read_text(encoding="ascii")
    wrong = "".join(
        f"{line.rpartition(' ')[0]} {'0' * len(line.split()[2])}\n"
        for line in text.splitlines()
        if line and not line.startswith("#")
    )

    report = _probe(TRACE_TLS, wrong.encode())

    assert {(item.state, item.reason) for item in report.tls} == {
        (TLSState.FAILED, TLSReason.VERIFY_FAILED)
    }


def test_given_no_secrets_of_handshake_when_probed_then_messages_open() -> None:
    lines = KEY_LOG.read_bytes().splitlines(keepends=True)
    key_log = b"".join(line for line in lines if b"HANDSHAKE" not in line)

    report = _probe(TRACE_TLS, key_log)

    assert {item.state for item in report.tls} == {TLSState.DECRYPTED}
