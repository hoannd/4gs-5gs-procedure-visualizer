"""Test that the log has the fixed fields and no data."""

import json
import logging
from collections.abc import Iterator

import pytest
from procrastinate.jobs import Job

from psim_adapters.json_logging import configure_logging


@pytest.fixture(autouse=True)
def _restore_logging() -> Iterator[None]:
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    yield
    root.handlers[:] = handlers
    root.setLevel(level)


def test_given_fields_when_logged_then_one_line_of_json(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging()

    logging.getLogger("psim").info(
        "the stage starts", extra={"job_id": 7, "stage": "ingest"}
    )

    (line,) = capsys.readouterr().out.splitlines()
    fields = json.loads(line)
    assert fields.pop("time").endswith("+00:00")
    assert fields == {
        "level": "INFO",
        "logger": "psim",
        "job_id": 7,
        "stage": "ingest",
        "message": "the stage starts",
    }


def test_given_job_of_queue_when_logged_then_no_arguments(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging()
    job = Job(
        id=7,
        queue="default",
        lock=None,
        queueing_lock=None,
        task_name="psim.run_stage",
        task_kwargs={"request": {"address": "192.0.2.1"}},
    )

    logging.getLogger("procrastinate.worker").info(
        "Starting job %s", job.call_string, extra={"job": job.log_context()}
    )

    output = capsys.readouterr().out
    assert "192.0.2.1" not in output
    assert json.loads(output)["message"] == "Starting job psim.run_stage[7]"


def test_given_exception_when_logged_then_its_text_is_not_there(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging()

    try:
        int("imsi 001010000000001")
    except ValueError:
        logging.getLogger("psim").exception("the stage has a fault")

    output = capsys.readouterr().out
    assert "001010000000001" not in output
    fields = json.loads(output)
    assert fields["exception"] == "ValueError"
    assert fields["code"][0].startswith("test_json_logging.py:")


def test_given_long_number_in_message_when_logged_then_hidden(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging()

    # A library can write its own messages, and no check sees them before.
    logging.getLogger("library").warning(
        "no answer to imsi-001010000000001, +84900000001 after 1500 ms, "
        "id 00101000000000a1"
    )

    assert json.loads(capsys.readouterr().out)["message"] == (
        "no answer to imsi-<number>, +<number> after 1500 ms, "
        "id 00101000000000a1"
    )
