"""Small messages, signatures and screens with names of no real protocol."""

import json
from collections.abc import Mapping
from typing import Any, Final

from psim_core.model import LinkRules, MessageRecord, TopologyMap
from psim_core.model.run_records import DecodeReport, TLSConnectionReport
from psim_core.model.scenario import BuiltScreen
from psim_core.model.signature import (
    CompositeSignature,
    SignatureFile,
    SimpleSignature,
)
from psim_core.test.pipeline_samples import INPUTS, PLAIN_MANIFEST

SECOND: Final = 1_000_000_000
START: Final = 1_796_117_400 * SECOND
RELEASE: Final[dict[str, Any]] = {
    "family": "4g/release",
    "start": {
        "any": [
            {"ref": "ask", "msg_type": "radio.Ask"},
            {"ref": "order", "msg_type": "radio.Order"},
        ]
    },
    "required": [{"ref": "order", "msg_type": "radio.Order"}],
    "expected": [
        {"ref": "req", "msg_type": "core.Request", "interface": "Core"},
        {
            "ref": "rsp",
            "msg_type": "core.Response",
            "interface": "Core",
            "after": "req",
        },
    ],
    "end": {
        "any": [{"ref": "done", "msg_type": "radio.Done", "after": "order"}]
    },
    "exclude": [{"msg_type": "radio.Goodbye"}],
    "window": "10s",
    "variants": [
        {
            "variant": "4g/3a",
            "signature": "4g/3a",
            "when": [
                {"present": "ask", "weight": 3},
                {"on": "ask", "where": {"cause": "idle"}, "weight": 2},
            ],
        },
        {
            "variant": "4g/3b",
            "signature": "4g/3b",
            "when": [{"absent": "ask", "weight": 3}],
        },
    ],
}


def build_message(
    frame: int, msg_type: str, *, at: float = 0, **changes: Any
) -> MessageRecord:
    """Build one message.

    Args:
        frame: The number of the frame.
        msg_type: The type. Its first part is the protocol.
        at: Seconds after the start of the trace.
        changes: Other fields of the record, as JSON values.
    """
    protocol = msg_type.partition(".")[0]
    on_radio = protocol == "radio"
    document = {
        "frame": frame,
        "sub": 0,
        "ts": START + round(at * SECOND),
        "transport": "sctp" if on_radio else "udp",
        "src_ip": "192.0.2.1",
        "dst_ip": "192.0.2.2",
        "src_port": 1000,
        "dst_port": 2000,
        "src_node": "Station" if on_radio else "Office",
        "dst_node": "Office" if on_radio else "Gate",
        "interface": "Radio" if on_radio else "Core",
        "protocol": protocol,
        "msg_type": msg_type,
        "kind": "indication",
        "cipher_state": "plain",
        "decode_quality": "full",
    }
    return MessageRecord.from_document(document | changes)


def build_release() -> list[MessageRecord]:
    """Build a normal release: five messages with one identifier."""
    ids = [{"kind": "link", "value": "7", "scope": "Office"}]
    back = {
        "src_ip": "192.0.2.2",
        "dst_ip": "192.0.2.1",
        "src_port": 2000,
        "dst_port": 1000,
    }
    down = {"src_node": "Office", "dst_node": "Station"}
    return [
        build_message(1, "radio.Ask", ids=ids, cause="idle"),
        build_message(
            2, "core.Request", at=0.1, ids=ids, kind="request", txn="5"
        ),
        build_message(
            3,
            "core.Response",
            at=0.2,
            kind="response",
            txn="5",
            **back,
            src_node="Gate",
            dst_node="Office",
        ),
        build_message(4, "radio.Order", at=0.3, ids=ids, **down),
        build_message(5, "radio.Done", at=0.4, ids=ids),
    ]


def build_signature(**changes: Any) -> SimpleSignature:
    """Build the signature of the release with other parts."""
    root = SignatureFile.model_validate_json(_to_json(RELEASE | changes)).root
    assert isinstance(root, SimpleSignature)
    return root


def build_chain(
    sequence: list[dict[str, Any]], **changes: Any
) -> CompositeSignature:
    """Build the signature `4g/both` of a chain of families."""
    document = {
        "family": "4g/both",
        "sequence": sequence,
        "variants": [{"variant": "4g/5a", "signature": "4g/5a"}],
    }
    root = SignatureFile.model_validate_json(_to_json(document | changes)).root
    assert isinstance(root, CompositeSignature)
    return root


def build_link_rules(**changes: Any) -> LinkRules:
    """Build one file with two rules: a subscriber, and a connection.

    Args:
        changes: Other fields for the rule of the subscriber.
    """
    subscriber = {
        "rule": "number",
        "kind": "shared_value",
        "left": {"adapter": "radio", "id": "number"},
        "right": {"adapter": "core", "id": "number"},
        "match": ["value"],
        "strength": "strong",
        "permanent": True,
    }
    connection = {
        "rule": "link",
        "kind": "addressed",
        "adapters": ["radio", "core"],
        "ids": ["link"],
        "strength": "strong",
    }
    return LinkRules.model_validate_json(
        _to_json([subscriber | changes, connection])
    )


def build_topology() -> TopologyMap:
    """Build the map of the three nodes of the messages."""
    return TopologyMap.from_document(
        {
            "schema_version": 1,
            "trace": INPUTS.trace_id,
            "nodes": [
                {"name": name, "type": kind, "addresses": [address]}
                for name, kind, address in (
                    ("Station", "station", "192.0.2.1"),
                    ("Office", "office", "192.0.2.2"),
                    ("Gate", ["gate", "store"], "192.0.2.3"),
                )
            ],
        }
    )


def build_connection(**changes: Any) -> TLSConnectionReport:
    """Build a TLS connection between Office and Gate that nobody can read."""
    document = {
        "stream": 1,
        "client": "192.0.2.2:40000",
        "server": "192.0.2.3:7777",
        "state": "no_secret",
        "reason": "tls_no_secret",
        "interface": "Core",
        "activity": [
            {"first_ts": START, "last_ts": START + SECOND // 5, "frames": 4}
        ],
    }
    return TLSConnectionReport.from_document(document | changes)


def build_decode_report(*connections: TLSConnectionReport) -> DecodeReport:
    """Build the report of S4 with these connections."""
    return DecodeReport.from_document(
        {
            "schema_version": 1,
            "manifest_id": PLAIN_MANIFEST.manifest_id,
            "nas": [],
            "tls": [item.model_dump(mode="json") for item in connections],
            "derived_trace": {"id": f"sha256:{'0' * 64}", "file": "x.pcapng"},
            "quality": {"frames": 5, "messages": 5, "malformed": 0},
        }
    )


def build_step(
    number: int, source: str, target: str, match: Any, **changes: Any
) -> dict[str, Any]:
    """Build a message step. A match of None makes a step without a trace."""
    on_radio = {source, target} <= {"station", "office"}
    step: dict[str, Any] = {
        "id": f"s{number}",
        "kind": "message",
        "label": {"vi": "x"},
        "from": source,
        "to": target,
        "interface": "Radio" if on_radio else "Core",
        "spec_ref": {"doc": "TS 23.401", "clause": "1"},
    }
    if match is None:
        step |= {"observable": False, "interface": "Air"}
    else:
        step |= {"match": match, "spec": "x"}
    return step | changes


RELEASE_STEPS: Final = (
    build_step(1, "station", "office", {"msg_type": "radio.Ask"}),
    build_step(2, "office", "gate", {"msg_type": "core.Request"}),
    build_step(3, "gate", "office", {"msg_type": "core.Response"}),
    build_step(4, "office", "station", {"msg_type": "radio.Order"}),
    build_step(5, "station", "phone", None),
    build_step(6, "station", "office", {"msg_type": "radio.Done"}),
)


def build_screen(*steps: Mapping[str, Any]) -> BuiltScreen:
    """Build a screen with these steps, or with those of the release."""
    return BuiltScreen.from_document(
        {
            "key": "main",
            "title": {"vi": "x"},
            "phases": [],
            "lifelines": [
                {
                    "key": key,
                    "label": key,
                    "type": key,
                    "group": "g",
                    "group_label": {"vi": "g"},
                    "collapsed": False,
                }
                for key in ("phone", "station", "office", "gate", "store")
            ],
            "steps": list(steps or RELEASE_STEPS),
        }
    )


def _to_json(document: object) -> str:
    return json.dumps(document)
