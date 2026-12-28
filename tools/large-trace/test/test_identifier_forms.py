import pytest

from identifier_forms import (
    Form,
    LengthChangeError,
    apply_mask,
    find_places,
    make_mask,
)


def replace(frame: bytes, form: Form, old: str, new: str) -> bytes:
    mask = 0
    for place in find_places(frame, form, old):
        mask ^= make_mask(place, new)
    return apply_mask(frame, mask)


@pytest.mark.parametrize(
    ("form", "frame", "want"),
    [
        (Form.TEXT, b"\x00\x01imsi-01;imsi-01", b"\x00\x01imsi-12;imsi-12"),
        (Form.BYTES, b"\x00\x01\x02", b"\x00\x12\x02"),
        # The digits start in the low half of a byte, or in the high half.
        (Form.SWAPPED_DIGITS, b"\x99\x10\x99", b"\x99\x21\x99"),
        (Form.SWAPPED_DIGITS, b"\x99\x09\x91", b"\x99\x19\x92"),
        # 5 bits for each digit, after 3 other bits.
        (Form.HUFFMAN, b"\xe0\x0f", b"\xe1\x17"),
    ],
)
def test_given_identifier_when_replaced_then_only_it_changes(
    form: Form, frame: bytes, want: bytes
) -> None:
    prefix = "imsi-" if form is Form.TEXT else ""

    assert replace(frame, form, f"{prefix}01", f"{prefix}12") == want


def test_given_longer_code_when_replaced_then_error() -> None:
    # HPACK writes 1 with 5 bits and 9 with 6.
    place = find_places(b"\xe0\x0f", Form.HUFFMAN, "01")[0]

    with pytest.raises(LengthChangeError):
        make_mask(place, "09")
