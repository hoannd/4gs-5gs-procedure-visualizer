import pytest

from psim_core.decoding.dissection_tree import (
    CIPHERED_LABEL,
    DissectionNode,
    SplitPDU,
    split_frame,
)
from psim_core.model.message_detail import NodeKind, NodeQuality
from psim_core.model.vocabulary import DecodeQuality
from psim_core.test.dissection_samples import RULES, build_field, build_layer


def _split(*layers: DissectionNode) -> tuple[SplitPDU, ...]:
    return split_frame(layers, RULES)


def _describe(pdus: tuple[SplitPDU, ...]) -> list[tuple[int, int | None, str]]:
    return [(pdu.sub, pdu.parent_sub, pdu.protocol) for pdu in pdus]


def test_given_two_chunks_when_split_then_order_of_figure_c4_4() -> None:
    session = build_field("", "", build_field("inner.session", "7"))
    first = build_layer(
        "link",
        build_field("link.type", "1"),
        build_layer("inner", build_field("inner.main", "5"), session),
    )
    second = build_layer("link", build_field("link.type", "2"))

    pdus = _split(build_layer("ip"), first, second)

    assert _describe(pdus) == [
        (0, None, "link"),
        (1, 0, "inner"),
        (2, 1, "inner"),
        (3, None, "link"),
    ]
    assert pdus[2].root is session
    # Each value belongs to one PDU, though the first one holds the others.
    assert [pdu.list_values("link.type") for pdu in pdus] == [
        ("1",),
        (),
        (),
        ("2",),
    ]
    assert pdus[1].list_values("inner.session") == ()


def test_given_session_message_alone_when_split_then_one_pdu() -> None:
    session = build_field("", "", build_field("inner.session", "7"))

    pdus = _split(build_layer("inner", session))

    assert _describe(pdus) == [(0, None, "inner")]


def test_given_layer_without_required_field_when_split_then_no_pdu() -> None:
    pdus = _split(build_layer("shell"), build_layer("link"))

    assert _describe(pdus) == [(0, None, "link")]
    assert [layer.field for layer in pdus[0].carrier] == ["shell"]


def test_given_tunnel_when_split_then_carrier_value_of_last_layer() -> None:
    outer = build_layer("ip", build_field("ip.src", "192.0.2.1"))
    inner = build_layer("ip", build_field("ip.src", "192.0.2.2"))

    (pdu,) = _split(outer, inner, build_layer("link"))

    assert pdu.list_carrier_values("ip.src") == ("192.0.2.2",)
    assert pdu.list_carrier_values("ip.dst") == ()


def test_given_ciphered_header_when_split_then_guess_is_dropped() -> None:
    header = build_field("", "", build_field("inner.header", "2"))
    guess = build_field(
        "", "", build_field("inner.main", "5", offset=27), offset=27
    )

    outer, inner = _split(
        build_layer("link", build_layer("inner", header, guess))
    )

    assert inner.is_ciphered
    assert not outer.is_ciphered
    assert inner.list_values("inner.main") == ()
    content = inner.root.children[-1]
    assert (content.label, content.quality) == (
        CIPHERED_LABEL,
        NodeQuality.CIPHERED,
    )
    assert (content.offset, content.length) == (27, 3)
    # The outer message shows the same tree, not the guess.
    assert outer.root.children[0] is inner.root


def test_given_plain_header_when_split_then_content_stays() -> None:
    header = build_field("inner.header", "1")
    layer = build_layer("inner", header, build_field("inner.main", "5"))

    (pdu,) = _split(layer)

    assert pdu.root is layer
    assert not pdu.is_ciphered
    assert pdu.list_values("inner.main") == ("5",)


def test_given_remark_after_pdu_when_split_then_pdu_is_malformed() -> None:
    remark = DissectionNode(
        "remark",
        "Malformed",
        kind=NodeKind.PROTO,
        quality=NodeQuality.MALFORMED,
    )

    pdus = _split(build_layer("link"), build_layer("link"), remark)

    assert [pdu.is_malformed for pdu in pdus] == [False, True]


@pytest.mark.parametrize(
    ("number", "remark", "unknown"),
    [
        ("9", "", [False, False]),
        # The dissector names the numbers from 0 to 9.
        ("10", "", [True, False]),
        ("9", "inner.strange", [False, True]),
    ],
)
def test_given_element_without_name_when_split_then_its_pdu_is_partial(
    number: str, remark: str, unknown: list[bool]
) -> None:
    pdus = _split(
        build_layer(
            "link",
            build_field("link.type", "1"),
            build_field("link.id", number),
            build_layer(
                "inner",
                build_field("inner.main", "5"),
                build_field("_ws.expert", "", build_field(remark, "")),
            ),
        )
    )

    assert [pdu.has_unknown_element for pdu in pdus] == unknown
    assert [
        pdu.decode_quality is DecodeQuality.PARTIAL for pdu in pdus
    ] == unknown
