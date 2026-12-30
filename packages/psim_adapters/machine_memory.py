"""Read how much memory this program may use."""

import os
from pathlib import Path
from typing import Final

# The limit of a container, for version 2 and version 1 of the control
# groups of Linux. A container sees its own group here.
_LIMIT_FILES: Final = (
    Path("/sys/fs/cgroup/memory.max"),
    Path("/sys/fs/cgroup/memory/memory.limit_in_bytes"),
)


def read_memory_bytes(limit_files: tuple[Path, ...] = _LIMIT_FILES) -> int:
    """Return the memory of the machine, or a lower limit of the container."""
    sizes = [os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")]
    for path in limit_files:
        try:
            text = path.read_text(encoding="ascii").strip()
        except OSError:
            continue
        # Version 2 writes `max` when there is no limit.
        if text.isdigit():
            sizes.append(int(text))
    return min(sizes)
