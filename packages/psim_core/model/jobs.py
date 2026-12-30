"""Jobs of the pipeline, their events and the users who start them."""

from collections.abc import Mapping
from typing import Final, NewType, Self

from pydantic import Field, model_validator
from pydantic_core import PydanticCustomError

from psim_core.model.contract import (
    Contract,
    Count,
    NonEmptyTuple,
    NonNegativeNumber,
    UniqueTuple,
)
from psim_core.model.identifiers import InstanceId, KeyId, TraceId
from psim_core.model.topology_map import TopologyMap
from psim_core.model.uploads import UploadId
from psim_core.model.vocabulary import (
    ActorMethod,
    JobEventKind,
    JobState,
    Role,
    Stage,
    TraceClass,
)

JobId = NewType("JobId", int)

# Parameters of a job: the manifest for S4 and S5, and the correlation for S6.
MANIFEST_PARAMETER: Final = "manifest_id"
CORRELATION_PARAMETER: Final = "correlation_rev"

_INSTANCE_STAGES: Final = frozenset({Stage.BIND, Stage.DETAIL, Stage.PUBLISH})
# S2 runs again with the keys of the request before S3 (ADR-PSIM-058).
_DECIPHER_STAGES: Final = frozenset({Stage.PROBE, Stage.DECIPHER})


class UploadReference(Contract):
    """A complete upload, and the name of its capture point."""

    upload_id: UploadId
    capture_point: str = Field(min_length=1, max_length=64)


class Identity(Contract):
    """A person or a program that PSIM knows, with its roles."""

    subject: str = Field(min_length=1)
    # The login name, for people. It can change, and the subject cannot.
    name: str | None = None
    roles: frozenset[Role]
    # A separate permission of a person, not a part of a role (G.1.2).
    raw_permission: bool = False
    # The login, as the identity provider names it.
    session_id: str | None = None


class Requester(Contract):
    """Who may do an operation, for the audit log (table G1-6)."""

    subject: str = Field(min_length=1)
    name: str | None = None
    # The role that allows it. None for a person whom the policy refused.
    role: Role | None = None
    method: ActorMethod
    origin_address: str | None = None
    session_id: str | None = None


class IngestRequest(Contract):
    """The files of one capture session, which S1 makes into a trace."""

    trace_class: TraceClass
    files: NonEmptyTuple[UploadReference]
    # Who sent the files, when a person did it through the API.
    requester: Requester | None = None
    # Offset by capture point, for the clocks that a person knows.
    clock_offsets_ns: Mapping[str, int] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check_clocks(self) -> Self:
        points = {file.capture_point for file in self.files}
        if not points.issuperset(self.clock_offsets_ns):
            raise PydanticCustomError(
                "clock", "a clock offset names a point without a file"
            )
        return self


class DecipherRequest(Contract):
    """What a person chose for a new Decode Manifest.

    The worker adds the versions of its programs and rules. The Topology Map
    has the nodes of the network, and no subscriber data.
    """

    topology: TopologyMap
    # References only. The worker reads the values from the Key Store.
    key_ids: UniqueTuple[KeyId] = ()
    # Ports of this trace, in the form of `tshark -d`.
    decode_as: UniqueTuple[str] = ()
    requester: Requester


class JobRequest(Contract):
    """One stage on one trace or on one Procedure Instance (C.1.2)."""

    stage: Stage
    # S1 calculates the trace ID, so its request has the uploads instead.
    trace_id: TraceId | None = None
    ingest: IngestRequest | None = None
    # With it, S2 leads to S3 and the stages after it.
    decipher: DecipherRequest | None = None
    instance_id: InstanceId | None = None
    # Identifiers only. A job is stored as clear text in the database.
    parameters: Mapping[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check_scope(self) -> Self:
        if (self.stage in _INSTANCE_STAGES) != (self.instance_id is not None):
            raise PydanticCustomError(
                "scope", "S7 to S9 need an instance, S1 to S6 take none"
            )
        if (self.stage is Stage.INGEST) != (self.ingest is not None):
            raise PydanticCustomError(
                "scope", "S1 needs uploads, the other stages take none"
            )
        if (self.stage is Stage.INGEST) == (self.trace_id is not None):
            raise PydanticCustomError(
                "scope", "S2 to S9 need a trace, S1 takes none"
            )
        if self.decipher is None:
            if self.stage is Stage.DECIPHER:
                raise PydanticCustomError("scope", "S3 needs its choices")
        elif (
            self.stage not in _DECIPHER_STAGES
            or self.decipher.topology.trace != self.trace_id
        ):
            raise PydanticCustomError(
                "scope", "only S2 and S3 take a Topology Map, of their trace"
            )
        return self


class Job(Contract):
    """A request in the queue and its state."""

    job_id: JobId
    request: JobRequest
    state: JobState
    attempts: Count


class JobError(Contract):
    """Why a job failed. The text has no key and no subscriber data."""

    code: str
    detail: str


class JobOutcome(Contract):
    """What the last run of a job gave: a result or an error."""

    job_id: JobId
    # Answer of the stage, such as the trace ID of S1.
    result: str | None = None
    # Job of the next stage, when the pipeline continues by itself.
    next_job_id: JobId | None = None
    error: JobError | None = None

    @model_validator(mode="after")
    def _check_result(self) -> Self:
        if (self.result is None) == (self.error is None):
            raise PydanticCustomError(
                "outcome", "an outcome has a result or an error"
            )
        return self


class JobEvent(Contract):
    """One message about the progress of a job."""

    kind: JobEventKind
    job_id: JobId
    stage: Stage
    frames_done: Count | None = None
    seconds_left: NonNegativeNumber | None = None
    error_code: str | None = None
