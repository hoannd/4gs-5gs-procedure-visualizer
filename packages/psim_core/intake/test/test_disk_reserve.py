import pytest

from psim_core.intake.disk_reserve import check_disk_space
from psim_core.model.errors import StorageFullError
from psim_core.model.uploads import DiskSpace


@pytest.mark.parametrize(("free", "size"), [(100, 0), (400, 300)])
def test_given_a_tenth_free_when_checked_then_accepted(
    free: int, size: int
) -> None:
    check_disk_space(DiskSpace(free=free, total=1000), size)


@pytest.mark.parametrize(("free", "size"), [(99, 0), (400, 301), (400, 500)])
def test_given_less_than_a_tenth_when_checked_then_refused(
    free: int, size: int
) -> None:
    with pytest.raises(StorageFullError):
        check_disk_space(DiskSpace(free=free, total=1000), size)
