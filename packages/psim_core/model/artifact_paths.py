"""Places in the Evidence Store and the publish root (tree of B.5.5).

Each place holds the hash of the inputs that made its content. So two runs
with different inputs never write to the same place.
"""

from pathlib import PurePosixPath
from typing import Final

from psim_core.model.identifiers import parse_message_key

INGEST_REPORT_FILE: Final = "ingest-report.json"
PROBE_REPORT_FILE: Final = "probe-report.json"
TOPOLOGY_DRAFT_FILE: Final = "topology-draft.json"
MANIFEST_FILE: Final = "manifest.json"
TOPOLOGY_FILE: Final = "topology.json"
DECIPHER_REPORT_FILE: Final = "decipher-report.json"
NAS_NOTES_FILE: Final = "nas-notes.json"
DECODE_REPORT_FILE: Final = "decode-report.json"
RUN_FILE: Final = "run.json"
CORRELATION_FILE: Final = "correlation.json"
DETECTION_FILE: Final = "detection.json"
PACK_FILE: Final = "pack.json"
BINDINGS_FILE: Final = "bindings.json"
PACK_MESSAGES_DIRECTORY: Final = "messages"

# The two pointers of the publish root (B.7.4). They change with each
# publication, and all other files of the root never change.
EVIDENCE_INDEX_PATH: Final = PurePosixPath("publish", "evidence", "index.json")
CURRENT_FILE_PATH: Final = PurePosixPath("publish", "current.json")

# Waiting directory for uploads: the API writes, and S1 reads (B.4.4).
UPLOADS_DIRECTORY: Final = PurePosixPath("vault", "incoming")


def get_ingest_report_path(trace_id: str) -> PurePosixPath:
    """Return the file with the result of S1."""
    return PurePosixPath("evidence", trace_id, INGEST_REPORT_FILE)


def get_probe_report_path(trace_id: str, probe_key: str) -> PurePosixPath:
    """Return the file with one result of S2."""
    return PurePosixPath(
        "evidence", trace_id, "probe", probe_key, PROBE_REPORT_FILE
    )


def get_topology_draft_path(
    trace_id: str, probe_key: str, draft_key: str
) -> PurePosixPath:
    """Return the file with one draft of the Topology Map."""
    directory = get_probe_report_path(trace_id, probe_key).parent
    return directory / "topology" / draft_key / TOPOLOGY_DRAFT_FILE


def get_manifest_directory(trace_id: str, manifest_id: str) -> PurePosixPath:
    """Return the directory of all results of one Decode Manifest."""
    return PurePosixPath("evidence", trace_id, manifest_id)


def get_index_directory(trace_id: str, manifest_id: str) -> PurePosixPath:
    """Return the directory of the Message Index."""
    return get_manifest_directory(trace_id, manifest_id) / "index"


def get_correlation_directory(
    trace_id: str, manifest_id: str, correlation_rev: str
) -> PurePosixPath:
    """Return the directory of one correlation."""
    return (
        get_manifest_directory(trace_id, manifest_id)
        / "correlate"
        / correlation_rev
    )


def get_detection_directory(
    trace_id: str, manifest_id: str, detection_rev: str
) -> PurePosixPath:
    """Return the directory of one detection."""
    return (
        get_manifest_directory(trace_id, manifest_id) / "detect" / detection_rev
    )


def get_message_detail_path(
    trace_id: str, manifest_id: str, message_key: str
) -> PurePosixPath:
    """Return the file of one message detail.

    Raises:
        InputDataError: The text is not a message key.
    """
    parse_message_key(message_key)
    directory = get_manifest_directory(trace_id, manifest_id) / "messages"
    return directory / f"{message_key}.json"


def get_pack_directory(pack_id: str) -> PurePosixPath:
    """Return the directory of one Evidence Pack."""
    return PurePosixPath("packs", pack_id)


def get_published_pack_directory(pack_id: str) -> PurePosixPath:
    """Return the directory of the copy of a pack that the web reads."""
    return PurePosixPath("publish", "evidence", pack_id)


def get_scenario_directory(content_rev: str) -> PurePosixPath:
    """Return the directory of the built scenarios of one revision."""
    return PurePosixPath("publish", "scenario", content_rev)


def get_spec_directory(content_rev: str) -> PurePosixPath:
    """Return the directory of the built Spec Entries of one revision."""
    return PurePosixPath("publish", "spec", content_rev)
