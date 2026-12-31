import pytest

from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.decoding.probe_analysis import build_probe_report
from psim_core.model.errors import InputDataError
from psim_core.model.key_log import SecretLabels
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.trace_reports import ProbeReport, Transport
from psim_core.test.pipeline_samples import PROBE_INPUTS
from psim_core.test.probe_samples import CORE, NODE, RULES, build_frame

SERVER = Endpoint("192.0.2.9", 50000)


def _probe(
    *frames: ProbeFrame, secrets: SecretLabels | None = None
) -> ProbeReport:
    return build_probe_report(PROBE_INPUTS, RULES, frames, secrets or {})


def _nas(
    number: int, header: str, ids: str = "1/1", **fields: str
) -> ProbeFrame:
    core_id, node_id = ids.split("/")
    return build_frame(
        number,
        fields={
            "radio.core_id": core_id,
            "radio.node_id": node_id,
            "nas.header": header,
            **{name.replace("_", "."): value for name, value in fields.items()},
        },
    )


def _command(number: int, ids: str = "1/1", algorithm: str = "2") -> ProbeFrame:
    return _nas(
        number, "3 0", ids, nas_type="0x5d", nas_enc=algorithm, nas_int="2"
    )


def test_given_two_directions_when_probed_then_one_port_with_all() -> None:
    report = _probe(
        build_frame(1, fields={"radio.code": "4"}),
        build_frame(2, CORE, NODE, fields={"radio.code": "4 9"}),
        build_frame(3, CORE, NODE),
    )

    (protocol,) = report.protocols
    assert (protocol.protocol, protocol.transport) == ("radio", "sctp")
    assert (protocol.port, protocol.frames, protocol.messages) == (38412, 2, 3)
    assert report.unknown_ports == ()


def test_given_first_packet_when_probed_then_its_receiver_is_server() -> None:
    # The server has the higher port here, so a guess would be wrong.
    report = _probe(
        build_frame(1, NODE, SERVER, stream=0, is_opening=True),
        build_frame(2, SERVER, NODE, stream=0, fields={"web.type": "1"}),
    )

    assert [item.port for item in report.protocols] == [SERVER.port]
    assert (report.tls[0].client, report.tls[0].server) == (
        "192.0.2.1:40000",
        "192.0.2.9:50000",
    )


def test_given_reused_ports_when_probed_then_streams_stay_apart() -> None:
    report = _probe(
        build_frame(1, stream=0, fields={"web.type": "1"}),
        build_frame(2, stream=1, is_decoded=False),
    )

    assert [item.frames for item in report.protocols] == [1]
    assert [item.frames for item in report.unknown_ports] == [1]


def test_given_payload_that_nobody_reads_when_probed_then_port_is_named() -> (
    None
):
    unread = [build_frame(n, stream=4, is_decoded=False) for n in (1, 2)]
    # One frame that is read explains the other frames of its connection.
    read = [
        build_frame(3, stream=5, is_decoded=False),
        build_frame(4, stream=5, fields={"web.type": "1"}),
    ]
    empty = build_frame(5, stream=6, is_opening=True)

    report = _probe(*unread, *read, empty)

    (port,) = report.unknown_ports
    assert (port.transport, port.port, port.frames) == (
        Transport.TCP,
        CORE.port,
        2,
    )


def test_given_security_mode_command_when_probed_then_context_found() -> None:
    report = _probe(
        _nas(1, "0"),
        _command(2),
        _nas(3, "4"),
        _nas(4, "2 2"),
        build_frame(9, fields={"radio.code": "4"}),
    )

    (context,) = report.nas
    assert context.context == "nas-0001"
    assert context.ue_ref == "radio:1/1"
    assert (context.ciphering, context.integrity) == ("NEA2", "NIA2")
    assert (context.source, context.rat) == ("smc", "5gs")
    assert (context.first_frame, context.last_frame) == (2, 4)
    assert (context.ciphered, context.deciphered) == (3, 0)
    assert report.nas_without_context == 0


def test_given_second_command_when_probed_then_new_context_starts() -> None:
    report = _probe(
        _command(1),
        _nas(2, "2"),
        _command(3, ids="2/2", algorithm="1"),
        _command(4, algorithm="0"),
        _nas(5, "2"),
        _nas(6, "2"),
    )

    assert [
        (item.context, item.ue_ref, item.ciphering, item.ciphered)
        for item in report.nas
    ] == [
        ("nas-0001", "radio:1/1", "NEA2", 1),
        ("nas-0002", "radio:2/2", "NEA1", 0),
        ("nas-0003", "radio:1/1", "NEA0", 2),
    ]


def test_given_same_ids_at_other_node_when_probed_then_not_mixed() -> None:
    other = _nas(2, "2")
    moved = ProbeFrame(
        number=2,
        ts=other.ts,
        transport=other.transport,
        source=SERVER,
        destination=CORE,
        stream=None,
        is_opening=False,
        has_payload=True,
        is_decoded=True,
        fields=other.fields,
    )

    report = _probe(_command(1), moved)

    assert report.nas[0].ciphered == 0
    assert report.nas_without_context == 1


def test_given_two_ues_in_one_frame_when_probed_then_no_guess() -> None:
    mixed = build_frame(
        2,
        fields={
            "radio.core_id": "1 2",
            "radio.node_id": "1 2",
            "nas.header": "2 2",
        },
    )

    report = _probe(_command(1), mixed)

    assert report.nas[0].ciphered == 0
    assert report.nas_without_context == 2


def test_given_tls_when_probed_then_handshake_decides_state() -> None:
    hello = {
        "secure.record": "22",
        "secure.handshake": "1",
        "secure.name": "smf.example",
    }
    report = _probe(
        build_frame(1, stream=0, fields=hello),
        build_frame(
            2,
            CORE,
            NODE,
            stream=0,
            fields={"secure.record": "23", "secure.length": "9"},
        ),
        build_frame(
            3, stream=1, fields={"secure.record": "23", "secure.length": "9"}
        ),
        build_frame(4, stream=2, fields={"web.type": "1"}),
        build_frame(5, stream=3),
    )

    assert [(item.stream, item.state, item.sni) for item in report.tls] == [
        (0, "no_secret", "smf.example"),
        (1, "no_handshake", None),
        (2, "cleartext", None),
    ]
    # An absent value has no field in the file.
    assert b"null" not in report.to_json().partition(b'"tls"')[2]
    assert ProbeReport.from_json(report.to_json()) == report


def test_given_ipv6_when_endpoint_shown_then_port_is_clear() -> None:
    assert str(Endpoint("2001:db8::1", 7777)) == "[2001:db8::1]:7777"


OPENING = build_frame(1, stream=0, is_opening=True)
CLIENT_HELLO = build_frame(
    2,
    stream=0,
    fields={
        "secure.record": "22",
        "secure.handshake": "1",
        "secure.random": "aa",
        # A client offers all versions that it knows.
        "secure.new_version": "4 3",
    },
)
NEW_SERVER_HELLO = build_frame(
    3,
    CORE,
    NODE,
    stream=0,
    fields={
        "secure.record": "22",
        "secure.protected": "23 23",
        "secure.length": "9 9 9",
        "secure.handshake": "2",
        "secure.random": "bb",
        "secure.new_version": "4",
        "secure.version": "3",
    },
)
OLD_SERVER_HELLO = build_frame(
    3,
    CORE,
    NODE,
    stream=0,
    fields={
        "secure.record": "22",
        "secure.handshake": "2",
        "secure.version": "3",
    },
)
DATA = build_frame(
    4, stream=0, fields={"secure.record": "23", "secure.length": "9"}
)
READABLE = build_frame(
    4,
    stream=0,
    fields={"secure.record": "23", "secure.length": "9", "web.type": "1"},
)
ANSWER = build_frame(
    5,
    CORE,
    NODE,
    stream=0,
    fields={
        "secure.record": "23",
        "secure.protected": "23",
        "secure.length": "9",
        "web.type": "1",
    },
)


@pytest.mark.parametrize(
    ("frames", "labels", "version", "state", "reason"),
    [
        pytest.param(
            [OPENING, CLIENT_HELLO, NEW_SERVER_HELLO, READABLE, ANSWER],
            {"FIRST", "LAST"},
            "New",
            "decrypted",
            None,
            id="new_version",
        ),
        pytest.param(
            [OPENING, CLIENT_HELLO, NEW_SERVER_HELLO, READABLE],
            {"FIRST"},
            "New",
            "no_secret",
            "tls_no_secret",
            id="one_side_readable",
        ),
        pytest.param(
            [OPENING, CLIENT_HELLO, OLD_SERVER_HELLO, READABLE],
            {"ONLY"},
            "Old",
            "decrypted",
            None,
            id="old_version",
        ),
        pytest.param(
            [DATA],
            {"ONLY"},
            None,
            "no_handshake",
            "tls_no_handshake",
            id="late",
        ),
        pytest.param(
            [OPENING, OLD_SERVER_HELLO, DATA],
            {"ONLY"},
            "Old",
            "no_handshake",
            "tls_no_client_hello",
            id="lost_client_hello",
        ),
        pytest.param(
            [OPENING, CLIENT_HELLO, OLD_SERVER_HELLO, DATA],
            set(),
            "Old",
            "no_secret",
            "tls_no_secret",
            id="no_line",
        ),
        pytest.param(
            [OPENING, CLIENT_HELLO, NEW_SERVER_HELLO, DATA],
            {"FIRST"},
            "New",
            "no_secret",
            "tls_no_secret",
            id="secrets_of_handshake_only",
        ),
        pytest.param(
            [OPENING, CLIENT_HELLO, OLD_SERVER_HELLO, DATA],
            {"ONLY"},
            "Old",
            "failed",
            "tls_verify_failed",
            id="secret_opens_nothing",
        ),
        pytest.param(
            [OPENING, CLIENT_HELLO, OLD_SERVER_HELLO],
            {"ONLY"},
            "Old",
            "decryptable",
            None,
            id="no_data",
        ),
    ],
)
def test_given_key_log_when_probed_then_state_has_reason(
    frames: list[ProbeFrame],
    labels: set[str],
    version: str | None,
    state: str,
    reason: str | None,
) -> None:
    (item,) = _probe(*frames, secrets={"aa": frozenset(labels)}).tls

    assert (item.version, item.state, item.reason) == (version, state, reason)


def test_given_nas_without_carrier_when_rules_are_read_then_refused() -> None:
    document = RULES.model_dump(mode="json")
    document["nas"][0]["ue_ref_prefix"] = "unknown"

    with pytest.raises(InputDataError, match="nas_carrier"):
        ProbeRules.from_document(document)


def test_given_data_after_a_pause_when_probed_then_two_activities() -> None:
    data = {"secure.record": "23", "secure.length": "9"}
    times = (0, 400_000_000, 1_300_000_000, 9_000_000_000)

    report = _probe(
        # A record of the handshake is no data.
        build_frame(
            1,
            stream=0,
            ts=0,
            fields={"secure.record": "22", "secure.length": "9"},
        ),
        *(
            build_frame(number, stream=0, ts=ts, fields=data)
            for number, ts in enumerate(times, start=2)
        ),
    )

    (item,) = report.tls
    assert item.interface == "Web"
    assert [
        (part.first_ts, part.last_ts, part.frames)
        for part in item.activity or ()
    ] == [(0, times[2], 3), (times[3], times[3], 1)]


def test_given_records_with_data_when_probed_then_only_they_count() -> None:
    report = _probe(
        # The first two records are in clear text, and the others are closed.
        build_frame(
            1,
            stream=0,
            fields={
                "secure.record": "22 20",
                "secure.protected": "23 23",
                "secure.length": "155 1 32 430",
            },
        ),
        build_frame(
            2,
            stream=0,
            fields={"secure.record": "21 23", "secure.length": "2 50"},
        ),
    )

    (activity,) = report.tls[0].activity or ()
    assert (activity.records, activity.size) == (3, 32 + 430 + 50)


def test_given_clear_connection_when_probed_then_no_activity() -> None:
    report = _probe(build_frame(1, stream=0, fields={"web.type": "1"}))

    (item,) = report.tls
    assert (item.interface, item.activity) == (None, None)
