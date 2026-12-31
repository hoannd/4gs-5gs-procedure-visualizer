"""Keep a part of the disk free (SAD G.2.5)."""

from typing import Final

from psim_core.model.errors import StorageFullError
from psim_core.model.uploads import DiskSpace

RESERVE_PERCENT: Final = 10


def check_disk_space(space: DiskSpace, size: int = 0) -> None:
    """Refuse new data that leaves less than the reserve.

    The stages, the database and the log need the rest of the disk.

    Args:
        space: The disk now.
        size: Bytes that come to the disk.

    Raises:
        StorageFullError: The disk would have too little space.
    """
    if (space.free - size) * 100 < space.total * RESERVE_PERCENT:
        raise StorageFullError(
            f"the server would have less than {RESERVE_PERCENT} percent of "
            "its disk free, so it takes no new trace; tell the administrator"
        )
