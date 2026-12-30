"""Message details with invented fields, for the tests of the filter."""

from typing import Any

from psim_core.model.message_detail import (
    DataSource,
    DetailNode,
    FrameInfo,
    MessageDetail,
    MessageSummary,
    NodeKind,
    PDURange,
)
from psim_core.model.privacy_rules import PrivacyRules
from psim_core.model.vocabulary import CipherState, DecodeQuality
from psim_core.test.privacy_samples import PRIVACY_DOCUMENT

FILTER_RULES = PrivacyRules.from_document(
    {
        **PRIVACY_DOCUMENT,
        "without_network": ["proto.msin"],
        "bit_lengths": {"proto.cell": 28},
        "member_paths": ["body.member"],
        "member_bit_lengths": {"station": "size"},
        "texts": [
            {"kind": "subscriber", "pattern": "imsi-(?P<value>[0-9]{6,15})"},
            {
                "kind": "temporary_id",
                "pattern": "guti-[0-9]{5}(?P<value>[0-9a-f]{8})",
                "digits": "hexadecimal",
            },
            {
                "kind": "node_address",
                "pattern": r"(?P<value>[0-9]+(?:\.[0-9]+){3})",
            },
            {
                "kind": "node_address",
                "pattern": r"\((?P<value>[0-9a-f]{2}(?::[0-9a-f]{2}){5})\)",
            },
        ],
        "fields": {
            "subscriber": ["proto.imsi", "proto.supi"],
            "concealed_subscriber": ["proto.output"],
            "phone_number": ["proto.number"],
            "device": ["proto.device"],
            "temporary_id": ["proto.tmsi"],
            "cell": ["proto.cell"],
            "ue_address": ["proto.ue"],
            "node_address": ["proto.node"],
            "node_name": ["proto.host"],
            "composite": ["proto.path", "body.member"],
            "derived": ["proto.index"],
            "absolute_time": ["proto.time"],
            "key": ["proto.key"],
            "content": ["proto.text"],
        },
        "members": {
            "subscriber": ["supi"],
            "cell": ["station"],
            "ue_address": ["address", "addresses"],
            "node_address": ["ends/address"],
            "key": ["secret"],
        },
    }
)


def build_node(
    label: str,
    field: str | None = None,
    place: tuple[int, int, int] | None = None,
    *children: DetailNode,
) -> DetailNode:
    """Build a node. The place is the block, the offset and the length."""
    optional: dict[str, Any] = {}
    if place:
        optional = dict(zip(("source", "offset", "length"), place, strict=True))
    if children:
        optional["children"] = children
    return DetailNode(label=label, field=field, kind=NodeKind.FIELD, **optional)


def build_detail(
    tree: list[DetailNode],
    *blocks: bytes,
    carrier: tuple[DetailNode, ...] = (),
) -> MessageDetail:
    """Build a message detail around a tree."""
    return MessageDetail(
        schema_version=1,
        key="7.0",
        frame=FrameInfo(number=7, ts=1, len=len(blocks[0]), cap_len=1),
        summary=MessageSummary(
            protocol="proto",
            msg_type="proto.Ask",
            msg_name="Ask",
            src_node="NODE-A",
            src="10.0.0.1:99",
            dst="10.0.0.2:99",
        ),
        cipher_state=CipherState.PLAIN,
        decode_quality=DecodeQuality.FULL,
        sources=tuple(
            DataSource.model_validate(
                {
                    "id": index,
                    "name": f"block {index}",
                    "length": len(data),
                    "bytes": data,
                }
            )
            for index, data in enumerate(blocks)
        ),
        pdu=PDURange(source=0, offset=0, length=len(blocks[0])),
        carrier=carrier,
        tree=tuple(tree),
    )
