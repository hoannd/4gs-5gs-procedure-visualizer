import pytest

from psim_core.model.errors import InputDataError
from psim_core.model.key_log import join_key_logs, read_secret_labels

RANDOM = "Ab" * 32
SECRET = "cd" * 48


def test_given_key_log_when_read_then_labels_by_connection() -> None:
    text = (
        f"# made by a server\r\n\r\nCLIENT_RANDOM {RANDOM} {SECRET}\r\n"
        f"SERVER_TRAFFIC_SECRET_0 {'1' * 64} {SECRET}\n"
        f"CLIENT_TRAFFIC_SECRET_0 {'1' * 64} {SECRET}"
    )

    assert read_secret_labels(text.encode()) == {
        RANDOM.lower(): {"CLIENT_RANDOM"},
        "1" * 64: {"SERVER_TRAFFIC_SECRET_0", "CLIENT_TRAFFIC_SECRET_0"},
    }


@pytest.mark.parametrize(
    "line",
    [
        f"CLIENT_RANDOM {RANDOM[2:]} {SECRET}",
        f"CLIENT_RANDOM {RANDOM} {SECRET}0",
        f"CLIENT_RANDOM {RANDOM}",
        f"{RANDOM} {SECRET}",
    ],
)
def test_given_wrong_line_when_read_then_error_has_no_secret(
    line: str,
) -> None:
    with pytest.raises(InputDataError) as caught:
        read_secret_labels(f"# first\n{line}\n".encode())

    assert "line 2" in str(caught.value)
    assert "cdcd" not in str(caught.value)
    assert RANDOM[2:] not in str(caught.value)


def test_given_no_secret_when_read_then_error() -> None:
    with pytest.raises(InputDataError, match="no secret"):
        read_secret_labels(b"# nothing\n")


def test_given_no_line_end_when_joined_then_lines_stay_apart() -> None:
    assert join_key_logs((b"a", b"b\n")) == b"a\nb\n"
