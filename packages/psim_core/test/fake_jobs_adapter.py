from psim_core.model.errors import NotFoundError
from psim_core.model.jobs import Job, JobId, JobRequest
from psim_core.model.vocabulary import JobState


class FakeJobsAdapter:
    """Keep the queue in memory. The test sets the state of each job."""

    def __init__(self) -> None:
        self.jobs: dict[JobId, Job] = {}
        self.worker_is_alive = True

    def enqueue(self, request: JobRequest) -> JobId:
        job_id = JobId(len(self.jobs) + 1)
        self.jobs[job_id] = Job(
            job_id=job_id, request=request, state=JobState.QUEUED, attempts=0
        )
        return job_id

    def retrieve(self, job_id: JobId) -> Job:
        try:
            return self.jobs[job_id]
        except KeyError:
            raise NotFoundError(f"no job {job_id}") from None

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
