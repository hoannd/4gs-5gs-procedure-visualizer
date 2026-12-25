"""Exceptions of PSIM, sorted by what a job does with them.

The four kinds of failure are in SAD-PSIM-001, table B4-5. The fourth kind,
a fault in one frame, is not an exception: the record carries a flag.
"""

from typing import ClassVar


class PsimError(Exception):
    """Base class of all exceptions that PSIM raises."""

    # How often a job may try again after this error.
    retry_limit: ClassVar[int] = 0


class InputDataError(PsimError):
    """Data from outside is not valid. A new try gives the same result."""


class CanonicalJSONError(InputDataError, ValueError):
    """A value has no canonical JSON form, so it has no hash."""


class NotFoundError(PsimError):
    """An object with this identifier does not exist."""


class ConflictError(PsimError):
    """New data does not agree with the immutable data in a store."""


class TemporaryError(PsimError):
    """A resource is missing for a short time, such as a connection."""

    retry_limit: ClassVar[int] = 3


class ToolError(PsimError):
    """An external program failed or gave no answer."""

    retry_limit: ClassVar[int] = 1


class IdentityError(PsimError):
    """A token is not valid, so the user is unknown."""
