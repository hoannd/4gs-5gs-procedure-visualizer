"""Give a request that comes twice only one job (SAD B.7.1)."""

from collections.abc import Callable, Sequence
from threading import Lock

from psim_core.model.errors import RepeatedKeyError
from psim_core.model.jobs import ClientKey, Job, JobId, JobRequest
from psim_core.policy.request_rates import RequestRates
from psim_core.ports.for_queueing_jobs import ForQueueingJobs


class RepeatedRequests:
    """Queue a job once for each key of a client.

    The job itself has the key. So a stop of the API between two steps never
    leaves a key without its job, or a job without its key. The lock works in
    one process, and an installation has one process of the API.
    """

    def __init__(self, jobs: ForQueueingJobs, rates: RequestRates) -> None:
        """Take the queue, and the limit for new jobs."""
        self._jobs = jobs
        self._rates = rates
        self._lock = Lock()

    def queue_once(
        self,
        subject: str,
        client_key: ClientKey | None,
        queue: Callable[[ForQueueingJobs], JobId],
    ) -> JobId:
        """Return the job of this request, a new one or the known one.

        Args:
            subject: The person who asks.
            client_key: The key of the request, when the client sent one.
            queue: Checks the request and adds its job to the given queue.

        Raises:
            RepeatedKeyError: Another request had this key.
            RateLimitError: The person asked for too many jobs.
        """
        if client_key is None:
            self._rates.take(subject)
            return queue(self._jobs)
        with self._lock:
            known = self._jobs.retrieve_by_key(
                client_key.subject, client_key.key
            )
            if known is None:
                self._rates.take(subject)
                return queue(_MarkingQueue(self._jobs, client_key))
        if known.request.client_key != client_key:
            raise RepeatedKeyError(
                "this Idempotency-Key belongs to another request, "
                "send a new key"
            )
        return known.job_id


class _MarkingQueue:
    """The queue, which writes the key of the client into a new job."""

    def __init__(self, jobs: ForQueueingJobs, client_key: ClientKey) -> None:
        self._jobs = jobs
        self._client_key = client_key

    def enqueue(self, request: JobRequest) -> JobId:
        return self._jobs.enqueue(
            request.model_copy(update={"client_key": self._client_key})
        )

    def retrieve(self, job_id: JobId) -> Job:
        return self._jobs.retrieve(job_id)

    def retrieve_trace_jobs(self, trace_id: str) -> Sequence[Job]:
        return self._jobs.retrieve_trace_jobs(trace_id)

    def retrieve_open_ingests(self) -> Sequence[Job]:
        return self._jobs.retrieve_open_ingests()

    def retrieve_by_key(self, subject: str, key: str) -> Job | None:
        return self._jobs.retrieve_by_key(subject, key)

    def remove(self, job_id: JobId) -> None:
        self._jobs.remove(job_id)

    def cancel(self, job_id: JobId) -> bool:
        return self._jobs.cancel(job_id)

    def has_worker(self) -> bool:
        return self._jobs.has_worker()
