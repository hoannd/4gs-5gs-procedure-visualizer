"""Warn in the log when the daily backup does not run (SAD G.2.4)."""

import logging
from typing import Final

from psim_core.access.usecases.check_backup_age_use_case import (
    CheckBackupAgeUseCase,
)
from psim_core.model.errors import TemporaryError

_LOG: Final = logging.getLogger(__name__)


def warn_about_old_backup(use_case: CheckBackupAgeUseCase) -> None:
    """Write one error while the last backup is too old."""
    try:
        result = use_case.execute()
    except TemporaryError as err:
        _LOG.warning("the age of the backup is not known: %s", err.code)
        return
    if result is not None and result.is_too_old:
        # No number here: `psim backup-age` tells the hours.
        _LOG.error(
            "no new backup for more than 26 hours, look at the job that "
            "starts it"
        )
