"""Test how the model reads and writes documents."""

import json
from typing import Any

import pytest

from psim_core.model import (
    DecodeManifest,
    MessageDetail,
    MessageRecord,
    TopologyMap,
)
from psim_core.model.errors import InputDataError
from psim_core.test.sad_contract import load_json_example, load_yaml_example


def test_given_yaml_data_when_read_then_same_as_json() -> None:
    document = load_yaml_example("C01", "nodes")

    topology = TopologyMap.from_document(document)

    assert topology == TopologyMap.from_json(json.dumps(document))
    assert topology.compute_rev() == "70bfcbb76abe"


def test_given_object_when_written_then_reads_back_with_same_bytes() -> None:
    detail = MessageDetail.from_document(load_json_example("Z02", "tree"))

    data = detail.to_json()

    assert MessageDetail.from_json(data) == detail
    assert MessageDetail.from_json(data).to_json() == data
    assert data.endswith(b"}\n")


@pytest.mark.parametrize(
    "document",
    [
        pytest.param({"nodes": {1, 2}}, id="set"),
        pytest.param({"nodes": float("nan")}, id="nan"),
        pytest.param([[]], id="wrong_type"),
    ],
)
def test_given_document_outside_json_when_read_then_refused(
    document: Any,
) -> None:
    with pytest.raises(InputDataError):
        TopologyMap.from_document(document)


@pytest.mark.parametrize("text", ["", "{", b"\xff", "null"])
def test_given_broken_text_when_read_then_refused(text: str | bytes) -> None:
    with pytest.raises(InputDataError, match="not a valid TopologyMap"):
        TopologyMap.from_json(text)


def test_given_wrong_field_when_read_then_error_hides_the_value() -> None:
    document = load_json_example("Z02", "sub")
    document["protocol"] = {"secret": "subscriber-value"}

    with pytest.raises(InputDataError) as caught:
        MessageRecord.from_document(document)

    assert "protocol: string_type" in str(caught.value)
    assert "subscriber-value" not in str(caught.value)
    assert caught.value.__cause__ is None


def test_given_changed_inputs_when_read_then_manifest_id_is_refused() -> None:
    document = load_json_example("C01", "inputs")
    document["inputs"]["adapter_rev"] = "0" * 12

    with pytest.raises(InputDataError, match="content_id"):
        DecodeManifest.from_document(document)
