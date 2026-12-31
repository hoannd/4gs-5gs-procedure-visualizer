"""Delete the uploads that nobody continues."""

from datetime import timedelta
from typing import Final

from psim_core.intake.ports.for_storing_uploads import ForStoringUploads
from psim_core.ports.for_queueing_jobs import ForQueueingJobs
from psim_core.ports.for_reading_time import ForReadingTime

IDLE_LIMIT: Final = timedelta(hours=24)


class RemoveIdleUploadsUseCase:
    """Free the disk from files that no trace will get.

    S1 deletes the files that it read. What stays is an upload that broke, one
    that nobody made into a trace, or one of a job that failed.
    """

    def __init__(
        self,
        uploads: ForStoringUploads,
        jobs: ForQueueingJobs,
        time: ForReadingTime,
    ) -> None:
        """Take the ports."""
        self._uploads = uploads
        self._jobs = jobs
        self._time = time

    def execute(self) -> int:
        """Return the number of deleted uploads.

        Raises:
            TemporaryError: The queue does not answer, so nothing goes.
        """
        idle = self._uploads.retrieve_idle(self._time.read() - IDLE_LIMIT)
        # A job of S1 can wait for hours behind a large trace.
        wanted = {
            file.upload_id
            for job in self._jobs.retrieve_open_ingests()
            if job.request.ingest
            for file in job.request.ingest.files
        }
        removed = [item for item in idle if item not in wanted]
        for upload_id in removed:
            self._uploads.remove(upload_id)
        return len(removed)
