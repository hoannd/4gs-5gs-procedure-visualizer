"""Test the file adapters. They need a disk, but no other tool."""

import errno
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from threading import Barrier

import pytest

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_keys_adapter import (
    FilesystemKeysAdapter,
)
from psim_adapters.filesystem.filesystem_pseudonym_secrets_adapter import (
    FilesystemPseudonymSecretsAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.system_time_adapter import SystemTimeAdapter
from psim_core.model.artifact_paths import get_correlation_directory
from psim_core.model.errors import (
    ConflictError,
    InputDataError,
    NotFoundError,
    TemporaryError,
)

TRACE_ID = f"sha256:{'a' * 64}"
FILE = PurePosixPath("evidence", TRACE_ID, "mf-1", "manifest.json")
RUN = get_correlation_directory(TRACE_ID, "mf-1", "cr-1")


def _list_files(root: Path) -> set[str]:
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
    }


@pytest.fixture
def artifacts(tmp_path: Path) -> FilesystemArtifactsAdapter:
    return FilesystemArtifactsAdapter(tmp_path / "data")


@pytest.fixture
def traces(tmp_path: Path) -> FilesystemTracesAdapter:
    return FilesystemTracesAdapter(tmp_path / "vault")


@pytest.fixture
def uploads(tmp_path: Path) -> list[Path]:
    paths = [tmp_path / "s1 mme.pcapng", tmp_path / "s11.pcap"]
    for path in paths:
        path.write_bytes(path.name.encode())
    return paths


def test_given_file_when_stored_again_then_new_content_returns(
    artifacts: FilesystemArtifactsAdapter,
) -> None:
    artifacts.store(FILE, b"1")
    artifacts.store(FILE, b"2")

    assert artifacts.retrieve(FILE) == b"2"
    assert artifacts.exists(FILE)


def test_given_block_that_fails_when_writing_then_nothing_stays(
    artifacts: FilesystemArtifactsAdapter, tmp_path: Path
) -> None:
    def run_stage() -> None:
        with artifacts.store_directory(RUN) as directory:
            (directory / "correlation.json").write_bytes(b"{}")
            raise RuntimeError("the stage failed")

    with pytest.raises(RuntimeError):
        run_stage()

    assert not artifacts.exists(RUN)
    assert _list_files(tmp_path) == set()


def test_given_finished_directory_when_written_again_then_first_stays(
    artifacts: FilesystemArtifactsAdapter, tmp_path: Path
) -> None:
    for content in (b"1", b"2"):
        with artifacts.store_directory(RUN) as directory:
            (directory / "part").mkdir()
            (directory / "part" / "0.parquet").write_bytes(content)
            assert not artifacts.exists(RUN) or content == b"2"

    file = artifacts.retrieve_directory(RUN) / "part" / "0.parquet"
    assert file.read_bytes() == b"1"
    assert len(_list_files(tmp_path)) == 1


def test_given_result_when_removed_then_not_found(
    artifacts: FilesystemArtifactsAdapter,
) -> None:
    artifacts.store(FILE, b"1")

    artifacts.remove(FILE.parent)
    artifacts.remove(FILE.parent)

    with pytest.raises(NotFoundError):
        artifacts.retrieve(FILE)
    with pytest.raises(NotFoundError):
        artifacts.retrieve_directory(FILE.parent)


def test_given_killed_program_when_anything_removed_then_its_rest_goes(
    artifacts: FilesystemArtifactsAdapter, tmp_path: Path
) -> None:
    # It moved a trace away, and did not come to the deletion.
    rest = tmp_path / "data" / ".staging" / "killed" / "removed"
    rest.mkdir(parents=True)
    (rest / "merged.pcapng").write_bytes(b"packets")

    with artifacts.store_directory(RUN) as directory:
        (directory / "part").write_bytes(b"1")
        artifacts.remove(FILE)

    assert not rest.parent.exists()
    # A program that still works keeps its files.
    assert artifacts.exists(RUN / "part")


@pytest.mark.parametrize(
    "path", ["", "/etc/passwd", "../x", "evidence/../../x", ".staging/x"]
)
def test_given_path_outside_store_when_used_then_refused(
    artifacts: FilesystemArtifactsAdapter, path: str
) -> None:
    with pytest.raises(InputDataError):
        artifacts.store(PurePosixPath(path), b"")
    with pytest.raises(InputDataError):
        artifacts.retrieve(PurePosixPath(path))


def test_given_full_disk_when_stored_then_temporary_error(
    artifacts: FilesystemArtifactsAdapter, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_: object) -> None:
        raise OSError(errno.ENOSPC, "no space")

    monkeypatch.setattr(Path, "write_bytes", fail)

    with pytest.raises(TemporaryError):
        artifacts.store(FILE, b"1")
    assert not artifacts.exists(FILE)


def test_given_trace_when_stored_then_tree_equals_the_sad(
    traces: FilesystemTracesAdapter, uploads: list[Path], tmp_path: Path
) -> None:
    traces.store(TRACE_ID, uploads[0], uploads)
    traces.store_derived(TRACE_ID, "mf-1", uploads[1])

    assert _list_files(tmp_path / "vault") == {
        f"{TRACE_ID}/merged.pcapng",
        f"{TRACE_ID}/original/s1 mme.pcapng",
        f"{TRACE_ID}/original/s11.pcap",
        f"{TRACE_ID}/derived/mf-1.pcapng",
    }
    assert traces.retrieve(TRACE_ID).read_bytes() == b"s1 mme.pcapng"
    derived = traces.retrieve_derived(TRACE_ID, "mf-1")
    assert derived.read_bytes() == b"s11.pcap"


def test_given_file_of_the_vault_when_derived_then_disk_has_it_once(
    traces: FilesystemTracesAdapter, uploads: list[Path]
) -> None:
    traces.store(TRACE_ID, uploads[0], uploads)

    traces.store_derived(TRACE_ID, "mf-1", traces.retrieve(TRACE_ID))

    derived = traces.retrieve_derived(TRACE_ID, "mf-1")
    assert derived.samefile(traces.retrieve(TRACE_ID))


def test_given_disk_without_hard_links_when_derived_then_file_is_copied(
    traces: FilesystemTracesAdapter,
    uploads: list[Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(*_: object) -> None:
        raise OSError(errno.EPERM, "no hard links")

    monkeypatch.setattr(Path, "hardlink_to", fail)
    traces.store(TRACE_ID, uploads[0], uploads)

    traces.store_derived(TRACE_ID, "mf-1", traces.retrieve(TRACE_ID))

    derived = traces.retrieve_derived(TRACE_ID, "mf-1")
    assert derived.read_bytes() == b"s1 mme.pcapng"
    assert not derived.samefile(traces.retrieve(TRACE_ID))


def test_given_stored_files_when_stored_again_then_first_files_stay(
    traces: FilesystemTracesAdapter, uploads: list[Path]
) -> None:
    traces.store(TRACE_ID, uploads[0], uploads)
    traces.store_derived(TRACE_ID, "mf-1", uploads[0])

    traces.store(TRACE_ID, uploads[1], [])
    traces.store_derived(TRACE_ID, "mf-1", uploads[1])

    assert traces.retrieve(TRACE_ID).read_bytes() == b"s1 mme.pcapng"
    derived = traces.retrieve_derived(TRACE_ID, "mf-1")
    assert derived.read_bytes() == b"s1 mme.pcapng"


def test_given_missing_trace_when_used_then_not_found(
    traces: FilesystemTracesAdapter, uploads: list[Path]
) -> None:
    traces.store(TRACE_ID, uploads[0], uploads)
    traces.remove(TRACE_ID)
    traces.remove(TRACE_ID)

    assert not traces.exists(TRACE_ID)
    with pytest.raises(NotFoundError):
        traces.retrieve(TRACE_ID)
    with pytest.raises(NotFoundError):
        traces.retrieve_derived(TRACE_ID, "mf-1")
    with pytest.raises(NotFoundError):
        traces.store_derived(TRACE_ID, "mf-1", uploads[0])


def test_given_two_uploads_with_one_name_when_stored_then_refused(
    traces: FilesystemTracesAdapter, uploads: list[Path]
) -> None:
    with pytest.raises(InputDataError):
        traces.store(TRACE_ID, uploads[0], [uploads[0], uploads[0]])


def test_given_clock_when_read_then_time_is_utc() -> None:
    now = SystemTimeAdapter().read()

    assert now.tzname() == "UTC"


def test_given_key_when_stored_then_only_the_user_can_read_it(
    tmp_path: Path,
) -> None:
    root = tmp_path / "data" / "keys"
    keys = FilesystemKeysAdapter(root)

    keys.store("k-1", b"secret")
    keys.store("k-1", b"secret")

    assert keys.retrieve("k-1") == b"secret"
    assert root.stat().st_mode & 0o777 == 0o700
    assert (root / "k-1.key").stat().st_mode & 0o777 == 0o600
    with pytest.raises(ConflictError) as caught:
        keys.store("k-1", b"other")
    assert "secret" not in str(caught.value)
    keys.remove("k-1")
    keys.remove("k-1")
    assert not keys.exists("k-1")
    with pytest.raises(NotFoundError):
        keys.retrieve("k-1")


def test_given_trace_when_secret_made_then_only_the_user_can_read_it(
    tmp_path: Path,
) -> None:
    root = tmp_path / "keys" / "pseudonyms"
    secrets = FilesystemPseudonymSecretsAdapter(root)

    secret = secrets.create(TRACE_ID)

    assert len(secret) == 32
    assert secrets.create(TRACE_ID) == secrets.retrieve(TRACE_ID) == secret
    (path,) = root.glob("*.secret")
    assert path.stem == TRACE_ID.removeprefix("sha256:")
    assert root.stat().st_mode & 0o777 == 0o700
    assert path.stat().st_mode & 0o777 == 0o600
    # `psim key` works in the directory above, and must not see it.
    assert not FilesystemKeysAdapter(root.parent).exists("pseudonyms")
    secrets.remove(TRACE_ID)
    secrets.remove(TRACE_ID)
    with pytest.raises(NotFoundError):
        secrets.retrieve(TRACE_ID)
    assert secrets.create(TRACE_ID) != secret


def test_given_many_workers_when_secret_made_then_all_get_the_same(
    tmp_path: Path,
) -> None:
    barrier = Barrier(8)

    def create(_: int) -> bytes:
        secrets = FilesystemPseudonymSecretsAdapter(tmp_path)
        barrier.wait(timeout=10)
        return secrets.create(TRACE_ID)

    with ThreadPoolExecutor(8) as pool:
        assert len(set(pool.map(create, range(8)))) == 1


def test_given_cut_secret_when_read_then_refused(tmp_path: Path) -> None:
    secrets = FilesystemPseudonymSecretsAdapter(tmp_path)
    secrets.create(TRACE_ID)
    (path,) = tmp_path.glob("*.secret")
    path.write_bytes(b"short")

    with pytest.raises(InputDataError, match="damaged"):
        secrets.create(TRACE_ID)


def test_given_lock_when_second_writer_comes_then_it_waits(
    artifacts: FilesystemArtifactsAdapter,
) -> None:
    root = PurePosixPath("publish")
    counter = root / "counter"
    artifacts.store(counter, b"0")
    start = Barrier(4)

    def count() -> None:
        start.wait()
        for _ in range(20):
            with artifacts.lock(root):
                number = int(artifacts.retrieve(counter))
                artifacts.store(counter, str(number + 1).encode())

    with ThreadPoolExecutor(4) as pool:
        for task in [pool.submit(count) for _ in range(4)]:
            task.result()

    assert artifacts.retrieve(counter) == b"80"
