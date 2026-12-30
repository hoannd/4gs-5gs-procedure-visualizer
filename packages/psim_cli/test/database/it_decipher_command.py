"""Run the real program `psim` twice, each time on an empty installation."""

import os
import subprocess
import sysconfig
from collections.abc import Iterator
from pathlib import Path

import pytest

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.input_files import read_input_file
from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.test.database.temporary_database import create_database
from psim_core.model import RunRecord
from psim_core.model.artifact_paths import (
    RUN_FILE,
    get_manifest_directory,
    get_probe_report_path,
)
from psim_core.model.probe_rules import PROBE_RULES_FILE, ProbeRules
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.test.catalog_samples import TRACE, TRACE_ID
from psim_core.test.pipeline_samples import (
    INPUTS,
    PLAIN_MANIFEST,
    PROBE_REPORT,
    TOPOLOGY,
)
from psim_core.test.reproducibility import list_differences, list_files

pytestmark = pytest.mark.integration

PSIM = Path(sysconfig.get_path("scripts")) / "psim"
CONTENT = Path(__file__).resolve().parents[4] / "content"
MANIFEST_ID = PLAIN_MANIFEST.manifest_id


def _open_database() -> Iterator[str]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-database`")
    yield from create_database(server_url)


def _run_psim(
    directory: Path, data_dir: Path, database_url: str, image: str
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - fixed program and arguments
        [
            PSIM,
            "decipher",
            f"--inputs={directory / 'inputs.json'}",
            f"--topology={directory / 'topology.yaml'}",
            f"--content-dir={CONTENT}",
        ],
        env={
            **os.environ,
            "PSIM_DATA_DIR": str(data_dir),
            "PSIM_DATABASE_URL": database_url,
            "PSIM_IMAGE": image,
        },
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def _install(directory: Path, data_dir: Path, database_url: str) -> None:
    migrate_database(database_url)
    engine = build_engine(database_url)
    PostgresCatalogEntriesAdapter(engine).store_trace(TRACE)
    engine.dispose()
    merged = directory / "merged.pcapng"
    FilesystemTracesAdapter(data_dir / "vault").store(
        TRACE_ID, merged, [merged]
    )
    rules = read_input_file(CONTENT / PROBE_RULES_FILE, ProbeRules)
    inputs = ProbeInputs.from_decode_inputs(INPUTS, rules.compute_rev())
    report = PROBE_REPORT.model_copy(update={"inputs": inputs})
    FilesystemArtifactsAdapter(data_dir).store(
        get_probe_report_path(TRACE_ID, inputs.compute_key()), report.to_json()
    )


@pytest.fixture
def inputs(tmp_path: Path) -> Path:
    (tmp_path / "merged.pcapng").write_bytes(b"the packets")
    (tmp_path / "inputs.json").write_bytes(INPUTS.to_json())
    (tmp_path / "topology.yaml").write_bytes(TOPOLOGY.to_json())
    return tmp_path


def test_given_two_installations_when_deciphered_then_files_are_equal(
    inputs: Path,
) -> None:
    for name in ("first", "second"):
        for url in _open_database():
            _install(inputs, inputs / name, url)

            result = _run_psim(inputs, inputs / name, url, f"image-{name}")
            again = _run_psim(inputs, inputs / name, url, "image-again")

            assert (result.returncode, result.stderr) == (0, "")
            assert result.stdout == f"{MANIFEST_ID}\n"
            assert again.returncode == 0
            assert again.stdout == result.stdout
            assert "exists already" in again.stderr

    first, second = inputs / "first", inputs / "second"
    assert list_differences(first, second) == []
    assert len(list_files(first)) == 8
    run_path = first / get_manifest_directory(TRACE_ID, MANIFEST_ID) / RUN_FILE
    record = RunRecord.from_json(run_path.read_bytes())
    assert record.image == "image-first"
    assert set(record.stage_seconds) == {"decipher"}


def test_given_empty_catalog_when_deciphered_then_one_line_and_code_1(
    inputs: Path,
) -> None:
    for url in _open_database():
        migrate_database(url)

        result = _run_psim(inputs, inputs / "data", url, "image")

        assert result.returncode == 1
        assert result.stdout == ""
        assert result.stderr.startswith("psim: ")
        assert len(result.stderr.splitlines()) == 1
