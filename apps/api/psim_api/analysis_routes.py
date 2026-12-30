"""Endpoints for the stages S2 to S6 and their results (SAD B7-3).

Lists of UEs and messages have the real identifiers of the trace. The use
cases give them only to its Trace Custodians and Reviewers.
"""

from collections.abc import Sequence
from http import HTTPStatus
from typing import Annotated, Final

from fastapi import APIRouter, Query, Response
from pydantic import BaseModel, ConfigDict, Field

from psim_api.job_views import PREFIX, JobView, build_job_view
from psim_api.problems import Problem
from psim_api.services import CallerParameter, Services, ServicesParameter
from psim_core.correlation.usecases.list_contexts_use_case import (
    ContextQuery,
    ListContextsUseCase,
)
from psim_core.correlation.usecases.queue_correlation_use_case import (
    QueueCorrelationUseCase,
)
from psim_core.correlation.usecases.read_ue_timeline_use_case import (
    ReadUETimelineUseCase,
    TimelineQuery,
)
from psim_core.decoding.usecases.queue_decipher_use_case import (
    QueueDecipherUseCase,
)
from psim_core.decoding.usecases.read_decode_report_use_case import (
    ReadDecodeReportUseCase,
)
from psim_core.decoding.usecases.read_manifest_use_case import (
    ReadManifestUseCase,
)
from psim_core.decoding.usecases.read_probe_use_case import ReadProbeUseCase
from psim_core.detection.usecases.list_instances_use_case import (
    InstanceQuery,
    ListInstancesUseCase,
)
from psim_core.detection.usecases.queue_detection_use_case import (
    QueueDetectionUseCase,
)
from psim_core.detection.usecases.rank_instances_use_case import (
    RankInstancesUseCase,
)
from psim_core.detection.usecases.read_instance_use_case import (
    ReadInstanceUseCase,
)
from psim_core.model import (
    CorrelationRun,
    DecodeManifest,
    DecodeReport,
    DetectionRun,
    MessageRecord,
    ProcedureInstance,
    TopologyMap,
    UEContext,
)
from psim_core.model.jobs import JobId
from psim_core.model.link_rules import LinkRuleKind, LinkStrength
from psim_core.model.paging import PageRequest
from psim_core.model.topology_draft import TopologyDraft
from psim_core.model.trace_reports import ProbeReport
from psim_core.model.vocabulary import InputKind

_PAGE_SIZE: Final = 100
_PAGE_LIMIT: Final = 500

router = APIRouter(
    prefix=PREFIX,
    responses={"default": {"model": Problem, "description": "Problem"}},
)


class ProbeView(BaseModel):
    """What the last job of S2 found in a trace."""

    report: ProbeReport
    # The nodes that S2 suggests. A person corrects them for the manifest.
    topology_draft: TopologyDraft


class NewNode(BaseModel):
    """One node of the Topology Map."""

    model_config = ConfigDict(extra="forbid")

    name: str
    # Two or more functions of one node go into a list.
    type: str | list[str]
    group: str | None = None
    addresses: list[str]


class NewManifest(BaseModel):
    """The choices of a person for a new Decode Manifest."""

    model_config = ConfigDict(extra="forbid")

    nodes: list[NewNode]
    # Keys that the Key Store has already, never their values.
    key_ids: list[str] = Field(default_factory=list)
    # Ports of this trace, such as `tcp.port==8080,http2`.
    decode_as: list[str] = Field(default_factory=list)


class ManifestView(BaseModel):
    """A manifest and the runs whose results the lists show."""

    manifest: DecodeManifest
    correlation: CorrelationRun | None
    detection: DetectionRun | None


class ContextPage(BaseModel):
    """Some UEs of a correlation, in the order of their numbers."""

    correlation: CorrelationRun
    items: Sequence[UEContext]
    next_cursor: str | None


class LinkedMessageView(BaseModel):
    """A message of a UE, and the rule that linked it."""

    message: MessageRecord
    link: LinkRuleKind | None
    strength: LinkStrength | None


class TimelinePage(BaseModel):
    """Some messages of a UE, in the order of time."""

    items: Sequence[LinkedMessageView]
    next_cursor: str | None


class RankedInstanceView(BaseModel):
    """An instance and its place in its variant, from 1."""

    instance: ProcedureInstance
    rank: int
    # Matched messages that PSIM could read only in part.
    partial_messages: int


class InstancePage(BaseModel):
    """Some instances of a detection, in the order of `psim detect`."""

    detection: DetectionRun
    input_kind: InputKind
    # The instance to open at once. None when a person must choose.
    proposed: str | None
    items: Sequence[RankedInstanceView]
    next_cursor: str | None


class PageParameters(BaseModel):
    """Which page of a list to return."""

    model_config = ConfigDict(extra="forbid")

    limit: int = Field(default=_PAGE_SIZE, ge=1, le=_PAGE_LIMIT)
    # `next_cursor` of the page before.
    cursor: str | None = None

    def build_page(self) -> PageRequest:
        """Return the page in the form of the use cases."""
        return PageRequest(self.limit, self.cursor)


class ContextParameters(PageParameters):
    """Filters of the UEs. Times are nanoseconds since the epoch."""

    correlation: str | None = None
    # The proxy hides this value in its log.
    identifier: str | None = None
    interface: str | None = None
    start: int | None = Field(default=None, ge=0)
    end: int | None = Field(default=None, ge=0)


class TimelineParameters(PageParameters):
    """Filters of the messages. Times are nanoseconds since the epoch."""

    interface: str | None = None
    start: int | None = Field(default=None, ge=0)
    end: int | None = Field(default=None, ge=0)


class InstanceParameters(PageParameters):
    """Filters of the instances."""

    detection: str | None = None
    variant: str | None = None
    # The whole outcome, or only its class, such as `success`.
    outcome: str | None = None
    min_confidence: float = Field(default=0, ge=0, le=1)


@router.get("/traces/{trace_id}/probe")
def get_probe(
    caller: CallerParameter, trace_id: str, services: ServicesParameter
) -> ProbeView:
    """Return the last Probe report, and the draft of the Topology Map."""
    use_case = ReadProbeUseCase(
        services.entries, services.artifacts, services.guard
    )
    report, draft = use_case.execute(trace_id, caller)
    return ProbeView(report=report, topology_draft=draft)


@router.post("/traces/{trace_id}/manifests", status_code=HTTPStatus.ACCEPTED)
def create_manifest(
    caller: CallerParameter,
    trace_id: str,
    manifest: NewManifest,
    response: Response,
    services: ServicesParameter,
) -> JobView:
    """Queue S2 with the given keys. S3 to S6 follow by themselves."""
    topology = TopologyMap.from_document(
        {
            "schema_version": 1,
            "trace": trace_id,
            "nodes": [
                node.model_dump(exclude_none=True) for node in manifest.nodes
            ],
        }
    )
    use_case = QueueDecipherUseCase(
        services.jobs, services.entries, services.guard
    )
    job_id = use_case.execute(
        topology, manifest.key_ids, manifest.decode_as, caller
    )
    return _accept(job_id, response, services)


@router.get("/manifests/{manifest_id}")
def get_manifest(
    caller: CallerParameter, manifest_id: str, services: ServicesParameter
) -> ManifestView:
    """Return a Decode Manifest, and its current correlation and detection."""
    use_case = ReadManifestUseCase(services.entries, services.guard)
    details = use_case.execute(manifest_id, caller)
    return ManifestView(
        manifest=details.manifest,
        correlation=details.correlation,
        detection=details.detection,
    )


@router.get("/manifests/{manifest_id}/report")
def get_decode_report(
    caller: CallerParameter, manifest_id: str, services: ServicesParameter
) -> DecodeReport:
    """Return how well PSIM could read the trace with this manifest."""
    use_case = ReadDecodeReportUseCase(
        services.entries, services.artifacts, services.guard
    )
    return use_case.execute(manifest_id, caller)


@router.post(
    "/manifests/{manifest_id}/correlations", status_code=HTTPStatus.ACCEPTED
)
def create_correlation(
    caller: CallerParameter,
    manifest_id: str,
    response: Response,
    services: ServicesParameter,
) -> JobView:
    """Queue S5 again. S6 follows by itself."""
    use_case = QueueCorrelationUseCase(
        services.jobs, services.entries, services.guard
    )
    job_id = use_case.execute(manifest_id, caller)
    return _accept(job_id, response, services)


@router.post(
    "/manifests/{manifest_id}/detections", status_code=HTTPStatus.ACCEPTED
)
def create_detection(
    caller: CallerParameter,
    manifest_id: str,
    response: Response,
    services: ServicesParameter,
) -> JobView:
    """Queue S6 again, on the current correlation."""
    use_case = QueueDetectionUseCase(
        services.jobs, services.entries, services.guard
    )
    job_id = use_case.execute(manifest_id, caller)
    return _accept(job_id, response, services)


@router.get("/manifests/{manifest_id}/ues")
def list_ues(
    caller: CallerParameter,
    manifest_id: str,
    query: Annotated[ContextParameters, Query()],
    services: ServicesParameter,
) -> ContextPage:
    """Return the UEs of the current or of another correlation."""
    use_case = ListContextsUseCase(services.entries, services.guard)
    found = use_case.execute(
        manifest_id,
        ContextQuery(
            correlation_rev=query.correlation,
            identifier=query.identifier,
            interface=query.interface,
            start=query.start,
            end=query.end,
        ),
        query.build_page(),
        caller,
    )
    return ContextPage(
        correlation=found.correlation,
        items=found.page.items,
        next_cursor=found.page.next_cursor,
    )


@router.get("/ues/{ue_id}/timeline")
def get_ue_timeline(
    caller: CallerParameter,
    ue_id: str,
    query: Annotated[TimelineParameters, Query()],
    services: ServicesParameter,
) -> TimelinePage:
    """Return the messages of one UE, without copies of a message."""
    use_case = ReadUETimelineUseCase(
        services.index, services.timelines, services.entries, services.guard
    )
    page = use_case.execute(
        ue_id,
        TimelineQuery(
            interface=query.interface, start=query.start, end=query.end
        ),
        query.build_page(),
        caller,
    )
    return TimelinePage(
        items=[
            LinkedMessageView(
                message=item.record, link=item.link, strength=item.strength
            )
            for item in page.items
        ],
        next_cursor=page.next_cursor,
    )


@router.get("/manifests/{manifest_id}/instances")
def list_instances(
    caller: CallerParameter,
    manifest_id: str,
    query: Annotated[InstanceParameters, Query()],
    services: ServicesParameter,
) -> InstancePage:
    """Return the instances of the current or of another detection."""
    use_case = ListInstancesUseCase(
        RankInstancesUseCase(
            services.index, services.content, services.entries
        ),
        services.entries,
        services.guard,
    )
    found = use_case.execute(
        manifest_id,
        InstanceQuery(
            detection_rev=query.detection,
            variant_key=query.variant,
            outcome=query.outcome,
            min_confidence=query.min_confidence,
        ),
        query.build_page(),
        caller,
    )
    return InstancePage(
        detection=found.detection,
        input_kind=found.input_kind,
        proposed=found.proposed_id,
        items=[
            RankedInstanceView(
                instance=item.instance,
                rank=item.rank,
                partial_messages=item.partial_messages,
            )
            for item in found.page.items
        ],
        next_cursor=found.page.next_cursor,
    )


@router.get("/instances/{instance_id}")
def get_instance(
    caller: CallerParameter, instance_id: str, services: ServicesParameter
) -> ProcedureInstance:
    """Return one Procedure Instance."""
    use_case = ReadInstanceUseCase(services.entries, services.guard)
    return use_case.execute(instance_id, caller)


def _accept(job_id: JobId, response: Response, services: Services) -> JobView:
    response.headers["Location"] = f"{PREFIX}/jobs/{job_id}"
    return build_job_view(services.jobs.retrieve(job_id))
