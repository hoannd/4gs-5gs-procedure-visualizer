"""Rules and frames for the tests of the stage Probe, with free names."""

from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.trace_reports import Transport

RULES = ProbeRules.from_document(
    {
        "schema_version": 1,
        "user_plane": {"name": "drop-user", "drop": "user"},
        "preferences": {},
        "decipher_preferences": {"nas.read_null": "TRUE"},
        "signalling": [
            {"name": "radio", "count_field": "radio.code"},
            {"name": "web", "count_field": "web.type"},
        ],
        "nas": [
            {
                "rat": "5gs",
                "ue_ref_prefix": "radio",
                "ue_id_fields": ["radio.core_id", "radio.node_id"],
                "header_field": "nas.header",
                "ciphered_headers": ["2", "4"],
                "message_type_field": "nas.type",
                "security_mode_command": "0x5d",
                "key_set_field": "nas.key_set",
                "request_key_set_fields": ["nas.key_set"],
                "temporary_id_fields": [
                    ["radio.group", "radio.tmsi"],
                    ["nas.group", "nas.tmsi"],
                ],
                "ciphering_field": "nas.enc",
                "ciphering_prefix": "NEA",
                "null_ciphering": "0",
                "integrity_field": "nas.int",
                "integrity_prefix": "NIA",
                "pdu_fields": ["nas.pdu", "nas.item_pdu"],
                "plain_starts": {"a2": "a1", "a4": "a3"},
            }
        ],
        "tls": {
            "record_field": "secure.record",
            "handshake_field": "secure.handshake",
            "client_hello": "1",
            "server_name_field": "secure.name",
        },
    }
)
NODE = Endpoint("192.0.2.1", 40000)
CORE = Endpoint("192.0.2.2", 38412)


def build_frame(  # noqa: PLR0913 - each has a normal value
    number: int,
    source: Endpoint = NODE,
    destination: Endpoint = CORE,
    *,
    stream: int | None = None,
    transport: Transport | None = None,
    is_opening: bool = False,
    is_decoded: bool = True,
    fields: dict[str, str] | None = None,
) -> ProbeFrame:
    """Build a frame. A space divides two values of one field."""
    default = Transport.SCTP if stream is None else Transport.TCP
    return ProbeFrame(
        number=number,
        transport=transport or default,
        source=source,
        destination=destination,
        stream=stream,
        is_opening=is_opening,
        has_payload=not is_opening,
        is_decoded=is_decoded and not is_opening,
        fields={
            name: tuple(values.split())
            for name, values in (fields or {}).items()
        },
    )
