from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

import pytest

from psim_core.model.errors import (
    InputDataError,
    RateLimitError,
    RepeatedKeyError,
)
from psim_core.model.jobs import ClientKey, JobId, JobRequest
from psim_core.model.vocabulary import JobState, Stage
from psim_core.policy.repeated_requests import RepeatedRequests
from psim_core.policy.request_rates import RateLimit, RequestRates
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.test.audit_samples import NOW
from psim_core.test.catalog_samples import TRACE_ID
from psim_core.test.fake_jobs_adapter import FakeJobsAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter

PROBE = JobRequest(stage=Stage.PROBE, trace_id=TRACE_ID)
KEY = ClientKey(subject="lan", key="k" * 16, fingerprint="1" * 64)


def _queue(jobs: ForQueueingJobs) -> JobId:
    return jobs.enqueue(PROBE)


def _build(jobs: FakeJobsAdapter, burst: int = 10) -> RepeatedRequests:
    limit = RateLimit(burst=burst, per_second=1)
    return RepeatedRequests(jobs, RequestRates(FakeTimeAdapter(NOW), limit))


def test_given_same_key_when_sent_again_then_one_job_also_after_its_end() -> (
    None
):
    jobs = FakeJobsAdapter()
    first = _build(jobs).queue_once("lan", KEY, _queue)
    jobs.set_state(first, JobState.SUCCEEDED)

    # Another process has nothing in its memory, and still finds the job.
    again = _build(jobs).queue_once("lan", KEY, _queue)

    assert again == first
    assert jobs.retrieve(first).request.client_key == KEY


def test_given_same_key_at_once_when_sent_then_one_job() -> None:
    jobs = FakeJobsAdapter()
    repeats = _build(jobs)

    with ThreadPoolExecutor() as pool:
        answers = set(
            pool.map(
                lambda _: repeats.queue_once("lan", KEY, _queue), range(20)
            )
        )

    assert answers == set(jobs.jobs)
    assert len(answers) == 1


def test_given_key_of_other_request_when_sent_then_refused() -> None:
    jobs = FakeJobsAdapter()
    repeats = _build(jobs)
    repeats.queue_once("lan", KEY, _queue)

    other = KEY.model_copy(update={"fingerprint": "2" * 64})
    with pytest.raises(RepeatedKeyError):
        repeats.queue_once("lan", other, _queue)

    assert len(jobs.jobs) == 1


@pytest.mark.parametrize(
    "build_key",
    [
        pytest.param(lambda: None, id="no_key"),
        pytest.param(
            lambda: KEY.model_copy(update={"subject": "minh"}),
            id="same_key_of_another_person",
        ),
    ],
)
def test_given_nothing_in_common_when_sent_then_second_job(
    build_key: Callable[[], ClientKey | None],
) -> None:
    jobs = FakeJobsAdapter()
    repeats = _build(jobs)
    repeats.queue_once("lan", KEY, _queue)

    repeats.queue_once("minh", build_key(), _queue)

    assert len(jobs.jobs) == 2


def test_given_refused_request_when_sent_again_then_key_is_still_free() -> None:
    jobs = FakeJobsAdapter()
    repeats = _build(jobs)

    def refuse(_: ForQueueingJobs) -> JobId:
        raise InputDataError("the upload is not complete")

    with pytest.raises(InputDataError):
        repeats.queue_once("lan", KEY, refuse)

    assert repeats.queue_once("lan", KEY, _queue) in jobs.jobs


def test_given_limit_when_reached_then_known_job_still_returns() -> None:
    jobs = FakeJobsAdapter()
    repeats = _build(jobs, burst=1)
    first = repeats.queue_once("lan", KEY, _queue)

    assert repeats.queue_once("lan", KEY, _queue) == first
    with pytest.raises(RateLimitError):
        repeats.queue_once("lan", None, _queue)
