"""Exceptions of PSIM, sorted by what a job does with them.

The four kinds of failure are in SAD-PSIM-001, table B4-5. The fourth kind,
a fault in one frame, is not an exception: the record carries a flag.
"""

from typing import ClassVar


class PsimError(Exception):
    """Base class of all exceptions that PSIM raises."""

    # How often a job may try again after this error.
    retry_limit: ClassVar[int] = 0
    # Stable name for programs. A client of the API reads it (B.7.6).
    code: ClassVar[str] = "internal.error"


class InputDataError(PsimError):
    """Data from outside is not valid. A new try gives the same result."""

    code: ClassVar[str] = "input.invalid"


class StateError(InputDataError):
    """The object exists, but its state does not allow the operation now."""

    code: ClassVar[str] = "state.not_allowed"


class RepeatedKeyError(InputDataError):
    """A client used one `Idempotency-Key` for two different requests."""

    code: ClassVar[str] = "idempotency.key_reused"


class CanonicalJSONError(InputDataError, ValueError):
    """A value has no canonical JSON form, so it has no hash."""


class NotFoundError(PsimError):
    """An object with this identifier does not exist."""

    code: ClassVar[str] = "resource.not_found"


class ConflictError(PsimError):
    """New data does not agree with the immutable data in a store."""

    code: ClassVar[str] = "resource.conflict"


class TemporaryError(PsimError):
    """A resource is missing for a short time, such as a connection."""

    retry_limit: ClassVar[int] = 3
    code: ClassVar[str] = "storage.unavailable"


class StorageFullError(PsimError):
    """The disk has too little space. A person must make room first."""

    code: ClassVar[str] = "storage.full"


class RateLimitError(PsimError):
    """A person sends too many requests. A later one succeeds."""

    code: ClassVar[str] = "rate.limited"

    def __init__(self, wait_seconds: int) -> None:
        """Take the time after which the next request is possible."""
        super().__init__(
            f"too many requests, try again after {wait_seconds} seconds"
        )
        self.wait_seconds = wait_seconds


class ToolError(PsimError):
    """An external program failed or gave no answer."""

    retry_limit: ClassVar[int] = 1
    code: ClassVar[str] = "tool.failed"


class IdentityError(PsimError):
    """A token is not valid, so the user is unknown."""

    code: ClassVar[str] = "auth.required"


class AccessDeniedError(PsimError):
    """The user is known, but may not do this. Each case goes to the audit."""

    code: ClassVar[str] = "auth.forbidden"


class SamePersonError(AccessDeniedError):
    """The person who prepared a pack may not approve it too."""

    code: ClassVar[str] = "review.same_person"


class HiddenTraceError(NotFoundError, AccessDeniedError):
    """The user may not know that a trace exists.

    The answer is the same as for a trace that does not exist.
    """
