"""Rules and frames for the tests of the stage Probe, with free names."""

from psim_core.decoding.ports.for_decoding_probe_frames import (
    Endpoint,
    ProbeFrame,
)
from psim_core.model.node_type_rules import NodeTypeRules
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
                "ciphered_headers": ["2", "4", "5"],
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
                "ciphered_starts": ["a2", "a4", "a5"],
            }
        ],
        "tls": {
            "interface": "Web",
            "record_field": "secure.record",
            "protected_field": "secure.protected",
            "length_field": "secure.length",
            "data_record": "23",
            "handshake_field": "secure.handshake",
            "client_hello": "1",
            "server_hello": "2",
            "random_field": "secure.random",
            "server_name_field": "secure.name",
            "version_fields": ["secure.new_version", "secure.version"],
            "versions": [
                {"value": "4", "name": "New", "secrets": ["FIRST", "LAST"]},
                {"value": "3", "name": "Old", "secrets": ["ONLY"]},
            ],
        },
    }
)


def _hint(text: str, *types: str) -> dict[str, object]:
    return {"types": list(types), "reason": {"vi": text, "en": text}}


NODE_RULES = NodeTypeRules.from_document(
    {
        "schema_version": 1,
        "connections": [
            {
                "field": "radio.code",
                "client": _hint("opens", "mast"),
                "server": _hint("accepts", "core"),
                "either": _hint("one end", "mast", "core"),
            }
        ],
        "messages": [
            {
                "when": {"web.path": "/shop-.*"},
                "receiver": _hint("gets shop", "shop"),
            },
            {
                "when": {"web.path": "/bank-.*"},
                "receiver": _hint("gets bank", "bank"),
            },
            {
                "when": {"ask.app": "7", "ask.code": "1|2"},
                "sender": _hint("asks", "core"),
                "receiver": _hint("is asked", "store"),
            },
        ],
        "chains": [
            {
                "when": {"tunnel.type": "32"},
                "first": _hint("starts", "core"),
                "middle": _hint("sends on", "gate"),
                "last": _hint("ends", "exit"),
            }
        ],
        "sessions": [
            {
                "when": {"plane.type": "50"},
                "receiver_by_sender": {
                    "gate": _hint("of gate", "gate"),
                    "shop": _hint("of shop", "worker"),
                },
                "lone": {
                    "present": "radio.code",
                    "absent": "tunnel.type",
                    "sender": _hint("lone sender", "shop"),
                    "receiver": _hint("lone receiver", "worker"),
                },
                "unknown": {
                    "sender": _hint("a sender", "shop", "gate"),
                    "receiver": _hint("a receiver", "worker", "gate"),
                },
            }
        ],
    }
)
NODE = Endpoint("192.0.2.1", 40000)
CORE = Endpoint("192.0.2.2", 38412)


def build_frame(  # noqa: PLR0913 - each has a normal value
    number: int,
    source: Endpoint = NODE,
    destination: Endpoint = CORE,
    *,
    ts: int | None = None,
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
        # Without a time, the frames follow each other by 1 ms.
        ts=number * 1_000_000 if ts is None else ts,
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
