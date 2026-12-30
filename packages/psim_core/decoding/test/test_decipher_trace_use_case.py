from dataclasses import replace
from pathlib import Path

import pytest

from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.decoding.probe_analysis import build_probe_report
from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.model import (
    DecodeInputs,
    DecodeManifest,
    KeyReference,
    TopologyMap,
)
from psim_core.model.artifact_paths import (
    get_manifest_directory,
    get_probe_report_path,
)
from psim_core.model.decode_manifest import (
    DeclaredNASSecurity,
    build_key_log_scope,
)
from psim_core.model.errors import InputDataError, NotFoundError
from psim_core.model.nas_notes import NASNotes
from psim_core.model.run_records import DecipherReport
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import Transport
from psim_core.model.vocabulary import KeyKind, TraceClass
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.test.catalog_samples import (
    CREATED_AT,
    MANIFEST,
    TRACE,
    TRACE_ID,
)
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_derived_traces_adapter import (
    DERIVED_ID,
    FakeDerivedTracesAdapter,
)
from psim_core.test.fake_probe_frames_adapter import FakeProbeFramesAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.fake_traces_adapter import FakeTracesAdapter
from psim_core.test.pipeline_samples import (
    INPUTS,
    PLAIN_MANIFEST,
    PROBE_INPUTS,
    PROBE_PATH,
    PROBE_REPORT,
    TOPOLOGY,
)
from psim_core.test.probe_samples import RULES, build_frame

MANIFEST_ID = PLAIN_MANIFEST.manifest_id
DIRECTORY = get_manifest_directory(TRACE_ID, MANIFEST_ID)
MERGED = Path("merged.pcapng")


class _World:
    """The use case and the stores behind it."""

    def __init__(self, directory: Path) -> None:
        self.traces = FakeTracesAdapter()
        self.entries = FakeCatalogEntriesAdapter()
        self.artifacts = FakeArtifactsAdapter(directory)
        self.decoder = FakeProbeFramesAdapter([])
        self.writer = FakeDerivedTracesAdapter(broken={6})
        time = FakeTimeAdapter(CREATED_AT)
        self.use_case = DecipherTraceUseCase(
            self.decoder,
            self.writer,
            self.traces,
            self.entries,
            self.artifacts,
            time,
            RunRecorder(self.artifacts, time, "image"),
            RULES,
        )

    def add_trace(self) -> None:
        self.traces.store(TRACE_ID, MERGED, [])
        self.entries.store_trace(TRACE)
        self.artifacts.store(PROBE_PATH, PROBE_REPORT.to_json())

    def set_frames(self, *frames: ProbeFrame) -> None:
        """Set what the decoder reads in S2 and again in S3."""
        self.decoder.frames = frames
        report = build_probe_report(PROBE_INPUTS, RULES, frames, {})
        self.artifacts.store(PROBE_PATH, report.to_json())

    def read_notes(self) -> list[tuple[int, int | None, str | None]]:
        path = DIRECTORY / "nas-notes.json"
        notes = NASNotes.from_json(self.artifacts.retrieve(path)).notes
        return [(note.frame, note.message, note.reason) for note in notes]

    def read_report(self) -> DecipherReport:
        path = DIRECTORY / "decipher-report.json"
        return DecipherReport.from_json(self.artifacts.retrieve(path))


def build_key_log(trace_id: str) -> KeyReference:
    return KeyReference(
        key_id="k-1",
        kind=KeyKind.TLS_KEYLOG,
        scope=build_key_log_scope(trace_id),
    )


def _nas(
    number: int, *pdus: str, ids: str = "1/1", algorithm: str | None = None
) -> ProbeFrame:
    """Build a frame with NAS PDUs, such as `a2` for header type 2."""
    core_id, node_id = ids.split("/")
    fields = {
        "radio.core_id": core_id,
        "radio.node_id": node_id,
        "nas.header": " ".join(pdu[1] for pdu in pdus),
        "nas.pdu": " ".join(pdus),
    }
    fields["radio.code"] = "4"
    if algorithm is not None:
        fields |= {"nas.type": "0x5d", "nas.enc": algorithm, "nas.int": "2"}
    return build_frame(number, fields=fields)


@pytest.fixture
def world(tmp_path: Path) -> _World:
    return _World(tmp_path)


def test_given_key_log_when_run_then_report_of_the_same_keys_counts(
    world: _World,
) -> None:
    world.add_trace()
    key = build_key_log(TRACE_ID)
    world.entries.store_key_reference(key)
    inputs = INPUTS.model_copy(update={"keys": (key,)})

    # The Probe report of this trace was made without the key.
    with pytest.raises(NotFoundError, match="psim probe"):
        world.use_case.execute(inputs, TOPOLOGY, "custodian01")

    probe_inputs = ProbeInputs.from_decode_inputs(inputs, RULES.compute_rev())
    report = PROBE_REPORT.model_copy(update={"inputs": probe_inputs})
    world.artifacts.store(
        get_probe_report_path(TRACE_ID, probe_inputs.compute_key()),
        report.to_json(),
    )
    result = world.use_case.execute(inputs, TOPOLOGY, "custodian01")

    assert result.identifier != MANIFEST_ID


def test_given_trace_without_keys_when_run_then_all_files_exist(
    world: _World,
) -> None:
    world.add_trace()

    result = world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert result == (MANIFEST_ID, False)
    assert {path.name for path in world.artifacts.files} == {
        "probe-report.json",
        "manifest.json",
        "topology.json",
        "nas-notes.json",
        "decipher-report.json",
        "run.json",
    }
    stored = world.artifacts.retrieve(DIRECTORY / "manifest.json")
    assert DecodeManifest.from_json(stored) == PLAIN_MANIFEST
    stored = world.artifacts.retrieve(DIRECTORY / "topology.json")
    assert TopologyMap.from_json(stored).compute_rev() == INPUTS.topology_rev
    stored = world.artifacts.retrieve(DIRECTORY / "decipher-report.json")
    report = DecipherReport.from_json(stored)
    assert report.derived_trace.id == TRACE_ID
    # The Probe report has no protocol of the rules that carries NAS.
    assert report.nas == ()
    assert report.tls == PROBE_REPORT.tls
    assert world.traces.retrieve_derived(TRACE_ID, MANIFEST_ID) == MERGED
    assert world.decoder.calls == []
    assert world.entries.retrieve_manifest(MANIFEST_ID) == PLAIN_MANIFEST


def test_given_null_algorithm_when_run_then_only_headers_change(
    world: _World,
) -> None:
    world.add_trace()
    world.set_frames(
        _nas(1, "a001"),
        _nas(2, "a302", algorithm="0"),
        _nas(3, "a403"),
        _nas(4, "a204", "a105", "a206"),
        # A message in an item of a list has another field.
        build_frame(
            5,
            fields={
                "radio.core_id": "1",
                "radio.node_id": "1",
                "nas.header": "2",
                "nas.item_pdu": "a207",
                "radio.code": "4",
            },
        ),
    )

    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert world.decoder.transports == [Transport.SCTP]
    changes = world.writer.changes
    assert [(c.frame, c.old.hex(), c.new.hex()) for c in changes] == [
        (3, "a403", "a303"),
        (4, "a204", "a104"),
        (4, "a206", "a106"),
        (5, "a207", "a107"),
    ]
    assert {c.comment for c in changes} == {
        "PSIM: nas-0001, NEA0 from smc, "
        "changed the NAS security header type to not ciphered"
    }
    report = world.read_report()
    assert report.derived_trace.id == DERIVED_ID
    (context,) = report.nas
    assert (context.ciphering, context.source) == ("NEA0", "smc")
    assert (context.deciphered, context.ciphered) == (4, 0)
    assert context.ciphered_reasons == {}
    derived = world.traces.retrieve_derived(TRACE_ID, MANIFEST_ID)
    assert derived != MERGED


def test_given_ue_after_idle_when_run_then_its_messages_are_opened(
    world: _World,
) -> None:
    world.add_trace()
    before = (
        _nas(1, "a301", algorithm="0"),
        _nas(2, "a202"),
        build_frame(
            3,
            fields={
                "radio.node_id": "2",
                "nas.header": "1",
                "nas.group": "1",
                "nas.tmsi": "77",
                "nas.pdu": "a103",
                "radio.code": "4",
            },
        ),
        _nas(4, "a204", ids="2/2"),
    )
    world.set_frames(*before)
    # Only S3 reads the temporary ID below a header that says "ciphered".
    ids = {"nas.group": ("1",), "nas.tmsi": ("77",)}
    accept = replace(before[1], fields={**before[1].fields, **ids})
    world.decoder.frames = (before[0], accept, *before[2:])

    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert [change.frame for change in world.writer.changes] == [2, 4]
    (preferences,) = world.decoder.preferences
    assert preferences["nas.read_null"] == "TRUE"
    (context,) = world.read_report().nas
    assert (context.deciphered, context.ciphered) == (2, 0)
    assert context.last_frame == 4
    # A container in the first message has the old context.
    assert world.read_notes()[2] == (3, None, None)


def test_given_nas_in_tunnel_when_run_then_all_frames_are_read(
    world: _World,
) -> None:
    world.add_trace()
    messages = (
        _nas(1, "a302", algorithm="0"),
        _nas(2, "a202"),
        _nas(3, "a203"),
    )
    world.set_frames(*messages)
    world.decoder.tunnelled = frozenset({3})

    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert world.decoder.transports == [Transport.SCTP, None]
    assert [change.frame for change in world.writer.changes] == [2, 3]
    (context,) = world.read_report().nas
    # The first reading leaves nothing in the counts.
    assert (context.deciphered, context.ciphered) == (2, 0)


def test_given_real_algorithm_when_run_then_its_messages_stay(
    world: _World,
) -> None:
    world.add_trace()
    world.set_frames(
        # The trace starts before the command of the third UE.
        _nas(1, "a201", ids="3/3"),
        _nas(2, "a302", algorithm="0"),
        _nas(3, "a303", ids="2/2", algorithm="2"),
        _nas(4, "a204", ids="2/2"),
        _nas(5, "a205"),
        # The UE changes to an algorithm that ciphers.
        _nas(7, "a307", algorithm="1"),
        _nas(8, "a208"),
    )

    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert [change.frame for change in world.writer.changes] == [5]
    assert [
        (c.context, c.ciphering, c.deciphered, c.ciphered)
        for c in world.read_report().nas
    ] == [
        ("nas-0001", "NEA0", 1, 0),
        ("nas-0002", "NEA2", 0, 1),
        ("nas-0003", "NEA1", 0, 1),
    ]
    assert [c.ciphered_reasons for c in world.read_report().nas] == [
        {},
        {"nas_no_key": 1},
        {"nas_no_key": 1},
    ]
    assert world.read_notes() == [
        (1, None, "nas_no_context"),
        (2, None, None),
        (3, None, "nas_no_key"),
        (4, None, "nas_no_key"),
        (5, None, None),
        (7, None, "nas_no_key"),
        (8, None, "nas_no_key"),
    ]


def test_given_message_in_two_frames_when_run_then_reason_is_counted(
    world: _World,
) -> None:
    world.add_trace()
    # The writer does not find the bytes of frame 6.
    world.set_frames(
        _nas(2, "a302", algorithm="0"), _nas(5, "a205"), _nas(6, "a206")
    )

    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    (context,) = world.read_report().nas
    assert (context.deciphered, context.ciphered) == (1, 1)
    assert context.ciphered_reasons == {"nas_fragmented": 1}
    assert world.read_notes() == [
        (2, None, None),
        (5, None, None),
        (6, None, "nas_fragmented"),
    ]


def test_given_partly_ciphered_message_when_run_then_it_stays(
    world: _World,
) -> None:
    world.add_trace()
    world.set_frames(_nas(2, "a302", algorithm="0"), _nas(5, "a505"))

    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    (context,) = world.read_report().nas
    assert (context.deciphered, context.ciphered) == (0, 1)
    assert context.ciphered_reasons == {"nas_partly_ciphered": 1}
    assert world.read_notes()[1] == (5, None, "nas_partly_ciphered")


def test_given_no_null_algorithm_when_run_then_notes_without_new_trace(
    world: _World,
) -> None:
    world.add_trace()
    world.set_frames(
        _nas(1, "a301", algorithm="2"), _nas(2, "a202"), _nas(3, "a203")
    )
    world.decoder.tunnelled = frozenset({3})

    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert world.read_report().derived_trace.id == TRACE_ID
    assert world.traces.retrieve_derived(TRACE_ID, MANIFEST_ID) == MERGED
    # Frame 3 is in a tunnel, so S3 reads all frames.
    assert world.decoder.transports == [Transport.SCTP, None]
    assert [frame for frame, _, _ in world.read_notes()] == [1, 2, 3]


def test_given_two_ues_in_one_frame_when_run_then_a_note_for_each(
    world: _World,
) -> None:
    world.add_trace()
    parts = _nas(6, "a206"), _nas(6, "a207", ids="2/2")
    world.set_frames(
        _nas(1, "a301", algorithm="0"),
        _nas(2, "a302", ids="2/2", algorithm="2"),
        replace(parts[0], messages=tuple(part.fields for part in parts)),
    )

    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    # The writer does not find the bytes of frame 6.
    assert world.read_notes()[2:] == [
        (6, 0, "nas_fragmented"),
        (6, 1, "nas_no_key"),
    ]


def test_given_complete_result_when_run_again_then_nothing_changes(
    world: _World,
) -> None:
    world.add_trace()
    world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")
    before = dict(world.artifacts.files)

    result = world.use_case.execute(INPUTS, TOPOLOGY, "custodian02")

    assert result == (MANIFEST_ID, True)
    assert world.artifacts.files == before


def test_given_run_that_stopped_when_run_again_then_result_is_complete(
    world: _World,
) -> None:
    world.add_trace()
    world.traces.remove(TRACE_ID)
    with pytest.raises(NotFoundError):
        world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")
    assert not world.artifacts.exists(DIRECTORY / "decipher-report.json")

    world.traces.store(TRACE_ID, MERGED, [])
    result = world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert result == (MANIFEST_ID, False)
    assert world.artifacts.exists(DIRECTORY / "decipher-report.json")


@pytest.mark.parametrize(
    ("inputs", "topology"),
    [
        pytest.param(
            INPUTS.model_copy(update={"trace_class": TraceClass.REAL}),
            TOPOLOGY,
            id="other_trace_class",
        ),
        pytest.param(
            INPUTS,
            TOPOLOGY.model_copy(update={"trace": f"sha256:{'0' * 64}"}),
            id="topology_of_other_trace",
        ),
        pytest.param(
            INPUTS,
            TOPOLOGY.model_copy(update={"nodes": TOPOLOGY.nodes[:1]}),
            id="other_topology_revision",
        ),
        pytest.param(MANIFEST.inputs, TOPOLOGY, id="nas_key"),
        pytest.param(
            INPUTS.model_copy(
                update={"keys": (build_key_log("another trace"),)}
            ),
            TOPOLOGY,
            id="key_of_other_trace",
        ),
        pytest.param(
            INPUTS.model_copy(
                update={
                    "nas_declared": (
                        DeclaredNASSecurity(context="nas-1", ciphering="NEA0"),
                    )
                }
            ),
            TOPOLOGY,
            id="declared_algorithm",
        ),
    ],
)
def test_given_inputs_that_do_not_fit_when_run_then_refused(
    world: _World, inputs: DecodeInputs, topology: TopologyMap
) -> None:
    world.add_trace()

    with pytest.raises(InputDataError):
        world.use_case.execute(inputs, topology, "custodian01")

    assert set(world.artifacts.files) == {PROBE_PATH}


def test_given_no_probe_report_when_run_then_command_is_named(
    world: _World,
) -> None:
    world.add_trace()
    world.artifacts.remove(PROBE_PATH)

    with pytest.raises(NotFoundError, match="psim probe"):
        world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")

    assert not world.artifacts.exists(DIRECTORY / "decipher-report.json")


def test_given_unknown_trace_when_run_then_not_found(world: _World) -> None:
    with pytest.raises(NotFoundError):
        world.use_case.execute(INPUTS, TOPOLOGY, "custodian01")
