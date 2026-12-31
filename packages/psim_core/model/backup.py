"""Record of one backup, for a place outside PSIM (SAD G.2.4)."""

from datetime import UTC, datetime
from typing import Annotated, NamedTuple

from pydantic import AwareDatetime, Field

from psim_core.model.audit import AuditAnchor
from psim_core.model.contract import (
    Contract,
    Count,
    FirstVersion,
    NonEmptyTuple,
)
from psim_core.model.evidence_pack import EvidenceIndex
from psim_core.model.identifiers import SHA256Hex
from psim_core.model.publication import CurrentPublication

BackupId = Annotated[str, Field(pattern=r"^\d{8}T\d{6}Z$")]


def build_backup_id(started_at: datetime) -> str:
    """Return the name of a backup. The names have the order of the times."""
    return started_at.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")


class SavedDatabase(Contract):
    """The dump of one database, in the directory of its backup."""

    name: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    size: Count
    sha256: SHA256Hex


class SavedFile(Contract):
    """One file of the data directory. All backups share one copy of it."""

    # Place in the data directory, such as `packs/<pack>/pack.json`.
    path: str = Field(min_length=1)
    size: Count
    sha256: SHA256Hex
    # This backup made the copy. An older one made the others.
    is_new: bool


class SavedPublication(Contract):
    """What the viewers saw. Only these two files know labels and defaults."""

    current: CurrentPublication
    index: EvidenceIndex


class BackupRecord(Contract):
    """What one backup holds, and the end of the audit log in it."""

    schema_version: FirstVersion = 1
    backup_id: BackupId
    started_at: AwareDatetime
    finished_at: AwareDatetime
    # It is absent only when the log had no event.
    audit_anchor: AuditAnchor | None
    databases: NonEmptyTuple[SavedDatabase]
    files: tuple[SavedFile, ...]
    # It is absent when nothing was published.
    publication: SavedPublication | None = None
    # What a person must look at. The backup is there in spite of it.
    faults: tuple[str, ...] = ()

    @property
    def new_files(self) -> tuple[SavedFile, ...]:
        """Return the files that this backup copied."""
        return tuple(file for file in self.files if file.is_new)


class BackupHistory(NamedTuple):
    """The older backups in one place, the oldest one first."""

    records: tuple[BackupRecord, ...]
    # Backups whose record is damaged or of a later version of PSIM.
    unreadable: tuple[str, ...] = ()
