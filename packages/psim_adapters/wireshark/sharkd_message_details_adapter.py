"""The Detail pass with sharkd (SAD C.4.4)."""

from collections.abc import Iterable, Iterator
from typing import Final

from psim_adapters.wireshark.decoding_setup import DecodingSetup
from psim_adapters.wireshark.sharkd_frame_reader import SharkdFrameReader
from psim_adapters.wireshark.trace_cut import TraceCutter
from psim_core.decoding.message_details import (
    build_message_detail,
    check_frame,
    list_frames,
)
from psim_core.decoding.message_tree import (
    DissectedFrame,
    MessageTree,
    build_message_trees,
)
from psim_core.model import DecodeManifest, MessageDetail, MessageKey
from psim_core.model.artifact_paths import (
    NAS_NOTES_FILE,
    get_manifest_directory,
)
from psim_core.model.errors import NotFoundError
from psim_core.model.message_detail import FrameInfo
from psim_core.model.message_record import MessageRecord
from psim_core.model.nas_notes import NASNotes
from psim_core.ports.for_indexing_messages import ForIndexingMessages
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.ports.for_storing_traces import ForStoringTraces

_FRAME_LAYER: Final = "frame"
_LENGTH: Final = "frame.len"
_CAPTURED_LENGTH: Final = "frame.cap_len"


class SharkdMessageDetailsAdapter:
    """Adapter of ForDecodingMessageDetails."""

    def __init__(  # noqa: PLR0913, PLR0917 - the stores of four stages
        self,
        setup: DecodingSetup,
        traces: ForStoringTraces,
        index: ForIndexingMessages,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
        cutter: TraceCutter,
    ) -> None:
        """Take the content, and the stores with the results of S1 to S4."""
        self._cutter = cutter
        self._setup = setup
        self._traces = traces
        self._index = index
        self._entries = entries
        self._artifacts = artifacts

    def decode(
        self, manifest: DecodeManifest, keys: Iterable[MessageKey]
    ) -> Iterator[MessageDetail]:
        """Return the protocol tree and the bytes of each message."""
        wanted = set(keys)
        records = list(self._index.retrieve(manifest, wanted))
        if missing := sorted(wanted - {record.key for record in records}):
            raise NotFoundError(
                f"the Message Index has no message {', '.join(missing)}"
            )
        # sharkd dissects a packet of SCTP or TCP only the first time.
        if copies := sorted(r.key for r in records if r.dup_of is not None):
            raise NotFoundError(
                f"{', '.join(copies)} is a copy from another capture point: "
                "read the message in its field dup_of"
            )
        trace_id = manifest.inputs.trace_id
        entry = self._entries.retrieve_trace(trace_id)
        reader = SharkdFrameReader(self._setup.build_profile(manifest))
        trace = self._traces.retrieve_derived(trace_id, manifest.manifest_id)
        notes = NASNotes.from_json(
            self._artifacts.retrieve(
                get_manifest_directory(trace_id, manifest.manifest_id)
                / NAS_NOTES_FILE
            )
        )
        waiting = _MessageQueue(records)
        with self._cutter.open(trace, entry.frame_count, records) as file:
            for frame in reader.read(
                file.path, list_frames(records), file.numbers
            ):
                trees = build_message_trees(
                    check_frame(frame),
                    self._setup.rules.dissection,
                    notes.select_frame(frame.number),
                )
                for record, found, start in waiting.add(frame, trees):
                    info = _build_frame_info(
                        record, start, entry.capture_points
                    )
                    yield build_message_detail(record, info, found)


class _MessageQueue:
    """Hold a message until both of its frames are there.

    A frame can have a megabyte of bytes and labels, so it leaves the memory
    with the last message that needs it.
    """

    def __init__(self, records: Iterable[MessageRecord]) -> None:
        # The frames come in the order of the trace.
        self._waiting: dict[int, list[MessageRecord]] = {}
        self._last_use: dict[int, int] = {}
        for record in records:
            last = max(record.frame, record.body_frame or 0)
            self._waiting.setdefault(last, []).append(record)
            for number in list_frames([record]):
                self._last_use[number] = max(
                    last, self._last_use.get(number, 0)
                )
        self._frames: dict[int, DissectedFrame] = {}
        self._trees: dict[tuple[int, int], MessageTree] = {}

    def add(
        self, frame: DissectedFrame, trees: Iterable[MessageTree]
    ) -> Iterator[
        tuple[MessageRecord, dict[tuple[int, int], MessageTree], DissectedFrame]
    ]:
        self._frames[frame.number] = frame
        self._trees |= {(tree.frame, tree.sub): tree for tree in trees}
        for record in self._waiting.pop(frame.number, ()):
            yield record, self._trees, self._frames[record.frame]
        for number in list(self._frames):
            if self._last_use[number] <= frame.number:
                del self._frames[number]
                self._trees = {
                    key: tree
                    for key, tree in self._trees.items()
                    if key[0] != number
                }


def _build_frame_info(
    record: MessageRecord, frame: DissectedFrame, points: tuple[str, ...]
) -> FrameInfo:
    lengths = {
        node.field: int(node.value or 0)
        for layer in frame.layers
        if layer.field == _FRAME_LAYER
        for node in layer.children
        if node.field in {_LENGTH, _CAPTURED_LENGTH}
    }
    point = record.capture_point
    return FrameInfo(
        number=frame.number,
        ts=record.ts,
        len=lengths[_LENGTH],
        cap_len=lengths[_CAPTURED_LENGTH],
        capture_point=(
            points[point] if point is not None and point < len(points) else None
        ),
    )
