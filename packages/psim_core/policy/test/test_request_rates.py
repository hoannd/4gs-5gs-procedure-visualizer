from datetime import timedelta

import pytest

from psim_core.model.errors import RateLimitError
from psim_core.policy import request_rates
from psim_core.policy.request_rates import RateLimit, RequestRates
from psim_core.test.audit_samples import NOW
from psim_core.test.fake_time_adapter import FakeTimeAdapter

LIMIT = RateLimit(burst=2, per_second=0.5)


def test_given_burst_when_over_then_person_waits_and_others_do_not() -> None:
    time = FakeTimeAdapter(NOW)
    rates = RequestRates(time, LIMIT)
    for _ in range(LIMIT.burst):
        rates.take("lan")

    with pytest.raises(RateLimitError) as caught:
        rates.take("lan")
    assert caught.value.wait_seconds == 2
    rates.take("minh")

    time.now += timedelta(seconds=2)
    rates.take("lan")
    with pytest.raises(RateLimitError):
        rates.take("lan")


def test_given_long_pause_when_taken_then_no_more_than_the_burst() -> None:
    time = FakeTimeAdapter(NOW)
    rates = RequestRates(time, LIMIT)
    rates.take("lan")
    time.now += timedelta(days=1)

    for _ in range(LIMIT.burst):
        rates.take("lan")
    with pytest.raises(RateLimitError):
        rates.take("lan")


def test_given_clock_set_back_when_taken_then_the_wait_stays_short() -> None:
    time = FakeTimeAdapter(NOW)
    rates = RequestRates(time, LIMIT)
    for _ in range(LIMIT.burst):
        rates.take("lan")
    time.now -= timedelta(days=1)

    with pytest.raises(RateLimitError) as caught:
        rates.take("lan")
    assert caught.value.wait_seconds == 2
    time.now += timedelta(seconds=2)
    rates.take("lan")


def test_given_many_people_when_taken_then_only_quiet_ones_are_forgotten(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(request_rates, "_KNOWN_PEOPLE", 2)
    time = FakeTimeAdapter(NOW)
    rates = RequestRates(time, LIMIT)
    rates.take("quiet")
    time.now += timedelta(seconds=10)
    for _ in range(LIMIT.burst):
        rates.take("busy")

    rates.take("new")

    with pytest.raises(RateLimitError):
        rates.take("busy")
