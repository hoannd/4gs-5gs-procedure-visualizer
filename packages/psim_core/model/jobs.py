"""Jobs of the pipeline, their events and the users who start them."""

from collections.abc import Mapping
from typing import Final, NewType, Self

from pydantic import Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import Contract, Count, NonNegativeNumber
from psim_core.model.identifiers import InstanceId, TraceId
from psim_core.model.vocabulary import JobEventKind, JobState, Role, Stage

JobId = NewType("JobId", int)

_INSTANCE_STAGES: Final = frozenset({Stage.BIND, Stage.DETAIL, Stage.PUBLISH})


class JobRequest(Contract):
    """One stage on one trace or on one Procedure Instance (C.1.2)."""

    stage: Stage
    trace_id: TraceId
    instance_id: InstanceId | None = None
    # Identifiers only. A job is stored as clear text in the database.
    parameters: Mapping[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check_scope(self) -> Self:
        if (self.stage in _INSTANCE_STAGES) != (self.instance_id is not None):
            raise PydanticCustomError(
                "scope", "S7 to S9 need an instance, S1 to S6 take none"
            )
        return self


class Job(Contract):
    """A request in the queue and its state."""

    job_id: JobId
    request: JobRequest
    state: JobState
    attempts: Count


class JobEvent(Contract):
    """One message about the progress of a job."""

    kind: JobEventKind
    job_id: JobId
    stage: Stage
    frames_done: Count | None = None
    seconds_left: NonNegativeNumber | None = None
    error_code: str | None = None


class Identity(Contract):
    """A person or a program that PSIM knows, with its roles."""

    subject: str
    roles: frozenset[Role]
