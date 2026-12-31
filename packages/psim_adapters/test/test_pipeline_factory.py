"""Test how the programs read the address of the database."""

from pathlib import Path

import pytest

from psim_adapters.pipeline_factory import (
    read_concurrency,
    read_database_url,
    read_program_accounts,
)
from psim_core.model.errors import InputDataError

URL = "postgresql://psim@postgres:5432/psim"


@pytest.fixture(autouse=True)
def _set_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PSIM_DATABASE_URL", URL)
    monkeypatch.delenv("PSIM_DATABASE_PASSWORD_FILE", raising=False)


def test_given_no_password_file_when_read_then_url_is_the_same() -> None:
    assert read_database_url() == URL


def test_given_password_file_when_read_then_url_has_escaped_password(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "password").write_text("a/b@c\n")
    monkeypatch.setenv(
        "PSIM_DATABASE_PASSWORD_FILE", str(tmp_path / "password")
    )

    assert read_database_url() == (
        "postgresql://psim:a%2Fb%40c@postgres:5432/psim"
    )


def test_given_wrong_settings_when_read_then_refused_without_values(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("PSIM_DATABASE_PASSWORD_FILE", str(tmp_path / "none"))
    with pytest.raises(InputDataError, match="PSIM_DATABASE_PASSWORD_FILE"):
        read_database_url()

    monkeypatch.setenv("PSIM_DATABASE_URL", "secret-value")
    with pytest.raises(InputDataError) as caught:
        read_database_url()
    assert "secret-value" not in str(caught.value)


def test_given_password_files_when_accounts_read_then_both_or_an_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    api = "PSIM_DATABASE_API_PASSWORD_FILE"
    worker = "PSIM_DATABASE_WORKER_PASSWORD_FILE"
    monkeypatch.delenv(api, raising=False)
    monkeypatch.delenv(worker, raising=False)
    assert read_program_accounts() is None

    (tmp_path / "api").write_text("one\n")
    monkeypatch.setenv(api, str(tmp_path / "api"))
    with pytest.raises(InputDataError, match=worker):
        read_program_accounts()

    (tmp_path / "worker").write_text("\n")
    monkeypatch.setenv(worker, str(tmp_path / "worker"))
    with pytest.raises(InputDataError, match="is empty"):
        read_program_accounts()

    (tmp_path / "worker").write_text("two")
    accounts = read_program_accounts()
    assert accounts
    assert [(item.name, item.password) for item in accounts] == [
        ("psim_api", "one"),
        ("psim_worker", "two"),
    ]
    assert "two" not in repr(accounts)


@pytest.mark.parametrize(
    ("text", "cores", "gigabytes", "count"),
    [
        ("3", 8, 1, 3),
        ("", 8, 24, 6),
        ("", 16, 24, 6),
        ("", 8, 15, 3),
        ("", 8, 2, 1),
        ("", 1, 24, 1),
        ("", None, 24, 1),
    ],
)
def test_given_setting_when_read_then_number_of_processes(
    monkeypatch: pytest.MonkeyPatch,
    text: str,
    cores: int | None,
    gigabytes: int,
    count: int,
) -> None:
    monkeypatch.setattr("os.cpu_count", lambda: cores)
    monkeypatch.setattr(
        "psim_adapters.pipeline_factory.read_memory_bytes",
        lambda: gigabytes << 30,
    )
    monkeypatch.setenv("PSIM_WORKER_CONCURRENCY", text)

    assert read_concurrency() == count


@pytest.mark.parametrize("text", ["0", "-1", "two", "²"])
def test_given_wrong_number_when_read_then_refused(
    monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    monkeypatch.setenv("PSIM_WORKER_CONCURRENCY", text)

    with pytest.raises(InputDataError, match="PSIM_WORKER_CONCURRENCY"):
        read_concurrency()
