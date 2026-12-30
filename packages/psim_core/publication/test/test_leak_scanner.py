import base64
from datetime import UTC, datetime

import pytest

from psim_core.model.privacy_rules import ValueKind
from psim_core.publication.leak_scanner import Leak, LeakScanner
from psim_core.publication.real_values import RealValue
from psim_core.test.message_filter_samples import build_detail, build_node

IMSI = "452041234567890"
IMEISV = "3534900698733210"
TMSI = 0xE1B2C3D4
CELL = 0x1A2B30C
SUBSCRIBER = RealValue(ValueKind.SUBSCRIBER, IMSI)


def _swap(digits: str) -> bytes:
    pairs = (digits[i : i + 2] for i in range(0, len(digits), 2))
    return bytes.fromhex("".join(pair[::-1] for pair in pairs))


def _shift_bits(number: int, length: int, before: int) -> bytes:
    """Put a number after some bits that are 1, and fill the last byte."""
    bits = "1" * before + f"{number:0{length}b}"
    bits += "0" * (-len(bits) % 8)
    return int(bits, 2).to_bytes(len(bits) // 8)


@pytest.mark.parametrize(
    ("value", "data"),
    [
        (SUBSCRIBER, IMSI.encode()),
        # Half bytes: swapped, after the type of the identity, and in order.
        (SUBSCRIBER, _swap(f"{IMSI}f")),
        (SUBSCRIBER, _swap(f"9{IMSI}")),
        (SUBSCRIBER, bytes.fromhex(f"0{IMSI}")),
        # Only the MSIN, with an MNC of two and of three digits.
        (SUBSCRIBER, _swap(IMSI[5:])),
        (SUBSCRIBER, _swap(f"{IMSI[6:]}f")),
        # One number.
        (SUBSCRIBER, int(IMSI).to_bytes(8)),
        (SUBSCRIBER, base64.b64encode(b"\1\2" + _swap(f"{IMSI}f") + b"\3\4\5")),
        (RealValue(ValueKind.PHONE_NUMBER, "84912345678"), b"0912345678"),
        (RealValue(ValueKind.DEVICE, IMEISV), _swap(IMEISV)),
        (
            RealValue(ValueKind.DEVICE, IMEISV),
            bytes.fromhex(f"{IMEISV[:10]}ffff{IMEISV[14:]}"),
        ),
        (RealValue(ValueKind.TEMPORARY_ID, str(TMSI)), TMSI.to_bytes(4)),
        (RealValue(ValueKind.CELL, str(CELL), 28), _shift_bits(CELL, 28, 3)),
        (RealValue(ValueKind.UE_ADDRESS, "10.45.0.2"), bytes([10, 45, 0, 2])),
        (
            RealValue(ValueKind.UE_ADDRESS, "2001:db9:1:2::7"),
            bytes.fromhex("20010db900010002aaaa"),
        ),
        (
            RealValue(ValueKind.NODE_NAME, "mme1.example"),
            b"\x04mme1\x07example",
        ),
        (
            RealValue(ValueKind.KEY, "00112233445566778899"),
            bytes.fromhex("00112233445566778899"),
        ),
    ],
)
def test_given_value_in_a_code_when_bytes_scanned_then_found(
    value: RealValue, data: bytes
) -> None:
    scanner = LeakScanner([value])

    assert scanner.scan_bytes(b"\xff\xfe" + data + b"\xfd") == [value.kind]
    assert scanner.scan_bytes(b"\xff\xfe\1\2\3\4\5\xfd") == []


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (SUBSCRIBER, f"/v2/imsi-{IMSI}/sdm"),
        (SUBSCRIBER, f"Data: 0f{_swap(f'{IMSI}f').hex()}00"),
        (RealValue(ValueKind.SUBSCRIBER, "0000000001"), "MSIN: 0000000001"),
        (RealValue(ValueKind.TEMPORARY_ID, str(TMSI)), "TMSI: 0xE1B2C3D4"),
        (RealValue(ValueKind.TEMPORARY_ID, str(TMSI)), f"TMSI: {TMSI}"),
        # The TMSI of a core that counts from 0xc0000000.
        (RealValue(ValueKind.TEMPORARY_ID, "3221225484"), "id: 0xc000000c"),
        (RealValue(ValueKind.CELL, "105217", 28), "cell-ID: 0x0019b01"),
        (
            RealValue(ValueKind.CELL, str(CELL), 28),
            "0001 1010  0010 1011  0011 0000  1100 .... = cell",
        ),
        (RealValue(ValueKind.NODE_ADDRESS, "10.45.0.2"), "at 10.45.0.2:80"),
        (
            RealValue(ValueKind.UE_ADDRESS, "2001:db9:1:2::7"),
            "Prefix: 2001:db9:1:2::/64",
        ),
        (RealValue(ValueKind.NODE_NAME, "mme1.example"), "to MME1.example"),
    ],
)
def test_given_value_when_text_scanned_then_found(
    value: RealValue, text: str
) -> None:
    assert LeakScanner([value]).scan_text(text) == [value.kind]


@pytest.mark.parametrize(
    ("value", "text"),
    [
        # A TEID can have the same small number.
        (RealValue(ValueKind.TEMPORARY_ID, "1"), "TEID: 0x00000001 (1)"),
        (RealValue(ValueKind.NODE_ADDRESS, "10.45.0.2"), "10.45.0.21"),
        (RealValue(ValueKind.NODE_ADDRESS, "::"), "::"),
        (RealValue(ValueKind.NODE_NAME, "open"), "open"),
        (RealValue(ValueKind.NODE_NAME, "gateway"), "the gateway"),
        # Layer two needs only the values inside such a text.
        (RealValue(ValueKind.COMPOSITE, "/a/b"), "/a/b"),
        (RealValue(ValueKind.TEMPORARY_ID, "none"), "none"),
        (RealValue(ValueKind.KEY, "<masked>"), "<masked>"),
    ],
)
def test_given_unclear_value_when_text_scanned_then_not_found(
    value: RealValue, text: str
) -> None:
    assert LeakScanner([value]).scan_text(text) == []


def test_given_counted_tmsi_when_same_bytes_elsewhere_then_not_found() -> None:
    scanner = LeakScanner([RealValue(ValueKind.TEMPORARY_ID, "3221225484")])

    # An AVP of Diameter with 12 bytes starts like this.
    assert scanner.scan_bytes(bytes.fromhex("00000102c000000c")) == []


def test_given_other_ue_when_scanned_then_only_long_numbers() -> None:
    others = [
        SUBSCRIBER,
        RealValue(ValueKind.DEVICE, IMEISV),
        RealValue(ValueKind.TEMPORARY_ID, str(TMSI)),
        RealValue(ValueKind.UE_ADDRESS, "10.45.0.2"),
    ]
    scanner = LeakScanner([], others)

    assert scanner.scan_text(IMSI) == [ValueKind.SUBSCRIBER]
    assert scanner.scan_text(IMEISV) == [ValueKind.DEVICE]
    assert scanner.scan_text(IMSI[5:]) == []
    assert scanner.scan_text(f"{TMSI} 10.45.0.2") == []


def test_given_period_when_scanned_then_near_times_found() -> None:
    now = int(datetime(2026, 12, 29, tzinfo=UTC).timestamp())
    scanner = LeakScanner([], period=(now * 10**9, (now + 60) * 10**9))
    times = [ValueKind.ABSOLUTE_TIME]

    assert scanner.scan_text("Nov 29, 2026 09:36:04 UTC") == times
    assert scanner.scan_text(str(now + 3600)) == times
    assert scanner.scan_text("Dec 29, 2025 09:36:04 UTC") == []
    # Ten digits can be another number, so only the day of the trace counts.
    assert scanner.scan_text(str(now - 30 * 24 * 3600)) == []
    assert LeakScanner([]).scan_text("Nov 29, 2026 09:36:04 UTC") == []


def test_given_message_when_scanned_then_field_and_place_without_value() -> (
    None
):
    data = b"\1\2" + _swap(f"{IMSI}f")
    detail = build_detail(
        [
            build_node(
                "Element",
                "proto.element",
                (0, 0, 10),
                build_node("Unknown part", None, (0, 2, 8)),
                build_node(f"New: {IMSI}", "proto.new", (0, 0, 2)),
            )
        ],
        data,
    )

    leaks = LeakScanner([SUBSCRIBER]).scan(detail)

    assert leaks == [
        Leak("7.0", ValueKind.SUBSCRIBER, "proto.new", "label"),
        Leak("7.0", ValueKind.SUBSCRIBER, "proto.element", "byte 2 of block 0"),
    ]
    assert IMSI not in repr(leaks)
    assert IMSI not in repr(SUBSCRIBER)
