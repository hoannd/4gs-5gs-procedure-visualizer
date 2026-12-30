import sys
from pathlib import Path

import pytest

from psim_adapters.wireshark.programs import (
    KEY_LOG_FILE,
    ProgramError,
    open_program,
    prepare_environment,
    run_program,
)
from psim_core.model.errors import ToolError


def _python(code: str) -> list[str]:
    return [sys.executable, "-c", code]


def test_given_program_when_run_then_settings_of_user_are_absent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TZ", "Asia/Bangkok")
    monkeypatch.setenv("PSIM_DATABASE_URL", "secret")
    code = "import os; print(os.environ['TZ'], 'secret' in str(os.environ))"

    assert run_program(_python(code)) == "UTC False\n"


def test_given_failure_when_run_then_message_is_one_line() -> None:
    with pytest.raises(ProgramError) as caught:
        run_program(_python("import sys; sys.exit('one\\ntwo')"))

    assert str(caught.value).endswith("failed: one; two")


def test_given_much_error_text_when_run_then_program_ends() -> None:
    code = "import sys; sys.stderr.write('x' * 10**6); print('end')"

    assert run_program(_python(code)) == "end\n"


def _read_first_line_and_stop(command: list[str]) -> None:
    with open_program(command) as lines:
        raise KeyError(next(lines))


def test_given_reader_that_stops_when_run_then_program_is_killed() -> None:
    code = "import itertools\nfor n in itertools.count(): print(n)"

    with pytest.raises(KeyError, match="0"):
        _read_first_line_and_stop(_python(code))


def test_given_missing_program_when_run_then_image_is_named() -> None:
    with pytest.raises(ToolError, match="image of the worker"):
        run_program(["psim-missing-program"])


def test_given_key_log_when_prepared_then_preference_names_its_file() -> None:
    profile = {"preferences": b"a.b: TRUE", KEY_LOG_FILE: b"secret"}

    with prepare_environment(profile) as environment:
        settings = Path(environment["WIRESHARK_CONFIG_DIR"])
        lines = (settings / "profiles/psim/preferences").read_text()
        name, _, path = lines.splitlines()[-1].partition(": ")

        assert lines.startswith("a.b: TRUE\n")
        assert name == "tls.keylog_file"
        assert Path(path).read_bytes() == b"secret"
        assert settings.stat().st_mode & 0o777 == 0o700
    assert not settings.exists()
