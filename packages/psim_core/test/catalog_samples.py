"""Small valid entities for the tests of the catalog and the use cases."""

from datetime import UTC, datetime

from psim_core.model import (
    Binding,
    ContentRevision,
    CorrelationRun,
    DecodeManifest,
    DetectionRun,
    ProcedureInstance,
    Trace,
    UEContext,
)
from psim_core.model.catalog import (
    CatalogedPack,
    InstanceConfidence,
    InterfaceCoverage,
    MatchedMessage,
    UEIdentifier,
)
from psim_core.model.identifiers import shorten_trace_id
from psim_core.model.run_records import (
    CorrelationCounts,
    CorrelationInputs,
    DetectionCounts,
    DetectionInputs,
)
from psim_core.model.vocabulary import (
    BindingMethod,
    BindingState,
    ClosingReason,
    InstanceOrigin,
    PackStatus,
    PrivacyProfile,
    TraceClass,
    TraceStatus,
)
from psim_core.test.sad_contract import load_json_example

CREATED_AT = datetime(2026, 12, 1, 8, tzinfo=UTC)
MANIFEST = DecodeManifest.from_document(load_json_example("C01", "inputs"))
MANIFEST_ID = MANIFEST.manifest_id
TRACE_ID = MANIFEST.inputs.trace_id
TRACE = Trace(
    trace_id=TRACE_ID,
    trace_class=TraceClass.LAB,
    status=TraceStatus.INGESTED,
    capture_points=("s1-mme", "s11"),
    first_ts=1796117400123456000,
    last_ts=1796117460000000001,
    frame_count=2000,
    merged_sha256="b" * 64,
)
CONTENT = ContentRevision(
    content_rev="c0ffee1",
    built_at=CREATED_AT,
    variants={"4g/1a": ("4g/1a/main/s1", "4g/1a/main/s2")},
)


def build_correlation(link_rules_rev: str = "1" * 12) -> CorrelationRun:
    """Build one correlation of the sample manifest."""
    return CorrelationRun.from_inputs(
        CorrelationInputs(
            manifest_id=MANIFEST_ID,
            link_rules_rev=link_rules_rev,
            engine_rev=1,
            manual_links=(),
        ),
        CorrelationCounts(
            contexts=1, orphan_messages=0, correlation_conflicts=0
        ),
    )


def build_context(run: CorrelationRun, number: int = 1) -> UEContext:
    """Build one UE Context of a correlation."""
    revision = run.correlation_rev
    return UEContext(
        ue_id=f"ue-{revision.removeprefix('cr-')}-{number}",
        correlation_rev=revision,
        identifiers=(
            UEIdentifier(
                kind="node_ue_id",
                value="17",
                scope="node-a",
                valid_from=10,
                valid_to=20,
                evidence_key="1532.0",
            ),
            UEIdentifier(
                kind="address",
                value="192.0.2.1",
                valid_from=12,
                valid_to=20,
                evidence_key="1540.0",
            ),
        ),
        first_ts=10,
        last_ts=20,
        interfaces={"s1-mme": 3},
    )


def build_detection(
    correlation: CorrelationRun, signature_rev: str = "2" * 12
) -> DetectionRun:
    """Build one detection on a correlation."""
    return DetectionRun.from_inputs(
        DetectionInputs(
            correlation_rev=correlation.correlation_rev,
            signature_rev=signature_rev,
            engine_rev=1,
            overrides={},
        ),
        DetectionCounts(instances=1, incomplete=0),
    )


def build_instance(
    run: DetectionRun, context: UEContext, number: int = 1
) -> ProcedureInstance:
    """Build one Procedure Instance of a detection."""
    revision = run.detection_rev
    return ProcedureInstance(
        instance_id=f"pi-{revision.removeprefix('dt-')}-{number}",
        detection_rev=revision,
        ue_id=context.ue_id,
        family="attach",
        signature_id="attach-normal",
        variant_key="4g/1a",
        outcome="success::normal",
        confidence=InstanceConfidence(
            score=0.9,
            completeness=1,
            ending=1,
            classification=0.75,
            linking=0.75,
        ),
        t_start=10,
        t_end=20,
        message_keys=(
            MatchedMessage(message_key="1532.0", ref="start"),
            MatchedMessage(message_key="1540.0", ref="end"),
        ),
        coverage=InterfaceCoverage(present=("s1-mme",), absent=("s6a",)),
        ciphered_count=0,
        closed_by=ClosingReason.END,
        origin=InstanceOrigin.DETECTED,
    )


def build_binding(
    instance: ProcedureInstance,
    step_id: str = "4g/1a/main/s1",
    message_keys: tuple[str, ...] = ("1532.0",),
) -> Binding:
    """Build a draft binding with a state that fits its messages."""
    states = (
        BindingState.NO_PACKET,
        BindingState.BOUND,
        BindingState.BOUND_MULTI,
    )
    return Binding(
        instance_id=instance.instance_id,
        step_id=step_id,
        content_rev=CONTENT.content_rev,
        state=states[min(len(message_keys), 2)],
        message_keys=message_keys,
        method=BindingMethod.TYPED if message_keys else BindingMethod.NONE,
        confidence=0.9 if message_keys else 0,
        reason=None if message_keys else "interface not captured",
    )


def build_pack(instance: ProcedureInstance, number: int = 1) -> CatalogedPack:
    """Build the row of an approved pack of an instance."""
    return CatalogedPack(
        pack_id=f"ep-{shorten_trace_id(TRACE_ID)}-{number}",
        instance_id=instance.instance_id,
        content_rev=CONTENT.content_rev,
        manifest_id=MANIFEST_ID,
        schema_version=1,
        privacy_profile=PrivacyProfile.RAW,
        status=PackStatus.APPROVED,
        prepared_by="custodian01",
        approved_by="reviewer02",
        approved_at=CREATED_AT,
    )
