"""Compare the draft of the Topology Map with the map of each lab trace."""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from ruamel.yaml import YAML
from typer.testing import CliRunner

from psim_adapters.input_files import read_input_file
from psim_adapters.postgres.database import migrate_database
from psim_adapters.test.database.temporary_database import create_database
from psim_cli.main import app
from psim_core.model import TopologyMap

# One process, because the traces share one database.
pytestmark = [
    pytest.mark.integration,
    pytest.mark.xdist_group("topology-draft"),
]

GOLDEN = Path(__file__).resolve().parents[4] / "test/golden"
# Every trace with a map, so a new trace needs no change here.
TRACES = sorted(
    path.parent.relative_to(GOLDEN).as_posix()
    for path in GOLDEN.glob("*/*/*/topology.yaml")
)
# The nodes that no rule of table C2-2 can find. A trace that is not here has
# only these: the NSSF sends requests, and receives none.
ONLY_A_CLIENT = {"10.50.0.15"}
OPEN_NODES = {
    # No PDU session, so no PFCP session and no request to the SMF or the BSF.
    "lab/5g/1a": ONLY_A_CLIENT | {"10.50.0.4", "10.50.0.7", "10.50.0.16"},
    # Nobody can read a path inside TLS.
    "long/5g/sbi-tls": ONLY_A_CLIENT
    | {f"10.50.0.{number}" for number in (10, 11, 13, 14, 16, 20)},
}


class Draft(NamedTuple):
    trace: str
    stderr: str
    topology: TopologyMap


@pytest.fixture(scope="module")
def database_url() -> Iterator[str]:
    server_url = os.environ.get("PSIM_TEST_DATABASE_URL")
    if not server_url:
        pytest.fail("start these tests with `make test-golden`")
    for url in create_database(server_url):
        migrate_database(url)
        yield url


@pytest.fixture(scope="module", params=TRACES)
def draft(
    request: pytest.FixtureRequest,
    tmp_path_factory: pytest.TempPathFactory,
    database_url: str,
) -> Draft:
    directory = tmp_path_factory.mktemp("data")
    environment = {
        "PSIM_DATA_DIR": str(directory),
        "PSIM_DATABASE_URL": database_url,
    }
    (trace,) = (GOLDEN / request.param).glob("*.pcapng")
    ingest = CliRunner().invoke(
        app, ["ingest", "--trace-class=lab", f"core={trace}"], env=environment
    )
    assert ingest.exit_code == 0, ingest.output
    file = directory / "topology.yaml"
    probe = CliRunner().invoke(
        app,
        ["probe", ingest.stdout.strip(), f"--topology-draft={file}"],
        env=environment,
    )
    assert probe.exit_code == 0, probe.output
    return Draft(
        request.param, probe.stderr, read_input_file(file, TopologyMap)
    )


def _load_types(trace: str) -> dict[str, Any]:
    text = (GOLDEN / trace / "topology.yaml").read_text(encoding="utf-8")
    return {
        address: node["type"]
        for node in YAML(typ="safe").load(text)["nodes"]
        for address in node["addresses"]
    }


def test_given_lab_trace_when_probed_then_each_suggested_type_is_right(
    draft: Draft,
) -> None:
    expected = _load_types(draft.trace)
    suggested = {
        address: node.type
        for node in draft.topology.nodes
        for address in node.addresses
    }

    wrong = {a: t for a, t in suggested.items() if expected.get(a) != t}
    assert wrong == {}


def test_given_lab_trace_when_probed_then_other_nodes_are_listed(
    draft: Draft,
) -> None:
    expected = _load_types(draft.trace)
    suggested = {a for node in draft.topology.nodes for a in node.addresses}
    open_nodes = {
        line.removeprefix("node ").partition(": ")[0]
        for line in draft.stderr.splitlines()
        if line.startswith("node ") and ": give the type" in line
    }

    wanted = OPEN_NODES.get(draft.trace, ONLY_A_CLIENT) & expected.keys()
    assert open_nodes == wanted
    assert suggested | open_nodes == expected.keys()
