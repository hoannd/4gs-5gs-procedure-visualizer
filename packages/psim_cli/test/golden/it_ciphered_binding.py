"""Compare the bindings of ciphered traces with the lists of a person.

The person wrote each checklist with the keys, and the pipeline has none. So
the checklist says which message the step really is.
"""

import os
from collections.abc import Mapping
from pathlib import Path
from typing import Final, NamedTuple

import pytest

from psim_cli.test.golden.golden_run import (
    CIPHERED_NOTE,
    GOLDEN,
    LEVEL_OF_CONTEXTS,
    GoldenRun,
    run_pipeline,
)
from psim_core.model import Binding
from psim_core.model.vocabulary import BindingMethod, BindingState

pytestmark = pytest.mark.integration


class CipheredTrace(NamedTuple):
    # The bound variants, and the reasons of their ciphered steps.
    reasons: Mapping[str, set[str]]
    method: BindingMethod


TRACES: Final = {
    "long/4g/nas-ciphered": CipheredTrace(
        {"4g/1a": {"nas_no_key"}, "4g/3a": set(), "4g/4a": set()},
        BindingMethod.POSITIONAL,
    ),
    "long/5g/nas-ciphered": CipheredTrace(
        {"5g/3a": set(), "5g/4a": {"nas_no_context"}},
        BindingMethod.POSITIONAL,
    ),
    "long/5g/sbi-tls": CipheredTrace(
        {"5g/3a": {"tls_no_secret"}, "5g/4a": {"tls_no_secret"}},
        BindingMethod.WINDOW,
    ),
}


@pytest.mark.parametrize("name", TRACES)
def test_given_no_key_when_bound_then_each_step_as_the_person_read_it(
    name: str, tmp_path: Path, content: Path
) -> None:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-golden`")
    trace = TRACES[name]
    (run,) = run_pipeline(
        GOLDEN / name,
        tmp_path,
        server_url,
        last_level=LEVEL_OF_CONTEXTS,
        bound_variants=tuple(trace.reasons),
        content=content,
    )

    for variant, reasons in trace.reasons.items():
        ciphered = _check_steps(run, variant)
        assert {item.reason for item in ciphered} == reasons
        assert {item.method for item in ciphered} <= {trace.method}
        if trace.method is BindingMethod.WINDOW:
            for item in ciphered:
                _check_connections(item)


def _check_connections(binding: Binding) -> None:
    """Check what is known about TLS without a key (table C3-13)."""
    assert binding.hidden_connections, binding
    for connection in binding.hidden_connections:
        assert connection.version in {"TLS 1.2", "TLS 1.3"}
        assert (connection.server_name or "").endswith(".psim.test")
        assert 0 < (connection.records or 0) < (connection.size or 0)


def _check_steps(run: GoldenRun, variant: str) -> list[Binding]:
    """Compare each step, and return the ciphered ones."""
    (messages,) = (
        {item["step"]: item for item in procedure["messages"]}
        for procedure in run.list_procedures()
        if procedure["variant"] == variant
    )
    ciphered = []
    for item in run.bindings[variant]:
        step = item.step_id.removeprefix(f"{variant}/").removeprefix("main/")
        message = messages.pop(step, None)
        if message is None:
            assert item.state is BindingState.NO_PACKET, item
            continue
        keys = {record.key for record in run.find_messages(message)}
        assert set(item.message_keys) <= keys, item
        # Inside TLS, not even the borders of the messages are known.
        assert bool(item.message_keys) == bool(keys), item
        is_ciphered = not keys or message["message"].endswith(CIPHERED_NOTE)
        assert is_ciphered == (item.state is BindingState.CIPHERED), item
        if is_ciphered:
            ciphered.append(item)
    # Each message of the person belongs to a step.
    assert messages == {}
    return ciphered
