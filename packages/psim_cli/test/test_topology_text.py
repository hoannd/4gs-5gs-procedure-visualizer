from pathlib import Path

import pytest

from psim_adapters.input_files import read_input_file
from psim_cli.topology_text import (
    build_topology_text,
    describe_draft,
    write_new_file,
)
from psim_core.model import TopologyMap
from psim_core.model.errors import InputDataError
from psim_core.model.topology_draft import TopologyDraft
from psim_core.test.catalog_samples import TRACE_ID

REV = "0123456789ab"


def _build_node(address: str, state: str, *types: str) -> dict[str, object]:
    node: dict[str, object] = {
        "address": address,
        "state": state,
        "hints": [
            {
                "types": list(types),
                "reason": {"vi": "lý do", "en": "a reason"},
                "observations": 1,
                "is_relayed": False,
            }
        ]
        if types
        else [],
    }
    return node | ({"type": types[0]} if state == "suggested" else {})


DRAFT = TopologyDraft.from_document(
    {
        "schema_version": 1,
        "inputs": {
            "trace_id": TRACE_ID,
            "probe_key": REV,
            "rules_rev": REV,
            "draft_rev": 1,
        },
        "nodes": [
            _build_node("192.0.2.1", "no_hint"),
            _build_node("192.0.2.2", "uncertain", "sgw", "pgw"),
            _build_node("192.0.2.3", "suggested", "mme"),
            _build_node("192.0.2.4", "suggested", "enb"),
            _build_node("2001:db8::5", "suggested", "enb"),
        ],
    }
)


def test_given_draft_when_described_then_open_nodes_ask_for_a_type() -> None:
    assert list(describe_draft(DRAFT)) == [
        "node 192.0.2.1: give the type, no rule fits",
        "node 192.0.2.2: give the type, not certain: a reason (sgw or pgw)",
        "node 192.0.2.3: mme, a reason",
        "node 192.0.2.4: enb, a reason",
        "node 2001:db8::5: enb, a reason",
    ]


def test_given_draft_when_written_then_it_is_a_map_without_open_nodes(
    tmp_path: Path,
) -> None:
    file = tmp_path / "topology.yaml"

    write_new_file(file, build_topology_text(DRAFT))

    topology = read_input_file(file, TopologyMap)
    assert topology.trace == TRACE_ID
    assert [(n.name, n.type, n.addresses) for n in topology.nodes] == [
        ("MME", "mme", ("192.0.2.3",)),
        ("ENB-1", "enb", ("192.0.2.4",)),
        ("ENB-2", "enb", ("2001:db8::5",)),
    ]
    assert '# - {name: , type: , addresses: ["192.0.2.1"]}' in file.read_text()


def test_given_existing_file_when_written_then_it_stays(tmp_path: Path) -> None:
    file = tmp_path / "topology.yaml"
    file.write_text("mine")

    with pytest.raises(InputDataError, match="exists already"):
        write_new_file(file, "draft")

    assert file.read_text() == "mine"


def test_given_missing_directory_when_written_then_input_error(
    tmp_path: Path,
) -> None:
    with pytest.raises(InputDataError, match="cannot write"):
        write_new_file(tmp_path / "missing" / "topology.yaml", "draft")
