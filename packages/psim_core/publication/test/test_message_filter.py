from datetime import UTC, datetime
from ipaddress import IPv4Address, ip_address

import pytest

from psim_core.model.errors import InputDataError
from psim_core.model.message_detail import (
    DataSourceKind,
    DetailNode,
    FrameInfo,
    MessageDetail,
)
from psim_core.model.privacy_rules import TextForm, ValueKind
from psim_core.model.vocabulary import PrivacyProfile
from psim_core.publication.message_filter import MessageFilter
from psim_core.publication.pseudonyms import PseudonymMapper
from psim_core.test.message_filter_samples import (
    FILTER_RULES,
    build_detail,
    build_node,
)

SECRET = b"a" * 32
IMSI = "001010000000001"
MAPPER = PseudonymMapper(SECRET, FILTER_RULES, ["00101"])
FALSE_IMSI = MAPPER.map_subscriber(IMSI)


def _filter(
    detail: MessageDetail,
    profile: PrivacyProfile = PrivacyProfile.PSEUDONYMIZED,
) -> MessageDetail:
    return MessageFilter(SECRET, FILTER_RULES, [detail]).apply(detail, profile)


def _filter_one(node: DetailNode, data: bytes) -> tuple[DetailNode, bytes]:
    result = _filter(build_detail([node], data))
    return result.tree[0], result.sources[0].data


def _list_ranges(detail: MessageDetail) -> list[tuple[int, int, int]]:
    assert detail.privacy is not None
    return [
        (item.source, item.offset, item.length)
        for item in detail.privacy.masked
    ]


def _swap(digits: str) -> bytes:
    pairs = (digits[i : i + 2] for i in range(0, len(digits), 2))
    return bytes.fromhex("".join(pair[::-1] for pair in pairs))


@pytest.mark.parametrize(
    ("data", "false_data"),
    [
        (IMSI.encode(), FALSE_IMSI.encode()),
        (_swap(f"{IMSI}f"), _swap(f"{FALSE_IMSI}f")),
        # The first half byte has the type of the identity.
        (_swap(f"9{IMSI}"), _swap(f"9{FALSE_IMSI}")),
        (bytes.fromhex(f"{IMSI}f"), bytes.fromhex(f"{FALSE_IMSI}f")),
    ],
)
def test_given_imsi_in_known_code_when_filtered_then_bytes_have_same_alias(
    data: bytes, false_data: bytes
) -> None:
    node = build_node(f"IMSI: {IMSI}", "proto.imsi", (0, 0, len(data)))

    result, changed = _filter_one(node, data)

    assert result.label == f"IMSI: {FALSE_IMSI}"
    assert result.masked
    assert changed == false_data


def test_given_imsi_in_unknown_code_when_filtered_then_bytes_are_hidden() -> (
    None
):
    node = build_node(f"IMSI: {IMSI}", "proto.imsi", (0, 1, 3))

    result, changed = _filter_one(node, b"\1\2\3\4")

    assert result.label == f"IMSI: {FALSE_IMSI}"
    assert changed == b"****"


def test_given_value_of_wrong_form_when_filtered_then_removed() -> None:
    node = build_node("IMSI: nobody", "proto.imsi", (0, 0, 6))

    result, changed = _filter_one(node, b"nobody")

    assert result.label == "IMSI: [removed]"
    assert changed == b"******"


def test_given_msin_when_filtered_then_digits_of_the_full_imsi() -> None:
    node = build_node(
        "Identity",
        None,
        (0, 0, 8),
        build_node("Country: Test (001)", "proto.mcc", (0, 0, 2)),
        build_node("Network: Test (01)", "proto.mnc", (0, 2, 1)),
        build_node("MSIN: 0000000001", "proto.msin", (0, 3, 5)),
    )

    result, changed = _filter_one(node, b"\0\1\2" + _swap("0000000001"))

    assert result.children is not None
    assert result.children[2].label == f"MSIN: {FALSE_IMSI[5:]}"
    assert changed == b"\0\1\2" + _swap(FALSE_IMSI[5:])


def test_given_msin_without_network_when_filtered_then_removed() -> None:
    node = build_node("MSIN: 0000000001", "proto.msin", (0, 0, 5))

    result, changed = _filter_one(node, _swap("0000000001"))

    assert result.label == "MSIN: [removed]"
    assert changed == b"*****"


def test_given_label_around_value_when_filtered_then_copy_changes() -> None:
    data = b"\7\7" + _swap(f"{IMSI}f")
    node = build_node(
        f"Element: {data.hex()}",
        None,
        (0, 0, 10),
        build_node(
            f"Identity ({IMSI})",
            None,
            (0, 1, 9),
            build_node(f"IMSI: {IMSI}", "proto.imsi", (0, 2, 8)),
        ),
    )

    result, changed = _filter_one(node, data)

    assert result.label == f"Element: {changed.hex()}"
    assert result.children is not None
    assert result.children[0].label == f"Identity ({FALSE_IMSI})"
    assert result.children[0].masked is None


def test_given_cell_when_filtered_then_bits_number_and_bytes_agree() -> None:
    false = MAPPER.map_cell(0x19B01, 28)
    bits = f"{false:028b}"
    drawn = "  ".join(
        " ".join((bits[i : i + 4], bits[i + 4 : i + 8])) for i in (0, 8, 16)
    )
    detail = build_detail(
        [
            build_node(
                "ID: 0019b010 [bit length 28, 4 LSB pad bits, 0000 0000  "
                "0001 1001  1011 0000  0001 .... decimal value 105217]",
                "proto.cell",
                (0, 0, 4),
            ),
            build_node(
                "0000 0000 0001 1001 1011 0000 0001 .... = ID: 0x0019b01",
                "proto.cell",
                (0, 4, 4),
            ),
            build_node(
                "Cell: 105217",
                "proto.cell",
                (0, 8, 4),
                build_node(
                    ".... .... .... .... .... .... 0000 0001 = Part: 1",
                    None,
                    (0, 8, 4),
                ),
            ),
        ],
        bytes.fromhex("0019b0100019b01500019b01"),
    )

    result = _filter(detail)

    assert (
        result.sources[0].data.hex() == f"{false:07x}0{false:07x}50{false:07x}"
    )
    assert result.tree[0].label == (
        f"ID: {false:07x}0 [bit length 28, 4 LSB pad bits, {drawn}  "
        f"{bits[24:]} .... decimal value {false}]"
    )
    assert result.tree[1].label.endswith(
        f"{bits[24:]} .... = ID: 0x{false:07x}"
    )
    assert result.tree[2].label == f"Cell: {false}"
    assert result.tree[2].children is not None
    assert result.tree[2].children[0].label.endswith(f"= Part: {false & 0xFF}")


def test_given_small_number_when_filtered_then_other_labels_keep_theirs() -> (
    None
):
    false = MAPPER.map_temporary_id(1)
    detail = build_detail(
        [
            build_node("Tunnel: 0x00000001", "proto.tunnel", (0, 0, 4)),
            build_node("TMSI: 1 (0x00000001)", "proto.tmsi", (0, 4, 4)),
        ],
        b"\0\0\0\1" * 2,
    )

    result = _filter(detail)

    assert result.tree[0].label == "Tunnel: 0x00000001"
    assert result.tree[1].label == f"TMSI: {false} (0x{false:08x})"
    assert result.sources[0].data == b"\0\0\0\1" + false.to_bytes(4)


def test_given_supi_in_body_when_filtered_then_path_and_bytes_agree() -> None:
    body = f'{{"supi":"imsi-{IMSI}"}}'.encode()
    node = build_node(
        "Member: supi",
        "body.any",
        (0, 0, len(body)),
        build_node(
            f"Path with value: /supi:imsi-{IMSI}", "body.member", (0, 8, 22)
        ),
        build_node(f"String value: imsi-{IMSI}", "body.text", (0, 8, 22)),
        build_node(f"Request: http://a/imsi-{IMSI}/x", "body.uri"),
    )

    result, changed = _filter_one(node, body)

    assert changed == body.replace(IMSI.encode(), FALSE_IMSI.encode())
    assert result.children is not None
    assert [child.label for child in result.children] == [
        f"Path with value: /supi:imsi-{FALSE_IMSI}",
        f"String value: imsi-{FALSE_IMSI}",
        f"Request: http://a/imsi-{FALSE_IMSI}/x",
    ]


def test_given_address_of_ue_when_filtered_then_one_alias_in_all_fields() -> (
    None
):
    real = "10.45.0.2"
    false = str(MAPPER.map_ue_address(IPv4Address(real)))
    detail = build_detail(
        [
            build_node(f"Node: {real}", "proto.node", (0, 0, 4)),
            build_node("Address: 0a2d0002", "proto.ue", (0, 4, 4)),
            build_node(
                f"Path with value: /addresses/[]:{real}",
                "body.member",
                (0, 8, 11),
            ),
            build_node("Node: 0.0.0.0", "proto.node", (0, 19, 4)),
        ],
        ip_address(real).packed * 2 + f'"{real}"'.encode() + bytes(4),
    )

    result = _filter(detail)

    packed = ip_address(false).packed
    # The false address has more characters than the bytes have place for.
    assert result.sources[0].data == packed * 2 + b'"*********"' + bytes(4)
    assert [node.label for node in result.tree] == [
        f"Node: {false}",
        f"Address: {packed.hex()}",
        f"Path with value: /addresses/[]:{false}",
        "Node: 0.0.0.0",
    ]


def test_given_ipv6_prefix_when_filtered_then_short_bytes_change() -> None:
    node = build_node("Prefix: 2a00:1:2:3::/64", "proto.ue", (0, 0, 8))

    result, changed = _filter_one(node, bytes.fromhex("2a00000100020003"))

    assert result.label.endswith("::/64")
    false = ip_address(result.label[8:].removesuffix("/64"))
    assert false.packed[:8] == changed
    assert result.label.startswith("Prefix: 2001:db8:")


def test_given_name_of_node_when_filtered_then_same_length_and_port() -> None:
    node = build_node("Host: Mme.Local:80", "proto.host", (0, 0, 12))

    result, changed = _filter_one(node, b"Mme.Local:80")

    name = MAPPER.map_node_name("mme.local")
    assert result.label == f"Host: {name}:80"
    assert changed == f"{name}:80".encode()


def test_given_masked_device_when_filtered_then_follows_the_full_one() -> None:
    full, hidden = "3534900698733153", "3534900698ffff53"
    detail = build_detail(
        [
            build_node(f"IMEISV: {full}", "proto.device", (0, 0, 8)),
            build_node(
                f"Masked: {hidden} [bit length 64]", "proto.device", (0, 8, 8)
            ),
        ],
        _swap(full) + bytes.fromhex(hidden),
    )

    result = _filter(detail)

    false = MAPPER.map_device(full)
    short = f"{false[:10]}ffff{false[14:]}"
    assert result.sources[0].data == _swap(false) + bytes.fromhex(short)
    assert result.tree[1].label == f"Masked: {short} [bit length 64]"


@pytest.mark.parametrize("profile", list(PrivacyProfile))
def test_given_key_and_text_when_filtered_then_gone_in_each_profile(
    profile: PrivacyProfile,
) -> None:
    key = bytes(range(16, 32))
    detail = build_detail(
        [
            build_node(
                f"Element: {key.hex()}",
                None,
                (0, 0, 16),
                build_node(f"Key: {key.hex()}", "proto.key", (0, 0, 16)),
            ),
            build_node(
                "Text",
                "proto.text",
                (0, 16, 5),
                build_node("Words: hello", "proto.words", (0, 16, 5)),
            ),
            build_node(
                "Path with value: /secret:abcdef12", "body.member", (0, 21, 10)
            ),
        ],
        key + b"hello" + b'"abcdef12"',
    )

    result = _filter(detail, profile)

    assert result.sources[0].data == b"*" * 21 + b'"********"'
    assert result.tree[0].label == "Element: [removed]"
    assert result.tree[1].children is None
    assert result.tree[2].label == "Path with value: /secret:[removed]"
    assert _list_ranges(result) == [(0, 0, 21), (0, 22, 8)]


def test_given_raw_profile_when_filtered_then_identifiers_stay() -> None:
    header, other = b"header", b"other message"
    detail = build_detail(
        [build_node(f"IMSI: {IMSI}", "proto.imsi", (0, 6, 15))],
        header + IMSI.encode() + other,
        carrier=(
            build_node("Frame", "frame", (0, 0, 34)),
            build_node("Layer, Src: 10.0.0.1", "layer", (0, 0, 6)),
        ),
    )

    result = _filter(detail, PrivacyProfile.RAW)

    assert result.tree == detail.tree
    assert result.carrier == detail.carrier
    assert result.summary == detail.summary
    # Another message of the frame can have a key, and no node shows it.
    assert result.sources[0].data == header + IMSI.encode() + b"*" * 13


def test_given_headers_when_filtered_then_addresses_have_no_trace() -> None:
    detail = build_detail(
        [build_node("Cause: 1", "proto.cause", (0, 4, 1))],
        b"\x0a\0\0\1\7",
        carrier=(
            build_node(
                "Link, Src: 0a:00:00:00:00:01 (0a:00:00:00:00:01)", "link"
            ),
            build_node("Net, Src: 10.0.0.1", "net", (0, 0, 4)),
        ),
    )

    result = _filter(detail)

    false = MAPPER.map_node_address(IPv4Address("10.0.0.1"))
    assert result.sources[0].data == b"****\7"
    assert [node.label for node in result.carrier] == [
        "Link, Src: [removed] ([removed])",
        f"Net, Src: {false}",
    ]
    assert result.summary.src == "NODE-A"
    assert result.summary.dst is not None
    assert result.summary.dst.startswith("24")


def test_given_value_in_other_block_when_filtered_then_origin_changes() -> None:
    # The ID starts in the middle of a byte of the frame.
    number = 0x19B01
    frame = (0b101 << 33 | number << 5 | 0b00110).to_bytes(5)
    place = build_node(
        "Place",
        None,
        (0, 0, 4),
        build_node(
            "0000 0000 0001 1001 1011 0000 0001 .... = ID: 0x0019b01",
            "proto.cell",
            (1, 0, 4),
        ),
    )
    # The dissector does not count the byte with the last bits.
    node = build_node("Element", None, (0, 0, 5), place)
    detail = build_detail([node], frame, bytes.fromhex("0019b010"))

    result = _filter(detail)

    false = MAPPER.map_cell(number, 28)
    changed = (0b101 << 33 | false << 5 | 0b00110).to_bytes(5)
    assert result.sources[0].data == changed
    assert result.sources[1].data.hex() == f"{false:07x}0"


def test_given_compressed_origin_when_filtered_then_origin_is_hidden() -> None:
    path = f"/v1/imsi-{IMSI}/x".encode()
    node = build_node(
        "Headers",
        None,
        (0, 0, 9),
        build_node(
            f"Header: {path.decode()}",
            None,
            (0, 2, 5),
            build_node(f"Path: {path.decode()}", "proto.path", (1, 0, 26)),
        ),
    )

    result = _filter(build_detail([node], b"123456789", path))

    assert result.sources[0].data == b"12*****89"
    assert result.sources[1].data == path.replace(
        IMSI.encode(), FALSE_IMSI.encode()
    )
    assert result.tree[0].children is not None
    assert result.tree[0].children[0].label == (
        f"Header: /v1/imsi-{FALSE_IMSI}/x"
    )


def test_given_joined_body_when_filtered_then_copy_in_frame_changes() -> None:
    body = f"first part, imsi-{IMSI}, last part".encode()
    # The frame has only the end of the body, after its headers.
    frame = b"\1\2\3" + body[8:]
    node = build_node(f"Body: imsi-{IMSI}", "proto.path", (1, 0, len(body)))

    result = _filter(build_detail([node], frame, body))

    changed = body.replace(IMSI.encode(), FALSE_IMSI.encode())
    assert result.sources[0].data == b"***" + changed[8:]
    assert result.sources[1].data == changed


@pytest.mark.parametrize("profile", list(PrivacyProfile))
def test_given_original_bytes_when_filtered_then_same_parts_are_hidden(
    profile: PrivacyProfile,
) -> None:
    changed = b"\1\2\7" + IMSI.encode() + b"k3y"
    # S3 changed the third byte, a digit of the IMSI and a byte of the key.
    original = b"\1\2\6" + IMSI.replace("001", "9", 1).encode()
    original = original.ljust(18, b"8") + b"kZy"
    size = len(changed)
    detail = build_detail(
        [
            build_node("Type: 7", "proto.type", (0, 1, 2)),
            build_node(f"IMSI: {IMSI}", "proto.imsi", (0, 3, 15)),
            build_node("Key: k3y", "proto.key", (0, 18, 3)),
        ],
        changed,
        original,
    )
    kinds = (DataSourceKind.DECIPHERED, DataSourceKind.ORIGINAL)
    detail = detail.model_copy(
        update={
            "sources": tuple(
                source.model_copy(update={"kind": kind})
                for source, kind in zip(detail.sources, kinds, strict=True)
            )
        }
    )

    result = _filter(detail, profile)

    shown, compared = (source.data for source in result.sources)
    assert len(shown) == len(compared) == size
    # A person still sees the byte that S3 changed.
    assert (shown[2], compared[2]) == (7, 6)
    assert compared[18:] == shown[18:] == b"***"
    if profile is PrivacyProfile.PSEUDONYMIZED:
        # No header has a node here, so the first byte is hidden too.
        assert compared[0] == shown[0] == ord("*")
        for index in range(3, 18):
            assert compared[index] in {shown[index], ord("*")} or (
                shown[index] == changed[index]
            )


def test_given_cut_label_when_filtered_then_part_of_value_is_gone() -> None:
    text = "x" * 230 + f", imsi-{IMSI}"
    detail = build_detail(
        [
            build_node(f"Path: imsi-{IMSI}", "proto.path", (0, 0, 20)),
            build_node(text[:-3], "proto.other"),
        ],
        f"imsi-{IMSI}".encode(),
    )

    result = _filter(detail)

    assert result.tree[1].label == "x" * 230 + ", [removed]"


def test_given_absolute_time_when_filtered_then_same_shift_as_frame() -> None:
    # 2026-12-29 09:30:38 UTC, as NTP and as seconds from 1970.
    real, seconds = bytes.fromhex("eeddfc3e"), 1798536638
    label = "Time: eeddfc3e (Dec 29, 2026 09:30:38 UTC)"
    detail = build_detail(
        [build_node(label, "proto.time", (0, 0, 4))], real
    ).model_copy(
        update={
            "frame": FrameInfo(
                number=7, ts=seconds * 10**9 + 123, len=4, cap_len=4
            )
        }
    )

    result = _filter(detail)

    shift = MAPPER.compute_time_shift()
    false = (int.from_bytes(real) - shift).to_bytes(4)
    moment = datetime.fromtimestamp(seconds - shift, UTC)
    assert result.frame.ts == (seconds - shift) * 10**9 + 123
    assert result.sources[0].data == false
    assert result.tree[0].label == (
        f"Time: {false.hex()} ({moment:%b} {moment.day:2}, "
        f"{moment:%Y %H:%M:%S} UTC)"
    )
    assert _filter(detail, PrivacyProfile.RAW).frame == detail.frame


def test_given_time_of_unknown_form_when_filtered_then_removed() -> None:
    node = build_node("Time: yesterday", "proto.time", (0, 0, 4))

    result, changed = _filter_one(node, b"\1\2\3\4")

    assert result.label == "Time: [removed]"
    assert changed == b"****"


def test_given_two_values_in_one_text_when_filtered_then_both_change() -> None:
    # The words around the first value have the second one in them.
    rules = FILTER_RULES.model_copy(
        update={
            "texts": (
                TextForm(
                    kind=ValueKind.NODE_NAME,
                    pattern="(?P<value>[a-z.]+);[0-9]+;",
                ),
                TextForm(
                    kind=ValueKind.ABSOLUTE_TIME,
                    pattern=";(?P<value>[0-9]{10});",
                ),
            )
        }
    )
    text = "node.test;1798536638;1"
    detail = build_detail(
        [
            build_node(f"Id: {text}", "proto.path", (0, 0, len(text))),
            build_node(f"Copy: {text}"),
        ],
        text.encode(),
    )

    result = MessageFilter(SECRET, rules, [detail]).apply(
        detail, PrivacyProfile.PSEUDONYMIZED
    )

    changed = result.sources[0].data.decode()
    assert "node.test" not in changed
    assert "1798536638" not in changed
    assert [node.label for node in result.tree] == [
        f"Id: {changed}",
        f"Copy: {changed}",
    ]


def test_given_two_values_with_one_alias_when_filtered_then_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        PseudonymMapper, "map_subscriber", lambda *_: FALSE_IMSI
    )
    other = "001010000000002"
    detail = build_detail(
        [
            build_node(f"IMSI: {IMSI}", "proto.imsi"),
            build_node(f"IMSI: {other}", "proto.imsi"),
        ],
        b"",
    )

    with pytest.raises(InputDataError, match="same false value") as error:
        _filter(detail)

    assert other not in str(error.value)


def test_given_choice_when_filtered_then_kind_from_the_other_field() -> None:
    def build(kind: str) -> DetailNode:
        return build_node(
            "Group",
            None,
            (0, 0, 15),
            build_node(f"Type: {kind}", "proto.type"),
            build_node(f"Data: {IMSI}", "proto.data", (0, 0, 15)),
        )

    known, _ = _filter_one(build("PERSON (1)"), IMSI.encode())
    unknown, data = _filter_one(build("OTHER (7)"), IMSI.encode())

    assert known.children is not None
    assert unknown.children is not None
    assert known.children[1].label == f"Data: {FALSE_IMSI}"
    assert unknown.children[1].label == "Data: [removed]"
    assert data == b"*" * 15


def test_given_station_with_size_in_body_when_filtered_then_size_used() -> None:
    def build_member(name: str, value: str) -> DetailNode:
        return build_node(
            f"Member: {name}",
            None,
            None,
            build_node(f"Path with value: /id/{name}:{value}", "body.member"),
        )

    node = build_node(
        "Object",
        None,
        None,
        build_member("size", "22"),
        build_member("station", "00000a"),
    )

    result, _ = _filter_one(node, b"")

    assert result.children is not None
    station = result.children[1].children
    assert station is not None
    false = MAPPER.map_cell(10, 22)
    assert station[0].label == f"Path with value: /id/station:{false:06x}"
