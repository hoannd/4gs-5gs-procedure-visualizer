"""Find a procedure that the trace does not have in full (SAD C.7.5)."""

import os
import subprocess
from pathlib import Path
from typing import Final

import pytest

from psim_cli.test.golden.golden_run import (
    GOLDEN,
    LEVEL_OF_INSTANCES,
    GoldenRun,
    run_pipeline,
)
from psim_core.model import ProcedureInstance
from psim_core.model.vocabulary import ClosingReason

pytestmark = pytest.mark.integration

ATTACH: Final = "lab/4g/1a"
# The checklist has this message after the Attach Accept.
FIRST_MESSAGE_AFTER_CUT: Final = "Initial Context Setup Response"


@pytest.fixture
def server_url() -> str:
    url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not url:
        pytest.fail("start these tests with `make test-golden`")
    return url


def _get_attach(run: GoldenRun) -> ProcedureInstance:
    (instance,) = (
        item for item in run.instances or () if item.variant_key == "4g/1a"
    )
    return instance


def test_given_cut_trace_when_detected_then_instance_has_its_reason(
    server_url: str, tmp_path: Path
) -> None:
    ((full, frame),) = [
        (run, message["frame"])
        for run in run_pipeline(
            GOLDEN / ATTACH,
            tmp_path / "full",
            server_url,
            last_level=LEVEL_OF_INSTANCES,
        )
        for message in run.list_messages()
        if message["message"] == FIRST_MESSAGE_AFTER_CUT
    ]
    cut = tmp_path / "cut.pcapng"
    source = GOLDEN / ATTACH / full.checklist["trace"]
    subprocess.run(  # noqa: S603 - the paths come from this test
        ["editcap", "-r", str(source), str(cut), f"1-{frame - 1}"],  # noqa: S607
        check=True,
    )

    (part,) = run_pipeline(
        GOLDEN / ATTACH,
        tmp_path / "part",
        server_url,
        last_level=LEVEL_OF_INSTANCES,
        trace=cut,
    )

    whole, instance = _get_attach(full), _get_attach(part)
    assert whole.closed_by is ClosingReason.END
    assert instance.outcome == "incomplete::trace-end"
    assert instance.closed_by is ClosingReason.TRACE_END
    assert instance.confidence.ending == 0
    # Its messages are the first ones of the whole procedure.
    number = len(instance.message_keys)
    assert 0 < number < len(whole.message_keys)
    assert instance.message_keys == whole.message_keys[:number]
    # Two of the eleven messages come after the cut.
    assert instance.confidence.completeness == pytest.approx(9 / 11, 1e-3)
    assert instance.confidence.score == pytest.approx(0.7273, 1e-3)


def test_given_ciphered_accept_when_detected_then_half_a_point(
    server_url: str, tmp_path: Path
) -> None:
    (run,) = run_pipeline(
        GOLDEN / "long/4g/nas-ciphered",
        tmp_path / "data",
        server_url,
        last_level=LEVEL_OF_INSTANCES,
    )

    # Nobody can read the Attach Accept and the Attach Complete. So the end is
    # not known, and the Accept has half a point of the eleven messages.
    instance = _get_attach(run)
    assert instance.outcome == "incomplete::window"
    assert instance.closed_by is ClosingReason.WINDOW
    assert instance.confidence.completeness == pytest.approx(10.5 / 11, 1e-3)
    assert "att_acc" not in {item.ref for item in instance.message_keys}
    assert instance.ciphered_count > 0
