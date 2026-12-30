from pathlib import Path

import pytest

from psim_adapters.test.capture_files import (
    ICMP,
    IP_IN_IP,
    build_ciphered_nas,
    build_ipv4,
    build_ipv6,
    build_ngap_downlink,
    build_ngap_frame,
    build_pcap,
    build_security_mode_command,
    build_udp,
)
from psim_adapters.test.worker.golden_traces import (
    RULES,
    TRACE_4G,
    TRACE_5G,
    load_checklist,
)
from psim_adapters.wireshark.programs import run_program
from psim_adapters.wireshark.tshark_probe_frames_adapter import (
    TsharkProbeFramesAdapter,
)
from psim_core.decoding.nas_contexts import NASContexts
from psim_core.decoding.probe_analysis import build_probe_report
from psim_core.model.errors import ToolError
from psim_core.model.trace_reports import ProbeReport
from psim_core.test.pipeline_samples import PROBE_INPUTS

pytestmark = pytest.mark.integration


def _probe(trace: Path) -> ProbeReport:
    frames = TsharkProbeFramesAdapter().decode(trace, RULES)
    return build_probe_report(PROBE_INPUTS, RULES, frames)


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
    path = tmp_path / "packets.pcap"
    path.write_bytes(build_pcap([tunnel, unreachable, ipv6]))

    frames = list(TsharkProbeFramesAdapter().decode(path, RULES))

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
    path = tmp_path / "two.pcap"
    path.write_bytes(
        build_pcap(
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
    path = tmp_path / "guess.pcap"
    path.write_bytes(
        build_pcap(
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

    frames = list(TsharkProbeFramesAdapter().decode(path, rules))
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
    path = tmp_path / "again.pcap"
    path.write_bytes(
        build_pcap(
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
        list(TsharkProbeFramesAdapter().decode(TRACE_4G, rules))
