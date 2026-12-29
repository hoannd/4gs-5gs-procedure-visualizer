"""Open the SBI of a lab trace with its TLS key log, from S1 to S8."""

import json
import re
import subprocess
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.postgres.database import migrate_database
from psim_adapters.test.database.temporary_database import create_database
from psim_adapters.test.worker.golden_traces import KEY_LOG, TRACE_TLS
from psim_cli.test.worker.it_first_stages import get_server_url, run_psim
from psim_core.model.artifact_paths import (
    DECODE_REPORT_FILE,
    MANIFEST_FILE,
    get_manifest_directory,
)
from psim_core.model.decode_manifest import DecodeManifest
from psim_core.model.run_records import DecodeReport, TLSState
from psim_core.model.vocabulary import KeyKind

pytestmark = pytest.mark.integration

SBI = re.compile(r"(sbi|http2)\.")
# The user of a container can have no name, so the command needs one.
ADD_KEY = ("key", "add-tls", "--key-id=k-1", "--added-by=tester")
SECRETS = {
    line.split()[2].lower()
    for line in KEY_LOG.read_text(encoding="ascii").splitlines()
    if line and not line.startswith("#")
}


class _Pipeline:
    """Run commands on one data directory, and remember what they say."""

    def __init__(self, data_dir: Path, database_url: str) -> None:
        self.data_dir = data_dir
        self._url = database_url
        self.output = ""

    def try_run(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        result = run_psim(self.data_dir, self._url, *arguments)
        self.output += result.stdout + result.stderr
        return result

    def run(self, *arguments: str) -> str:
        result = self.try_run(*arguments)
        assert result.returncode == 0, result.stderr
        return result.stdout.strip()

    def write_topology(self, trace_id: str) -> Path:
        path = self.data_dir / "topology.json"
        source = (TRACE_TLS.parent / "topology.yaml").read_text("utf-8")
        nodes = YAML(typ="safe").load(source)
        path.write_text(json.dumps(nodes | {"trace": trace_id}))
        return path


def test_given_key_log_when_run_then_sbi_is_open_and_no_secret_leaves(
    tmp_path: Path,
) -> None:
    for url in create_database(get_server_url()):
        migrate_database(url)
        psim = _Pipeline(tmp_path, url)
        trace_id = psim.run("ingest", "--trace-class=lab", f"core={TRACE_TLS}")
        key = psim.run(*ADD_KEY, trace_id, str(KEY_LOG))
        psim.run("probe", trace_id, f"--key={key}")
        manifest_id = psim.run(
            "decipher",
            "--created-by=tester",
            f"--topology={psim.write_topology(trace_id)}",
            f"--key={key}",
        )
        psim.run("index", manifest_id)

        directory = get_manifest_directory(trace_id, manifest_id)
        manifest = DecodeManifest.from_json(
            (tmp_path / directory / MANIFEST_FILE).read_bytes()
        )
        assert [(i.key_id, i.kind) for i in manifest.inputs.keys] == [
            ("k-1", KeyKind.TLS_KEYLOG)
        ]
        report = DecodeReport.from_json(
            (tmp_path / directory / DECODE_REPORT_FILE).read_bytes()
        )
        assert {item.state for item in report.tls} == {TLSState.DECRYPTED}
        index = DuckDBMessagesAdapter(FilesystemArtifactsAdapter(tmp_path))
        records = list(index.retrieve(manifest))
        sbi = [item for item in records if SBI.match(item.msg_type)]
        # S4 opens each connection that S2 calls readable.
        assert len({frozenset((i.src_port, i.dst_port)) for i in sbi}) == 24

        # S8 opens the same message with sharkd.
        first = next(item for item in sbi if item.msg_type.startswith("sbi."))
        assert psim.run("detail", manifest_id, f"--key={first.key}") == "1"
        (detail,) = (tmp_path / directory / "messages").rglob("*.json")
        kinds = {
            source.get("kind")
            for source in json.loads(detail.read_bytes())["sources"]
        }
        assert "decrypted" in kinds

        texts = [psim.output, *(item.to_json().decode() for item in records)]
        texts += [
            path.read_bytes().decode("latin-1")
            for path in tmp_path.rglob("*")
            if path.is_file() and path != tmp_path / "keys/k-1.key"
        ]
        together = "\n".join(texts).lower()
        assert [secret for secret in SECRETS if secret in together] == []


def test_given_wrong_key_when_run_then_refused_without_its_value(
    tmp_path: Path,
) -> None:
    broken = tmp_path / "broken.txt"
    secret = "ab" * 48
    broken.write_text(f"CLIENT_RANDOM 12 {secret}\n")
    for url in create_database(get_server_url()):
        migrate_database(url)
        psim = _Pipeline(tmp_path / "data", url)
        trace_id = psim.run("ingest", "--trace-class=lab", f"core={TRACE_TLS}")

        wrong = psim.try_run(*ADD_KEY, trace_id, str(broken))
        unknown = psim.try_run("probe", trace_id, "--key=k-1")

        assert (wrong.returncode, unknown.returncode) == (1, 1)
        assert "line 1 of the key log" in wrong.stderr
        assert "k-1" in unknown.stderr
        assert secret not in psim.output
