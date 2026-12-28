"""Test how the programs read the address of the database."""

from pathlib import Path

import pytest

from psim_adapters.pipeline_factory import read_database_url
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
