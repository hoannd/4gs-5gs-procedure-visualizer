"""Run the stages S1 to S3 with `psim` on the lab traces of variant 3a."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.test.database.temporary_database import create_database
from psim_adapters.test.worker.golden_traces import TRACE_4G, TRACE_5G
from psim_adapters.wireshark.programs import read_wireshark_version
from psim_core.model.artifact_paths import (
    DECIPHER_REPORT_FILE,
    get_manifest_directory,
)
from psim_core.model.decode_manifest import WiresharkVersion
from psim_core.model.run_records import DecipherReport
from psim_core.model.vocabulary import TraceClass, TraceStatus
from psim_core.test.pipeline_samples import INPUTS, TOPOLOGY
from psim_core.test.reproducibility import list_differences, list_files

pytestmark = pytest.mark.integration

FILES = [f"core-4g={TRACE_4G}", f"core-5g={TRACE_5G}"]


def _run_psim(
    data_dir: Path, database_url: str, *arguments: str
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - fixed program and arguments
        [sys.executable, "-m", "psim_cli", *arguments],
        env={
            **os.environ,
            "PSIM_DATA_DIR": str(data_dir),
            "PSIM_DATABASE_URL": database_url,
            "PSIM_IMAGE": "test",
        },
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def _write_inputs(directory: Path, trace_id: str) -> list[str]:
    """Write the two files of S3, and return its options."""
    topology = TOPOLOGY.model_copy(update={"trace": trace_id})
    tools = INPUTS.tools.model_copy(
        update={
            "wireshark": WiresharkVersion(
                version=read_wireshark_version(),
                source_sha256=os.environ["PSIM_WIRESHARK_SHA256"],
            )
        }
    )
    inputs = INPUTS.model_copy(
        update={
            "trace_id": trace_id,
            "tools": tools,
            "topology_rev": topology.compute_rev(),
        }
    )
    (directory / "inputs.json").write_bytes(inputs.to_json())
    (directory / "topology.json").write_bytes(topology.to_json())
    return [
        f"--inputs={directory / 'inputs.json'}",
        f"--topology={directory / 'topology.json'}",
        "--created-by=custodian01",
    ]


def test_given_two_orders_when_run_then_same_trace_and_files(
    tmp_path: Path,
) -> None:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-component`")
    trace_ids = []
    for name, files in (("first", FILES), ("second", FILES[::-1])):
        data_dir = tmp_path / name
        for url in create_database(server_url):
            migrate_database(url)

            ingest = _run_psim(
                data_dir, url, "ingest", "--trace-class=lab", *files
            )
            again = _run_psim(
                data_dir, url, "ingest", "--trace-class=lab", *files
            )
            trace_id = ingest.stdout.strip()
            probe = _run_psim(data_dir, url, "probe", trace_id)

            assert (ingest.returncode, ingest.stderr) == (0, "")
            assert (again.returncode, again.stdout) == (0, ingest.stdout)
            assert "exists already" in again.stderr
            assert probe.returncode == 0, probe.stderr
            assert "ngap: sctp port 38412, 17 messages" in probe.stderr
            assert "s1ap: sctp port 36412, 18 messages" in probe.stderr
            decipher = _run_psim(
                data_dir, url, "decipher", *_write_inputs(tmp_path, trace_id)
            )
            assert decipher.returncode == 0, decipher.stderr
            directory = get_manifest_directory(
                trace_id, decipher.stdout.strip()
            )
            report = DecipherReport.from_json(
                (data_dir / directory / DECIPHER_REPORT_FILE).read_bytes()
            )
            assert [(i.ue_ref, i.ciphering) for i in report.nas] == [
                ("ngap:1/1", "NEA0"),
                ("s1ap:1/1", "EEA0"),
            ]
            assert len(report.tls) == 22
            engine = build_engine(url)
            trace = PostgresCatalogEntriesAdapter(engine).retrieve_trace(
                trace_id
            )
            engine.dispose()
            assert trace.status is TraceStatus.INGESTED
            assert trace.trace_class is TraceClass.LAB
            assert trace.capture_points == ("core-4g", "core-5g")
            assert trace.frame_count == 394 + 859
            trace_ids.append(trace_id)

    first, second = tmp_path / "first", tmp_path / "second"
    assert trace_ids[0] == trace_ids[1]
    assert list_differences(first, second) == []
    # Two originals, the merged and the derived trace, the manifest, the
    # Topology Map and the reports of the three stages.
    assert len(list_files(first)) == 9
