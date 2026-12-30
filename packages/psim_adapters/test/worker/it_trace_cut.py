"""Compare the details from a cut trace with those from the whole trace."""

from collections.abc import Iterable
from pathlib import Path

import pytest

from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.test.worker.golden_traces import ROOT
from psim_adapters.wireshark.part_decoding import (
    DecodingProcesses,
    RecordSource,
    decode_trace,
)
from psim_adapters.wireshark.sharkd_frame_reader import SharkdFrameReader
from psim_adapters.wireshark.trace_cut import LoadableTrace, TraceCutter
from psim_adapters.wireshark.trace_lanes import PartSizes
from psim_adapters.wireshark.tshark_message_records_adapter import (
    build_field_request,
)
from psim_core.decoding.message_details import list_frames
from psim_core.decoding.message_tree import build_message_trees
from psim_core.model import MessageRecord, TopologyMap
from psim_core.test.pipeline_samples import NAS_NOTES, PLAIN_MANIFEST

pytestmark = pytest.mark.integration

SETUP = read_decoding_setup(ROOT / "content")
PROFILE = dict(SETUP.profile.files)
SIZES = PartSizes(overlap=30)


def _read_records(trace: Path, area: TemporaryArea) -> list[MessageRecord]:
    topology = TopologyMap.from_document(
        {
            "schema_version": 1,
            "trace": PLAIN_MANIFEST.inputs.trace_id,
            "nodes": [
                {"name": "amf", "type": "amf", "addresses": ["192.0.2.1"]}
            ],
        }
    )
    source = RecordSource(
        SETUP.rules, topology, PROFILE, build_field_request(SETUP), NAS_NOTES
    )
    processes = DecodingProcesses(1, area)
    return list(decode_trace(source, trace, processes, PartSizes()))


def _read_details(
    file: LoadableTrace, records: Iterable[MessageRecord]
) -> list[object]:
    frames = SharkdFrameReader(PROFILE).read(
        file.path, list_frames(list(records)), file.numbers
    )
    return [
        build_message_trees(frame, SETUP.rules.dissection) for frame in frames
    ]


@pytest.mark.parametrize(
    "name",
    ["lab/4g/3a", "lab/5g/3a", "long/4g/three-ues", "long/5g/three-ues"],
)
def test_given_cut_trace_when_read_then_same_details(
    name: str, tmp_path: Path
) -> None:
    (trace,) = (ROOT / "test/golden" / name).glob("*.pcapng")
    area = TemporaryArea(tmp_path / "temporary")
    records = _read_records(trace, area)
    middle = len(records) // 2
    chosen = records[middle : middle + 60]
    cutter = TraceCutter(area, frames_min=1, sizes=SIZES)

    with cutter.open(trace, 1, chosen) as file:
        assert file.numbers is not None
        assert file.numbers[0] < chosen[0].frame
        details = _read_details(file, chosen)

    assert details == _read_details(LoadableTrace(trace), chosen)
    assert not file.path.exists()
