"""Test how the values of a frame are divided among its PDUs."""

from collections.abc import Mapping

import pytest

from psim_adapters.wireshark.simple_frames import (
    UNDECODED_GROUP,
    list_fields,
    read_simple_frame,
)
from psim_core.decoding.raw_pdu import FieldRequest, RawPDU
from psim_core.model.dissection_rules import DissectionRules
from psim_core.model.frame_lists import FrameLists
from psim_core.model.vocabulary import DecodeQuality

type Row = Mapping[str, tuple[str, ...]]

RULES = DissectionRules.from_document(
    {
        "schema_version": 1,
        "protocols": [
            {
                "name": "batch",
                "message_fields": ["batch.type"],
                "required_field": "batch.type",
            },
            {
                "name": "inner",
                "message_fields": ["inner.type"],
                "is_nested": True,
                "repeats_layer": True,
                "ciphered": {"header_field": "inner.header", "values": ["2"]},
            },
            {"name": "outer", "message_fields": ["outer.type"]},
        ],
    }
)
LISTS = FrameLists.from_document(
    {
        "schema_version": 1,
        "protocols": [
            {
                "name": "batch",
                "fields": [
                    {"name": "batch.id"},
                    {"name": "batch.end", "kinds": ["0", "1"]},
                    {"name": "batch.path", "kinds": ["1", "9"]},
                    {
                        "name": "batch.place",
                        "kinds": ["1", "9"],
                        "label": "place",
                    },
                ],
                "names": {
                    "kinds": ["1", "9"],
                    "name_field": "batch.name",
                    "value_field": "batch.value",
                    "count_field": "batch.count",
                },
                "body": {
                    "end_field": "batch.end",
                    "end_value": "True",
                    "field": "text.line",
                    "layer": "text",
                    "remark_field": "text.unknown",
                },
            }
        ],
    }
)
REQUEST = FieldRequest(
    carrier=("ip.src",),
    by_protocol={
        "batch": (
            "batch.type",
            "batch.id",
            "batch.end",
            "batch.path",
            "batch.place",
            "batch.name",
            "batch.value",
            "batch.other",
            "text.line",
        ),
        "inner": ("inner.type", "shared.id"),
        "outer": ("outer.id",),
    },
)
FIRST_COUNT = "count(text.line#1)"
# The head of a message, and the body that ends it.
MESSAGE: Row = {
    "frame.number": ("7",),
    "frame.protocols": ("eth:ip:batch:text",),
    "ip.src": ("192.0.2.1",),
    "batch.type": ("1", "0"),
    "batch.id": ("5", "5"),
    "batch.end": ("False", "True"),
    "batch.path": ("/a",),
    "text.line": ("x", "y", "z"),
    FIRST_COUNT: ("3",),
}
TWO_MESSAGES: Row = {
    **MESSAGE,
    "frame.protocols": ("eth:ip:batch:text:text",),
    "batch.type": ("1", "0", "1", "0"),
    "batch.id": ("5", "5", "7", "7"),
    "batch.end": ("False", "True", "False", "True"),
    "batch.path": ("/a", "/b"),
    "batch.name": ("path", "path", "place"),
    "batch.value": ("/a", "/b", ""),
    "batch.count": ("1", "2"),
    FIRST_COUNT: ("1",),
}
WITH_INNER: Row = {
    **MESSAGE,
    "frame.protocols": ("eth:ip:batch:parts:text:inner:inner:outer:outer",),
    "inner": ("Inner",),
    "inner.type": ("3",),
    "outer": ("Outer",),
    "outer.id": ("8",),
}


def _read(row: Row) -> tuple[RawPDU, ...]:
    pdus = read_simple_frame(row, RULES, REQUEST, LISTS)
    assert pdus is not None
    return pdus


def test_given_lists_when_fields_listed_then_helpers_too() -> None:
    fields = set(list_fields(RULES, REQUEST, LISTS))

    assert {
        FIRST_COUNT,
        "count(text.line#4)",
        "text.unknown",
        "inner",
        "outer",
    } <= fields


def test_given_head_and_body_when_read_then_each_has_its_values() -> None:
    head, body = _read(MESSAGE)

    assert head.fields == {
        "batch.type": ("1",),
        "batch.id": ("5",),
        "batch.end": ("False",),
        "batch.path": ("/a",),
    }
    assert body.fields == {
        "batch.type": ("0",),
        "batch.id": ("5",),
        "batch.end": ("True",),
        "text.line": ("x", "y", "z"),
    }
    assert [(p.frame, p.sub, p.parent_sub) for p in (head, body)] == [
        (7, 0, None),
        (7, 1, None),
    ]
    assert body.carrier == {"ip.src": ("192.0.2.1",)}


def test_given_trailers_when_read_then_they_have_the_body() -> None:
    # The body ends in a head without a path, as with trailers of HTTP/2.
    row = {
        **MESSAGE,
        "batch.type": ("0", "1"),
        "batch.path": (),
    }

    body, trailers = _read(row)

    assert "text.line" not in body.fields
    assert trailers.fields["text.line"] == ("x", "y", "z")


def test_given_two_bodies_when_read_then_divided_at_count() -> None:
    pdus = _read(TWO_MESSAGES)

    assert [p.fields.get("text.line") for p in pdus] == [
        None,
        ("x",),
        None,
        ("y", "z"),
    ]
    assert [p.fields.get("batch.path") for p in pdus] == [
        ("/a",),
        None,
        ("/b",),
        None,
    ]


def test_given_three_bodies_when_read_then_each_count_is_used() -> None:
    row = {
        **MESSAGE,
        "frame.protocols": ("eth:ip:batch:text:text:text",),
        "batch.type": ("0", "0", "0"),
        "batch.id": ("5", "7", "9"),
        "batch.end": ("True", "True", "True"),
        "batch.path": (),
        FIRST_COUNT: ("2",),
        "count(text.line#2)": ("0",),
    }

    assert [p.fields.get("text.line") for p in _read(row)] == [
        ("x", "y"),
        None,
        ("z",),
    ]


def test_given_optional_field_when_read_then_names_show_its_pdu() -> None:
    pdus = _read({**TWO_MESSAGES, "batch.place": ("/new",)})

    assert [p.fields.get("batch.place") for p in pdus] == [
        None,
        None,
        ("/new",),
        None,
    ]


def test_given_names_wanted_when_read_then_each_pdu_has_its_own() -> None:
    pdus = _read(TWO_MESSAGES)

    assert [p.fields.get("batch.name") for p in pdus] == [
        ("path",),
        None,
        ("path", "place"),
        None,
    ]
    assert [p.fields.get("batch.value") for p in pdus] == [
        ("/a",),
        None,
        ("/b", ""),
        None,
    ]


def test_given_protocols_in_body_when_read_then_body_is_parent() -> None:
    pdus = _read(WITH_INNER)

    assert [(p.sub, p.parent_sub, p.protocol) for p in pdus] == [
        (0, None, "batch"),
        (1, None, "batch"),
        (2, 1, "inner"),
        (3, 1, "outer"),
    ]
    assert pdus[2].fields == {"inner.type": ("3",)}
    assert pdus[3].fields == {"outer.id": ("8",)}


def test_given_lengths_when_read_then_start_of_connection_is_no_pdu() -> None:
    lengths = {
        "len(batch)": ("24", "9", "40"),
        "len(inner)": ("20",),
        "len(outer)": ("10",),
    }

    assert [p.length for p in _read({**WITH_INNER, **lengths})] == [
        9,
        40,
        20,
        10,
    ]
    assert [p.length for p in _read(MESSAGE)] == [None, None]


def test_given_remark_on_body_when_read_then_only_body_is_partial() -> None:
    row = {
        **MESSAGE,
        "_ws.expert.group": ("1", UNDECODED_GROUP),
        "text.unknown": ("",),
    }

    assert [p.decode_quality for p in _read(row)] == [
        DecodeQuality.FULL,
        DecodeQuality.PARTIAL,
    ]


@pytest.mark.parametrize(
    ("row", "changes"),
    [
        pytest.param(MESSAGE, {"batch.id": ("5",)}, id="missing_value"),
        pytest.param(
            MESSAGE,
            {"batch.type": ("1", "9"), "batch.end": ("False",)},
            id="two_possible_owners",
        ),
        pytest.param(MESSAGE, {"batch.other": ("1",)}, id="field_without_rule"),
        pytest.param(
            MESSAGE, {"batch.end": ("False", "False")}, id="body_without_end"
        ),
        pytest.param(
            MESSAGE,
            {"_ws.expert.group": (UNDECODED_GROUP,)},
            id="remark_on_another_part",
        ),
        pytest.param(
            TWO_MESSAGES,
            {
                "_ws.expert.group": (UNDECODED_GROUP,),
                "text.unknown": ("",),
            },
            id="remark_on_one_of_two_bodies",
        ),
        pytest.param(
            TWO_MESSAGES,
            {"frame.protocols": ("eth:ip:batch:text",)},
            id="one_body_for_two_ends",
        ),
        pytest.param(
            TWO_MESSAGES,
            {"frame.protocols": ("eth:ip:batch:parts:text:text:other",)},
            id="more_than_text_in_two_bodies",
        ),
        pytest.param(
            TWO_MESSAGES,
            {"batch.place": ("/new",), "batch.count": ("1", "1")},
            id="names_do_not_fit",
        ),
        pytest.param(
            TWO_MESSAGES,
            {"batch.value": ("/a", "/b")},
            id="name_without_value",
        ),
        pytest.param(
            WITH_INNER,
            {
                "batch.type": ("0", "1"),
                "batch.end": ("True", "False"),
            },
            id="pdu_after_the_body",
        ),
        pytest.param(WITH_INNER, {"inner": ("a", "b")}, id="two_inner_pdus"),
        pytest.param(
            WITH_INNER, {"inner.type": ("3", "4")}, id="two_inner_messages"
        ),
        pytest.param(WITH_INNER, {"inner.header": ("2",)}, id="ciphered"),
        pytest.param(WITH_INNER, {"shared.id": ("1",)}, id="shared_field"),
        pytest.param(
            WITH_INNER,
            {"frame.protocols": ("eth:ip:batch:text:outer:inner",)},
            id="inner_can_be_in_outer",
        ),
    ],
)
def test_given_numbers_that_do_not_fit_when_read_then_tree_is_needed(
    row: Row, changes: Row
) -> None:
    assert read_simple_frame({**row, **changes}, RULES, REQUEST, LISTS) is None
