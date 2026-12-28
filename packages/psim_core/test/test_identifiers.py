"""Compare the identifiers with the values and the formulas of SAD B.5.6."""

import hashlib
import json
import struct
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from psim_core.model.errors import CanonicalJSONError, InputDataError
from psim_core.model.identifiers import (
    CapturedFrame,
    compute_files_rev,
    compute_json_rev,
    compute_trace_id,
    format_message_key,
    parse_message_key,
    shorten_trace_id,
)
from psim_core.test.sad_contract import load_json_example, load_yaml_example

FRAMES = st.lists(
    st.builds(
        CapturedFrame,
        st.integers(0, 2**64 - 1),
        st.integers(0, 2**32 - 1),
        st.integers(0, 2**32 - 1),
        st.integers(0, 2**32 - 1),
        st.binary(max_size=64),
    ),
    max_size=5,
)
CANONICAL = st.recursive(
    st.none()
    | st.booleans()
    | st.integers(-(2**53) + 1, 2**53 - 1)
    | st.text(st.characters(exclude_categories=["Cs"])),
    lambda items: (
        st.lists(items)
        | st.dictionaries(st.text(st.characters(codec="ascii")), items)
    ),
    max_leaves=10,
)


def _compute_sad_trace_id(frames: list[CapturedFrame]) -> str:
    # The sample code of section B.5.6.
    digest = hashlib.sha256(b"psim-trace-v1\n")
    for ts_ns, interface, link_type, length, data in frames:
        digest.update(
            struct.pack(
                ">QIIII", ts_ns, interface, link_type, length, len(data)
            )
        )
        digest.update(data)
    return "sha256:" + digest.hexdigest()


@given(FRAMES)
def test_given_frames_when_trace_id_computed_then_equals_sad_formula(
    frames: list[CapturedFrame],
) -> None:
    assert compute_trace_id(iter(frames)) == _compute_sad_trace_id(frames)


def test_given_changed_frames_when_trace_id_computed_then_differs() -> None:
    first = CapturedFrame(1, 0, 1, 4, b"\x01\x02")
    second = CapturedFrame(1, 1, 1, 2, b"\x03\x04")
    variants = [
        [first, second],
        [second, first],
        [first],
        [first, second._replace(interface_id=0)],
        [first, second._replace(ts_ns=2)],
        [first, second._replace(link_type=113)],
        [first, second._replace(original_length=3)],
        [first, second._replace(data=b"\x03\x05")],
    ]

    assert len({compute_trace_id(frames) for frames in variants}) == 8


def test_given_negative_time_when_trace_id_computed_then_refused() -> None:
    with pytest.raises(InputDataError, match="frame 1"):
        compute_trace_id([CapturedFrame(-1, 0, 1, 0, b"")])


@pytest.mark.parametrize(
    ("part", "key", "field", "prefix", "expected"),
    [
        pytest.param(
            "C01", "inputs", "inputs", "mf-", "mf-a367cd6467a8", id="manifest"
        ),
        pytest.param(
            "Z02",
            "correlation_rev",
            "inputs",
            "cr-",
            "cr-88b53325b9e3",
            id="correlation",
        ),
        pytest.param(
            "Z02",
            "detection_rev",
            "inputs",
            "dt-",
            "dt-836107c15578",
            id="detection",
        ),
    ],
)
def test_given_sad_inputs_when_rev_computed_then_equals_sad_value(
    part: str, key: str, field: str, prefix: str, expected: str
) -> None:
    document = load_json_example(part, key)

    assert prefix + compute_json_rev(document[field]) == expected


def test_given_sad_topology_when_rev_computed_then_manifest_has_it() -> None:
    topology = load_yaml_example("C01", "nodes")
    manifest = load_json_example("C01", "inputs")

    rev = compute_json_rev(topology)

    assert rev == "70bfcbb76abe"
    assert rev == manifest["inputs"]["topology_rev"]


@given(CANONICAL)
def test_given_json_when_read_again_then_same_rev(value: Any) -> None:
    again = json.loads(json.dumps(value))

    assert compute_json_rev(again) == compute_json_rev(value)


def test_given_other_key_order_when_rev_computed_then_same() -> None:
    assert compute_json_rev({"a": 1, "b": 2}) == compute_json_rev(
        {"b": 2, "a": 1}
    )


@pytest.mark.parametrize(
    "value",
    [
        pytest.param({"a": [1.0]}, id="float"),
        pytest.param(2**53, id="large_integer"),
        pytest.param({"é": 1}, id="key_not_ascii"),
        pytest.param("\ud800", id="lone_surrogate"),
    ],
)
def test_given_value_without_canonical_form_when_hashed_then_refused(
    value: Any,
) -> None:
    with pytest.raises(CanonicalJSONError):
        compute_json_rev(value)


def test_given_files_when_rev_computed_then_equals_sad_formula() -> None:
    files = {"b/x.yaml": b"2", "a.yaml": b"1"}
    text = "".join(
        f"{name}\t{hashlib.sha256(files[name]).hexdigest()}\n"
        for name in ("a.yaml", "b/x.yaml")
    )

    rev = compute_files_rev(files)

    assert rev == hashlib.sha256(text.encode()).hexdigest()[:12]


@given(st.integers(0), st.integers(0))
def test_given_message_key_when_parsed_then_numbers_come_back(
    frame: int, sub: int
) -> None:
    assert parse_message_key(format_message_key(frame, sub)) == (frame, sub)


def test_given_message_keys_when_sorted_then_by_number() -> None:
    keys = ["10.0", "9.1", "9.0"]

    assert sorted(keys, key=parse_message_key) == ["9.0", "9.1", "10.0"]


@pytest.mark.parametrize(
    "text", ["", "1", "1.", ".1", "1.2.3", "-1.0", "a.0", "1.0 ", "²1.0"]
)
def test_given_other_text_when_parsed_as_message_key_then_refused(
    text: str,
) -> None:
    with pytest.raises(InputDataError):
        parse_message_key(text)


def test_given_trace_id_when_shortened_then_first_twelve_digits() -> None:
    trace_id = "sha256:3f9a0c11d2e7" + "0" * 52

    assert shorten_trace_id(trace_id) == "3f9a0c11d2e7"
