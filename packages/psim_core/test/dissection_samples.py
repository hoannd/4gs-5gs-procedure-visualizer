"""Rules and trees with invented protocols, for the tests of S4 and S8."""

from psim_core.decoding.dissection_tree import DissectionNode
from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.message_detail import NodeKind

RULES = DissectionRules.from_document(
    {
        "schema_version": 1,
        "protocols": [
            {
                "name": "link",
                "message_fields": ["link.type"],
                "unknown": {"numbers": {"field": "link.id", "last": 9}},
            },
            {
                "name": "shell",
                "message_fields": ["shell.type"],
                "required_field": "shell.type",
            },
            {
                "name": "inner",
                "message_fields": ["inner.main", "inner.session"],
                "nested_fields": ["inner.session"],
                "is_nested": True,
                "ciphered": {
                    "header_field": "inner.header",
                    "values": ["2"],
                    "drop_content": True,
                    "guards_inner_layer": True,
                },
                "unknown": {"remarks": ["inner.strange"]},
            },
            {
                "name": "sealed",
                "message_fields": ["sealed.type"],
                "is_nested": True,
                "ciphered": {
                    "header_field": "sealed.header",
                    "values": ["2"],
                    "content_field": "sealed.content",
                },
            },
        ],
    }
)


def build_layer(name: str, *children: DissectionNode) -> DissectionNode:
    """Build a protocol of 10 bytes at offset 20."""
    return DissectionNode(
        name, name, children, kind=NodeKind.PROTO, offset=20, length=10
    )


def build_field(
    name: str, value: str = "", *children: DissectionNode, offset: int = 20
) -> DissectionNode:
    """Build a field, or a line of text when the name is empty."""
    return DissectionNode(
        name, f"{name}: {value}", children, value, offset=offset, length=1
    )
