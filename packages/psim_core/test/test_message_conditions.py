import pytest

from psim_core.model.durations import parse_duration
from psim_core.model.errors import InputDataError
from psim_core.test.signalling_samples import build_message


@pytest.mark.parametrize(
    ("text", "nanoseconds"),
    [("10ms", 10_000_000), ("2s", 2 * 10**9), ("1m", 60 * 10**9)],
)
def test_given_duration_when_parsed_then_nanoseconds(
    text: str, nanoseconds: int
) -> None:
    assert parse_duration(text) == nanoseconds


@pytest.mark.parametrize("text", ["", "10", "-1s", "1.5s", "10s "])
def test_given_other_text_when_parsed_then_error(text: str) -> None:
    with pytest.raises(InputDataError):
        parse_duration(text)


@pytest.mark.parametrize(
    ("where", "expected"),
    [
        ({}, True),
        ({"cause": "idle", "kind": "indication"}, True),
        ({"attrs.direction": "up", "cause_class": "reject"}, True),
        ({"attrs.other": "up"}, False),
        ({"cause": "idle", "kind": "request"}, False),
        ({"unknown": "x"}, False),
    ],
)
def test_given_values_when_compared_then_all_must_agree(
    where: dict[str, str], *, expected: bool
) -> None:
    record = build_message(
        1,
        "radio.Ask",
        cause="idle",
        cause_class="reject",
        attrs={"direction": "up"},
    )

    assert record.meets(where) is expected
