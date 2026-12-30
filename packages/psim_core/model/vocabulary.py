"""Closed lists of values that several entities share."""

from enum import StrEnum


class TraceClass(StrEnum):
    """Origin of a trace. It decides which AI model may read it (AD-18)."""

    REAL = "real"
    LAB = "lab"


class TraceStatus(StrEnum):
    """Life cycle of a trace in the Trace Vault (figure C1-2)."""

    UPLOADED = "uploaded"
    INGESTED = "ingested"
    DECODED = "decoded"
    ARCHIVED = "archived"
    PURGED = "purged"


class KeyKind(StrEnum):
    """Kind of a key in the Key Store (table C3-12)."""

    SIM = "sim"
    KASME = "kasme"
    KAMF = "kamf"
    KNAS = "knas"
    TLS_KEYLOG = "tls_keylog"
    IKEV2 = "ikev2"
    ESP = "esp"


class CipherState(StrEnum):
    """Whether the payload of a message can be read."""

    PLAIN = "plain"
    DECIPHERED = "deciphered"
    CIPHERED = "ciphered"


class DecodeQuality(StrEnum):
    """Whether the dissector read the whole PDU (B.5.3)."""

    FULL = "full"
    PARTIAL = "partial"


class MessageKind(StrEnum):
    """Role of a message in its transaction."""

    REQUEST = "request"
    RESPONSE = "response"
    REJECT = "reject"
    INDICATION = "indication"


class BindingState(StrEnum):
    """Evidence that a step has (table B5-4)."""

    BOUND = "BOUND"
    BOUND_MULTI = "BOUND_MULTI"
    CIPHERED = "CIPHERED"
    NO_PACKET = "NO_PACKET"


class BindingMethod(StrEnum):
    """How the message of a step was found (table C8-2)."""

    ANCHOR = "anchor"
    TYPED = "typed"
    TYPED_FIRST = "typed_first"
    TYPED_WEAK = "typed_weak"
    POSITIONAL = "positional"
    WINDOW = "window"
    MANUAL = "manual"
    NONE = "none"


class ReviewStatus(StrEnum):
    """Life cycle of the review of a binding (figure B5-2)."""

    DRAFT = "draft"
    APPROVED = "approved"
    PUBLISHED = "published"
    SUPERSEDED = "superseded"


class ReviewState(StrEnum):
    """Where the review of a binding set is (figure C8-2)."""

    SUBMITTED = "submitted"
    RETURNED = "returned"
    APPROVED = "approved"


class ReviewCheck(StrEnum):
    """Questions that the reviewer answers, in the order of table C8-5."""

    VARIANT = "variant"
    WEAK_BINDINGS = "weak_bindings"
    ROLES = "roles"
    MISSING_PACKETS = "missing_packets"
    NAS_ALGORITHMS = "nas_algorithms"
    ANNOTATIONS = "annotations"
    PRIVACY_PROFILE = "privacy_profile"
    OUTCOME = "outcome"


class PackStatus(StrEnum):
    """Life cycle of a closed Evidence Pack."""

    APPROVED = "approved"
    PUBLISHED = "published"
    SUPERSEDED = "superseded"
    WITHDRAWN = "withdrawn"


class PrivacyProfile(StrEnum):
    """How an Evidence Pack shows subscriber data (table C9-3)."""

    RAW = "raw"
    PSEUDONYMIZED = "pseudonymized"


class AnnotationOrigin(StrEnum):
    """Who wrote the first text of an annotation."""

    HUMAN = "human"
    AI_DRAFT = "ai_draft"


class InstanceOrigin(StrEnum):
    """Who found a Procedure Instance."""

    DETECTED = "detected"
    MANUAL = "manual"


class Stage(StrEnum):
    """Stages S1 to S9 of the pipeline. The value is the `psim` command."""

    INGEST = "ingest"
    PROBE = "probe"
    DECIPHER = "decipher"
    INDEX = "index"
    CORRELATE = "correlate"
    DETECT = "detect"
    BIND = "bind"
    DETAIL = "detail"
    PUBLISH = "publish"


class ClosingReason(StrEnum):
    """Why a Procedure Instance ended (figure C7-1)."""

    END = "end"
    FAILURE = "failure"
    WINDOW = "window"
    TRACE_END = "trace_end"
    NEW_START = "new_start"


class OutcomeCategory(StrEnum):
    """First part of the outcome of a Procedure Instance (table C7-9)."""

    SUCCESS = "success"
    LATE = "late"
    FAILURE = "failure"
    TIMEOUT = "timeout"
    INCOMPLETE = "incomplete"


class InputKind(StrEnum):
    """What a trace shows (decision Q6 of the SAD)."""

    ONE_CASE = "one_case"
    LONG_TRACE = "long_trace"


class JobState(StrEnum):
    """State of a job in the queue."""

    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobEventKind(StrEnum):
    """Events that the Studio receives about a job (B.7.7)."""

    PROGRESS = "job.progress"
    STAGE = "job.stage"
    DONE = "job.done"
    FAILED = "job.failed"


class Role(StrEnum):
    """Role of a user (G.1.2)."""

    VIEWER = "viewer"
    CONTENT_AUTHOR = "content_author"
    TRACE_CUSTODIAN = "trace_custodian"
    REVIEWER = "reviewer"
    ADMIN = "admin"


class ActorMethod(StrEnum):
    """How PSIM knows who did something (table G1-6)."""

    OIDC = "oidc"
    MCP_TOKEN = "mcp_token"  # noqa: S105 - a name, not a secret
    CLI = "cli"
    SERVICE = "service"


class AuditResult(StrEnum):
    """How an operation in the audit log ended (table G1-6)."""

    OK = "ok"
    DENIED = "denied"
    ERROR = "error"


class AuditObjectKind(StrEnum):
    """What an audit event is about (tables E5-6 and G1-6)."""

    TRACE = "trace"
    UPLOAD = "upload"
    JOB = "job"
    KEY = "key"
    MANIFEST = "manifest"
    INSTANCE = "instance"
    BINDING_SET = "binding_set"
    PACK = "pack"
    CONTENT = "content"
    ACCOUNT = "account"
    TOKEN = "token"  # noqa: S105 - a name, not a secret
    SYSTEM = "system"
