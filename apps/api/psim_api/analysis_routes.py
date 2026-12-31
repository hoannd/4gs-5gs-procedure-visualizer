"""Endpoints for the stages S2 to S6 and their results (SAD B7-3).

Lists of UEs and messages have the real identifiers of the trace. The use
cases give them only to its Trace Custodians and Reviewers.
"""

from collections.abc import Mapping, Sequence
from http import HTTPStatus
from typing import Annotated, Self

from fastapi import APIRouter, Query, Response
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)
from pydantic_core import PydanticCustomError

from psim_api.job_views import PREFIX, JobView, accept_job
from psim_api.paging import PageParameters
from psim_api.parameters import ContentRev
from psim_api.problems import Problem
from psim_api.services import CallerParameter, ServicesParameter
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
from psim_core.decoding.usecases.list_manifests_use_case import (
    ListManifestsUseCase,
    ManifestSummary,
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
from psim_core.decoding.usecases.read_message_detail_use_case import (
    ReadMessageDetailUseCase,
)
from psim_core.decoding.usecases.read_probe_use_case import ReadProbeUseCase
from psim_core.decoding.usecases.read_topology_use_case import (
    ReadTopologyUseCase,
)
from psim_core.decoding.usecases.save_topology_use_case import (
    SaveTopologyUseCase,
)
from psim_core.detection.signature_matcher import SUCCESS
from psim_core.detection.usecases.create_instance_use_case import (
    CreateInstanceUseCase,
    NewInstance,
)
from psim_core.detection.usecases.list_detections_use_case import (
    ListDetectionsUseCase,
)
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
from psim_core.model.catalog import SavedTopology
from psim_core.model.evidence_pack import Outcome
from psim_core.model.identifiers import MessageKey, VariantKey
from psim_core.model.link_rules import LinkRuleKind, LinkStrength
from psim_core.model.topology_draft import TopologyDraft
from psim_core.model.trace_reports import IngestReport, ProbeReport
from psim_core.model.vocabulary import InputKind

router = APIRouter(
    prefix=PREFIX,
    responses={"default": {"model": Problem, "description": "Problem"}},
)


class ProbeView(BaseModel):
    """What S1 and the last job of S2 found in a trace."""

    ingest: IngestReport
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


class NewTopology(BaseModel):
    """The nodes that a person gives for a trace."""

    model_config = ConfigDict(extra="forbid")

    nodes: list[NewNode]

    def build_map(self, trace_id: str) -> TopologyMap:
        """Return the Topology Map of a trace.

        Raises:
            InputDataError: A node breaks the contract.
        """
        return TopologyMap.from_document(
            {
                "schema_version": 1,
                "trace": trace_id,
                "nodes": [
                    node.model_dump(exclude_none=True) for node in self.nodes
                ],
            }
        )


class TopologyView(BaseModel):
    """The saved Topology Map. None until a person saves one."""

    saved: SavedTopology | None


class NewManifest(NewTopology):
    """The choices of a person for a new Decode Manifest."""

    # Keys that the Key Store has already, never their values.
    key_ids: list[str] = Field(default_factory=list)
    # Ports of this trace, such as `tcp.port==8080,http2`.
    decode_as: list[str] = Field(default_factory=list)


class ManifestView(BaseModel):
    """A manifest and the runs whose results the lists show."""

    manifest: DecodeManifest
    correlation: CorrelationRun | None
    detection: DetectionRun | None


class ManifestLine(BaseModel):
    """A manifest in the list of its trace, and what it gave."""

    manifest_id: str
    created_by: str
    created_at: AwareDatetime
    topology_rev: str
    wireshark: str
    # NAS messages that S3 could read, and that nobody could read. None until
    # S4 is complete.
    deciphered: int | None
    ciphered: int | None
    # The current detection. None until S6 is complete.
    detection_rev: str | None
    signature_rev: str | None
    # Number of instances by variant.
    variants: Mapping[str, int]


class ManifestPage(BaseModel):
    """Some manifests of a trace, the newest one first."""

    items: Sequence[ManifestLine]
    next_cursor: str | None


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
    # Steps that will probably have a message. None without a scenario.
    expected_steps: int | None
    # Matched messages that PSIM could read only in part.
    partial_messages: int


class InstancePage(BaseModel):
    """Some instances of a detection, in the order of `psim detect`."""

    trace_id: str
    detection: DetectionRun
    input_kind: InputKind
    # The instance to open at once. None when a person must choose.
    proposed: str | None
    items: Sequence[RankedInstanceView]
    next_cursor: str | None


class DetectionLine(BaseModel):
    """One run of S6 in the list of a manifest."""

    detection_rev: str
    correlation_rev: str
    signature_rev: str
    # None for a run of an older version of PSIM.
    detected_at: AwareDatetime | None
    # The lists of the UEs and of the instances come from this run.
    is_current: bool
    # Number of instances, by variant.
    variants: Mapping[str, int]


class DetectionPage(BaseModel):
    """Some runs of S6, the newest one first."""

    items: Sequence[DetectionLine]
    next_cursor: str | None


class NewManualInstance(BaseModel):
    """What a person saw in the timeline of a UE."""

    model_config = ConfigDict(extra="forbid")

    ue_id: str
    variant_key: VariantKey
    # The first and the last time, in nanoseconds since the epoch.
    t_start: int = Field(ge=0)
    t_end: int = Field(ge=0)
    outcome: Outcome = SUCCESS
    # A build of the content that has the variant. None means the active one.
    content_rev: ContentRev | None = None

    @model_validator(mode="after")
    def _check_order(self) -> Self:
        if self.t_end < self.t_start:
            raise PydanticCustomError("time", "the end is before the start")
        return self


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
    details = use_case.execute(trace_id, caller)
    return ProbeView(
        ingest=details.ingest,
        report=details.report,
        topology_draft=details.topology_draft,
    )


@router.get("/traces/{trace_id}/topology")
def get_topology(
    caller: CallerParameter, trace_id: str, services: ServicesParameter
) -> TopologyView:
    """Return the Topology Map that a person saved last, if there is one."""
    use_case = ReadTopologyUseCase(services.entries, services.guard)
    return TopologyView(saved=use_case.execute(trace_id, caller))


@router.put("/traces/{trace_id}/topology")
def put_topology(
    caller: CallerParameter,
    trace_id: str,
    topology: NewTopology,
    services: ServicesParameter,
) -> TopologyView:
    """Save the Topology Map. It changes no manifest and starts no job."""
    use_case = SaveTopologyUseCase(
        services.entries, services.guard, services.time
    )
    saved = use_case.execute(topology.build_map(trace_id), caller)
    return TopologyView(saved=saved)


@router.get("/traces/{trace_id}/manifests")
def list_manifests(
    caller: CallerParameter,
    trace_id: str,
    query: Annotated[PageParameters, Query()],
    services: ServicesParameter,
) -> ManifestPage:
    """Return the manifests of a trace, the newest one first."""
    use_case = ListManifestsUseCase(
        services.entries, services.artifacts, services.guard
    )
    page = use_case.execute(trace_id, query.build_page(), caller)
    return ManifestPage(
        items=[_build_manifest_line(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.post("/traces/{trace_id}/manifests", status_code=HTTPStatus.ACCEPTED)
def create_manifest(
    caller: CallerParameter,
    trace_id: str,
    manifest: NewManifest,
    response: Response,
    services: ServicesParameter,
) -> JobView:
    """Queue S2 with the given keys. S3 to S6 follow by themselves."""
    use_case = QueueDecipherUseCase(
        services.jobs, services.entries, services.guard
    )
    job_id = use_case.execute(
        manifest.build_map(trace_id),
        manifest.key_ids,
        manifest.decode_as,
        caller,
    )
    return accept_job(job_id, response, services)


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
    return accept_job(job_id, response, services)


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
    return accept_job(job_id, response, services)


@router.get("/manifests/{manifest_id}/detections")
def list_detections(
    caller: CallerParameter,
    manifest_id: str,
    query: Annotated[PageParameters, Query()],
    services: ServicesParameter,
) -> DetectionPage:
    """Return each run of S6, because a pack can point to an older one."""
    use_case = ListDetectionsUseCase(services.entries, services.guard)
    page = use_case.execute(manifest_id, query.build_page(), caller)
    return DetectionPage(
        items=[
            DetectionLine(
                detection_rev=item.entry.run.detection_rev,
                correlation_rev=item.entry.run.inputs.correlation_rev,
                signature_rev=item.entry.run.inputs.signature_rev,
                detected_at=item.entry.detected_at,
                is_current=item.entry.is_current,
                variants=item.variants,
            )
            for item in page.items
        ],
        next_cursor=page.next_cursor,
    )


@router.get(
    "/manifests/{manifest_id}/messages/{message_key}",
    response_class=Response,
    responses={200: {"content": {"application/json": {}}}},
)
def get_message_detail(
    caller: CallerParameter,
    manifest_id: str,
    message_key: MessageKey,
    services: ServicesParameter,
) -> Response:
    """Return a message that S8 read, with the real values of the trace."""
    data = ReadMessageDetailUseCase(
        services.entries, services.artifacts, services.guard
    ).execute(manifest_id, message_key, caller)
    # No cache may keep the real values.
    return Response(
        data,
        media_type="application/json",
        headers={"Cache-Control": "no-store"},
    )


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
        trace_id=found.trace_id,
        detection=found.detection,
        input_kind=found.input_kind,
        proposed=found.proposed_id,
        items=[
            RankedInstanceView(
                instance=item.instance,
                rank=item.rank,
                expected_steps=item.expected_steps,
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


@router.post("/instances", status_code=HTTPStatus.CREATED)
def create_instance(
    caller: CallerParameter,
    instance: NewManualInstance,
    response: Response,
    services: ServicesParameter,
) -> ProcedureInstance:
    """Add an instance that S6 did not find, for the endpoint of S7."""
    use_case = CreateInstanceUseCase(
        services.index,
        services.timelines,
        services.content,
        services.entries,
        services.artifacts,
        services.guard,
    )
    created = use_case.execute(
        NewInstance(
            ue_id=instance.ue_id,
            variant_key=instance.variant_key,
            t_start=instance.t_start,
            t_end=instance.t_end,
            outcome=instance.outcome,
        ),
        instance.content_rev,
        caller,
    )
    response.headers["Location"] = f"{PREFIX}/instances/{created.instance_id}"
    return created


def _build_manifest_line(item: ManifestSummary) -> ManifestLine:
    manifest, report, detection = (
        item.entry.manifest,
        item.report,
        item.detection,
    )
    return ManifestLine(
        manifest_id=manifest.manifest_id,
        created_by=item.entry.created_by,
        created_at=item.entry.created_at,
        topology_rev=manifest.inputs.topology_rev,
        wireshark=manifest.inputs.tools.wireshark.version,
        deciphered=(
            sum(nas.deciphered for nas in report.nas) if report else None
        ),
        ciphered=(sum(nas.ciphered for nas in report.nas) if report else None),
        detection_rev=(detection.detection_rev if detection else None),
        signature_rev=(detection.inputs.signature_rev if detection else None),
        variants=item.variants,
    )
