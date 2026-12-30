from pathlib import Path

from psim_adapters.machine_memory import read_memory_bytes


def test_given_container_with_limit_when_read_then_the_limit(
    tmp_path: Path,
) -> None:
    limit = tmp_path / "memory.max"
    limit.write_text("1048576\n")

    assert read_memory_bytes((tmp_path / "none", limit)) == 1048576


def test_given_no_limit_when_read_then_memory_of_the_machine(
    tmp_path: Path,
) -> None:
    unlimited = tmp_path / "memory.max"
    unlimited.write_text("max\n")
    huge = tmp_path / "memory.limit_in_bytes"
    huge.write_text(f"{2**63 - 4096}\n")

    assert read_memory_bytes((unlimited, huge)) == read_memory_bytes(())
