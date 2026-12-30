"""Test which frames the Index pass can read without their tree."""

import pytest

from psim_adapters.wireshark.simple_frames import (
    list_fields,
    read_simple_frame,
)
from psim_core.decoding.raw_pdu import FieldRequest
from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.frame_lists import FrameLists
from psim_core.model.nas_notes import CipheredReason, FrameNotes
from psim_core.test.dissection_samples import RULES

NO_LISTS = FrameLists(schema_version=1)
REQUEST = FieldRequest(
    carrier=("ip.src",),
    by_protocol={"link": ("link.type", "shared.id"), "inner": ("inner.main",)},
)
PLAIN = {
    "frame.number": ("7",),
    "frame.protocols": ("eth:ip:link:inner",),
    "ip.src": ("192.0.2.1",),
    "link.type": ("1",),
    "inner.header": ("1", "0"),
    "inner.main": ("5",),
}


def test_given_request_when_listed_then_fields_of_rules_too() -> None:
    fields = list_fields(RULES, REQUEST, NO_LISTS)

    assert len(set(fields)) == len(fields)
    assert {"frame.number", "ip.src", "shared.id", "inner.header"} <= set(
        fields
    )


def test_given_one_pdu_in_each_layer_when_read_then_nested() -> None:
    pdus = read_simple_frame(PLAIN, RULES, REQUEST, NO_LISTS)

    assert pdus is not None
    outer, inner = pdus
    assert (outer.frame, outer.sub, outer.parent_sub) == (7, 0, None)
    assert (inner.sub, inner.parent_sub, inner.protocol) == (1, 0, "inner")
    assert outer.fields == {"link.type": ("1",)}
    assert inner.fields == {"inner.main": ("5",)}
    assert inner.carrier == {"ip.src": ("192.0.2.1",)}


def test_given_lengths_when_read_then_bytes_of_each_pdu() -> None:
    row = PLAIN | {"len(link)": ("30",), "len(inner)": ("20",)}

    pdus = read_simple_frame(row, RULES, REQUEST, NO_LISTS)

    assert pdus is not None
    assert [pdu.length for pdu in pdus] == [30, 20]


def test_given_ciphered_layer_when_read_then_no_field_of_the_guess() -> None:
    row = PLAIN | {
        "inner.header": ("2", "0"),
        "inner.main": ("5", "6"),
        "inner.strange": ("",),
        "len(inner)": ("20", "13"),
    }

    pdus = read_simple_frame(row, RULES, REQUEST, NO_LISTS)

    assert pdus is not None
    assert [(p.is_ciphered, p.fields) for p in pdus] == [
        (False, {"link.type": ("1",)}),
        (True, {}),
    ]
    assert pdus[1].length == 20
    assert [pdu.cipher_reason for pdu in pdus] == [
        None,
        CipheredReason.NO_CONTEXT,
    ]


def test_given_note_when_ciphered_layer_is_read_then_reason_of_note() -> None:
    row = PLAIN | {"inner.header": ("2",)}
    notes = FrameNotes({0: CipheredReason.NO_KEY})

    pdus = read_simple_frame(row, RULES, REQUEST, NO_LISTS, notes)

    assert pdus is not None
    assert [pdu.cipher_reason for pdu in pdus] == [None, CipheredReason.NO_KEY]


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"link.type": ("1", "1")}, id="two_messages"),
        pytest.param(
            {"inner.main": ("5",), "inner.session": ("7",)}, id="session"
        ),
        pytest.param(
            {"inner.header": ("0", "2")}, id="ciphered_after_plain_header"
        ),
        pytest.param(
            {
                "inner.header": ("2", "2"),
                "frame.protocols": ("eth:ip:link:inner:inner",),
            },
            id="two_ciphered",
        ),
        pytest.param(
            # The bytes of the container have no message type.
            {"inner.header": ("1", "7"), "len(inner)": ("20", "13")},
            id="container",
        ),
        pytest.param({"shared.id": ("1",)}, id="field_of_either_pdu"),
        pytest.param({"_ws.malformed": ("",)}, id="malformed"),
        pytest.param({"inner.strange": ("",)}, id="element_without_name"),
        pytest.param({"link.id": ("3", "10")}, id="number_without_name"),
        pytest.param(
            {"frame.protocols": ("eth:ip:link:inner:link:inner",)},
            id="repeated_layer",
        ),
        pytest.param({"frame.protocols": ("eth:ip:ip:link",)}, id="tunnel"),
        pytest.param(
            {
                "frame.protocols": ("eth:ip:link:shell",),
                "shell.type": ("1",),
            },
            id="two_outer_protocols",
        ),
    ],
)
def test_given_unclear_frame_when_read_then_tree_is_needed(
    changes: dict[str, tuple[str, ...]],
) -> None:
    assert read_simple_frame(PLAIN | changes, RULES, REQUEST, NO_LISTS) is None


@pytest.mark.parametrize(
    "layers", ["eth:ip:sctp", "eth:ip:shell", "eth:ip:shell:other"]
)
def test_given_no_pdu_when_read_then_empty(layers: str) -> None:
    row = {"frame.number": ("7",), "frame.protocols": (layers,)}

    assert read_simple_frame(row, RULES, REQUEST, NO_LISTS) == ()


@pytest.mark.parametrize(("count", "is_simple"), [(2, True), (3, False)])
def test_given_dissector_that_repeats_layer_when_read_then_one_pdu(
    count: int,
    is_simple: bool,  # noqa: FBT001 - a value of the table above
) -> None:
    link = RULES.protocols[0].model_copy(update={"repeats_layer": True})
    rules = DissectionRules(schema_version=1, protocols=(link,))
    row = {
        "frame.number": ("7",),
        "frame.protocols": (":".join(["eth", *["link"] * count]),),
        "link.type": ("1",),
    }

    assert (
        read_simple_frame(row, rules, REQUEST, NO_LISTS) is not None
    ) is is_simple
