"""Why nobody can read the ciphered part of a NAS message (table E4-6)."""

from collections.abc import Mapping
from enum import StrEnum
from functools import cached_property
from typing import Annotated

from pydantic import Field

from psim_core.model.contract import Contract, Count, FirstVersion, Omittable
from psim_core.model.identifiers import ManifestId


class CipheredReason(StrEnum):
    """Why the content of a message is not known."""

    NO_KEY = "nas_no_key"
    # The trace does not show which security context the message has.
    NO_CONTEXT = "nas_no_context"
    FRAGMENTED = "nas_fragmented"
    # The header says that only a part is ciphered.
    PARTLY_CIPHERED = "nas_partly_ciphered"


class NASNote(Contract):
    """What S3 knows about the NAS PDUs of one signalling message."""

    frame: Annotated[int, Field(ge=1)]
    # Place of the signalling message in the frame, from 0. Without it, the
    # note is about all signalling messages of the frame.
    message: Omittable[Count] = None
    # None when S3 knows that the content is in clear text.
    reason: CipheredReason | None


class NASNotes(Contract):
    """The file `nas-notes.json`, which S3 writes for S4 and S8.

    A PDU shows that it is ciphered with its header, but a container inside
    a readable PDU has no header that tells it. Only S3 follows the security
    contexts, so it says for each message what is known.
    """

    schema_version: FirstVersion
    manifest_id: ManifestId
    notes: tuple[NASNote, ...]

    def select_frame(self, frame: int) -> FrameNotes:
        """Return the notes about one frame."""
        return self._by_frame.get(frame, NO_NOTES)

    @cached_property
    def _by_frame(self) -> Mapping[int, FrameNotes]:
        found: dict[int, dict[int | None, CipheredReason | None]] = {}
        for note in self.notes:
            found.setdefault(note.frame, {})[note.message] = note.reason
        return {frame: FrameNotes(reasons) for frame, reasons in found.items()}


class FrameNotes:
    """The notes about one frame, by the place of the signalling message."""

    def __init__(
        self, reasons: Mapping[int | None, CipheredReason | None]
    ) -> None:
        """Take the reasons. The key None stands for the whole frame."""
        self._reasons = reasons

    def find_reason(self, message: int) -> CipheredReason | None:
        """Return why a ciphered part is not readable, or None when it is.

        S3 does not see each message, such as one in the body of a request
        between two network functions. Then nothing shows its context.
        """
        if message in self._reasons:
            return self._reasons[message]
        return self._reasons.get(None, CipheredReason.NO_CONTEXT)


NO_NOTES = FrameNotes({})
