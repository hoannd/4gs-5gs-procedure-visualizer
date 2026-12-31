from collections.abc import Sequence

from psim_core.model.errors import ConflictError, NotFoundError
from psim_core.model.jobs import Job, JobId, JobRequest
from psim_core.model.vocabulary import JobState


class FakeJobsAdapter:
    """Keep the queue in memory. The test sets the state of each job."""

    def __init__(self) -> None:
        self.jobs: dict[JobId, Job] = {}
        self.worker_is_alive = True
        self._last_id = 0

    def enqueue(self, request: JobRequest) -> JobId:
        self._last_id += 1
        job_id = JobId(self._last_id)
        self.jobs[job_id] = Job(
            job_id=job_id, request=request, state=JobState.QUEUED, attempts=0
        )
        return job_id

    def retrieve(self, job_id: JobId) -> Job:
        try:
            return self.jobs[job_id]
        except KeyError:
            raise NotFoundError(f"no job {job_id}") from None

    def retrieve_trace_jobs(self, trace_id: str) -> Sequence[Job]:
        return [
            job
            for job in self.jobs.values()
            if job.request.trace_id == trace_id
        ]

    def retrieve_open_ingests(self) -> Sequence[Job]:
        return [
            job
            for job in self.jobs.values()
            if job.request.ingest
            and job.state in {JobState.QUEUED, JobState.RUNNING}
        ]

    def retrieve_by_key(self, subject: str, key: str) -> Job | None:
        for job in self.jobs.values():
            mark = job.request.client_key
            if mark and (mark.subject, mark.key) == (subject, key):
                return job
        return None

    def remove(self, job_id: JobId) -> None:
        job = self.jobs.get(job_id)
        if job and job.state in {JobState.QUEUED, JobState.RUNNING}:
            raise ConflictError(f"job {job_id} did not end")
        self.jobs.pop(job_id, None)

    def cancel(self, job_id: JobId) -> bool:
        job = self.jobs.get(job_id)
        if job is None or job.state is not JobState.QUEUED:
            return False
        self.set_state(job_id, JobState.CANCELLED)
        return True

    def has_worker(self) -> bool:
        return self.worker_is_alive

    def set_state(self, job_id: JobId, state: JobState) -> None:
        self.jobs[job_id] = self.jobs[job_id].model_copy(
            update={"state": state}
        )
