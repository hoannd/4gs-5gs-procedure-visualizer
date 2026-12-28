"""Compare the pipeline with the expected results of the golden traces."""

import os
import warnings
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import pytest

from psim_cli.test.golden.golden_run import (
    LAB,
    GoldenRun,
    build_index_lines,
    drop_labels,
    list_field_names,
    list_labels,
    read_expected_details,
    read_expected_index,
    run_pipeline,
    write_expected,
)

pytestmark = pytest.mark.integration

# A checklist names both parts of a message in two frames.
SERVICE_SEPARATOR = ","
DATA_PART = "(DATA)"


class Golden(NamedTuple):
    run: GoldenRun
    expected: Path


@pytest.fixture(scope="module", params=["4g/3a", "5g/3a"])
def golden(
    request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[Golden]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-golden`")
    directory = LAB / request.param
    for run in run_pipeline(
        directory, tmp_path_factory.mktemp("data"), server_url
    ):
        expected = directory / "expected"
        if request.config.getoption("--update"):
            write_expected(run, expected)
        yield Golden(run, expected)


def test_given_golden_trace_when_indexed_then_level_1_is_equal(
    golden: Golden,
) -> None:
    actual = build_index_lines(golden.run.records)

    assert actual == read_expected_index(golden.expected)


def test_given_golden_trace_when_decoded_in_full_then_level_2_is_equal(
    golden: Golden,
) -> None:
    actual = {
        key: detail.model_dump(mode="json")
        for key, detail in golden.run.details.items()
    }
    expected = read_expected_details(golden.expected)

    assert drop_labels(actual) == drop_labels(expected)
    for key, detail in actual.items():
        if list_labels(detail) != list_labels(expected[key]):
            # A soft difference: a person reads it, and the test passes.
            warnings.warn(f"new labels in message {key}", stacklevel=1)


def test_given_every_message_when_indexed_then_type_and_ends_are_known(
    golden: Golden,
) -> None:
    unknown = [
        record.key
        for record in golden.run.records.values()
        if record.msg_type.endswith(".unknown")
        or None in {record.src_node, record.dst_node, record.interface}
    ]

    assert golden.run.records
    assert unknown == []


def test_given_checklist_when_indexed_then_messages_are_those_of_the_person(
    golden: Golden,
) -> None:
    run = golden.run

    for message in run.checklist["procedure"]["messages"]:
        name, separator, _ = message["message"].partition(SERVICE_SEPARATOR)
        records = run.find_records(message["frame"])
        if message["message"].endswith(DATA_PART):
            # The frame has only the body of a message that started before.
            assert records == []
            continue
        (record,) = records
        assert (record.src_node, record.dst_node) == (
            message["from"],
            message["to"],
        )
        assert record.msg_name
        if separator:
            assert record.msg_name.startswith(name)
        else:
            assert record.msg_name == name
        names = list_field_names(run.details[record.key].model_dump())
        assert message["fields"].keys() <= names
