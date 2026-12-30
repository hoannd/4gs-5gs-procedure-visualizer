from pathlib import Path

import pytest

from check_log_calls import list_log_errors, run

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize(
    "line",
    [
        '_LOG.info("the stage starts", extra=fields)',
        '_LOG.warning("the stage failed: %s", err.code, extra=fields)',
        '_LOG.info("not valid: %s", type(err).__name__)',
        '_LOG.error("a fault", exc_info=err)',
        '_LOG.info("done", extra={"job_id": job_id})',
        'logging.getLogger(__name__).info("up to %d jobs", concurrency)',
        # Not a log.
        "math.log(value)",
        "report.info(identifier.value)",
    ],
)
def test_given_safe_call_when_checked_then_no_error(line: str) -> None:
    assert list_log_errors("apps/x/y.py", line) == []


@pytest.mark.parametrize(
    "line",
    [
        '_LOG.info("the UE %s", identifier.value)',
        '_LOG.info("the UE %s", imsi)',
        '_LOG.info(f"the UE {imsi}")',
        '_LOG.info("the UE " + imsi)',
        '_LOG.warning("failed: %s", err)',
        '_LOG.warning("failed: %s", str(err))',
        '_LOG.info("done", extra={"stage": record.ids})',
        'logging.getLogger(__name__).debug("%r", detail)',
        'self.logger.log(10, "%s", label)',
    ],
)
def test_given_value_in_call_when_checked_then_error(line: str) -> None:
    (error,) = list_log_errors("apps/x/y.py", line)

    assert error.startswith("apps/x/y.py:1: ")


def test_given_start_of_program_when_error_logged_then_allowed() -> None:
    line = '_LOG.critical("%s stops: %s", PROGRAM, err)'

    assert list_log_errors("apps/api/psim_api/main.py", line) == []
    assert list_log_errors("apps/api/psim_api/routes.py", line) != []


def test_given_this_repository_when_checked_then_no_error() -> None:
    assert run([str(ROOT / "packages"), str(ROOT / "apps")]) == 0


def test_given_wrong_directory_when_checked_then_error(tmp_path: Path) -> None:
    assert run([str(tmp_path)]) == 1
