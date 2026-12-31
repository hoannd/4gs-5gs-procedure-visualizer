"""Delete the uploads that nobody continues, each hour."""

import logging
from typing import Final

from psim_core.intake.usecases.remove_idle_uploads_use_case import (
    RemoveIdleUploadsUseCase,
)
from psim_core.model.errors import TemporaryError

_LOG: Final = logging.getLogger(__name__)


def remove_idle_uploads(use_case: RemoveIdleUploadsUseCase) -> None:
    """Write one line when something is deleted."""
    try:
        count = use_case.execute()
    except TemporaryError as err:
        _LOG.warning("the idle uploads stay for now: %s", err.code)
        return
    if count:
        _LOG.info("deleted uploads without new data for 24 hours: %d", count)
