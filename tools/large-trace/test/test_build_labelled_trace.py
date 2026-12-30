from pathlib import Path

import pytest
from ruamel.yaml import YAML

from accuracy_labels import read_labels
from build_labelled_trace import run
from ip_frames import rewrite_frame
from lab_sources import SOURCES
from psim_adapters.wireshark.pcapng_reader import read_frames
from psim_core.model import TopologyMap

GOLDEN = Path(__file__).parents[3] / "test" / "golden"
SCHEMA = GOLDEN / "schemas/labels-1.json"


@pytest.fixture
def directory(tmp_path: Path) -> Path:
    code = run([f"--golden={GOLDEN}", f"--output={tmp_path}", "--size-mb=1"])
    assert code == 0
    return tmp_path


def test_given_lab_labels_when_built_then_each_copy_is_another_ue(
    directory: Path,
) -> None:
    labels = read_labels(directory / "labels.yaml", SCHEMA)
    trace = [
        frame.data for frame in read_frames(directory / "large-trace.pcapng")
    ]

    assert labels.is_confirmed
    assert len(labels.ues) > len(SOURCES)
    assert len(labels.ues) % len(SOURCES) == 0
    # The first copy of each source keeps all numbers of the lab, so its
    # frames can be found again.
    for name, source in zip(labels.ues, SOURCES, strict=False):
        lab = [
            rewrite_frame(frame.data, 0)
            for frame in read_frames(GOLDEN / source.path)
        ]
        lab_labels = read_labels(
            (GOLDEN / source.path).with_name("labels.yaml"), SCHEMA
        )
        (messages,) = lab_labels.ues.values()
        copy = labels.ues[name]
        assert len(copy.frames) == len(messages.frames)
        assert len(copy.messages) == len(messages.messages)
        # The order of the frames of one copy is that of the lab trace.
        for place, lab_place in zip(
            sorted(copy.frames), sorted(messages.frames), strict=True
        ):
            assert len(trace[place - 1]) == len(lab[lab_place - 1])


def test_given_built_trace_when_read_then_topology_and_source_are_known(
    directory: Path,
) -> None:
    yaml = YAML(typ="safe")

    topology = TopologyMap.model_validate(
        yaml.load((directory / "topology.yaml").read_text()), strict=False
    )
    handover = yaml.load((directory / "handover.yaml").read_text())

    assert topology.nodes
    assert handover["source"] == "lab"
    assert handover["files"] == [{"name": "large-trace.pcapng"}]


def test_given_no_golden_when_run_then_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = run([f"--golden={tmp_path}", f"--output={tmp_path}", "--size-mb=1"])

    assert code == 1
    assert "build_labelled_trace.py:" in capsys.readouterr().err
