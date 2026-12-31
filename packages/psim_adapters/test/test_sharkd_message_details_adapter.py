"""Test what S8 answers before it starts sharkd."""

from pathlib import Path
from typing import Any

import pytest

from psim_adapters.test.capture_files import build_pcapng
from psim_adapters.wireshark.sharkd_message_details_adapter import (
    SharkdMessageDetailsAdapter,
    _OriginalFrames,
)
from psim_core.decoding.dissection_tree import DissectionNode
from psim_core.decoding.message_tree import DissectedFrame
from psim_core.model.errors import NotFoundError, ToolError
from psim_core.model.message_detail import DataSource
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.pipeline_samples import PLAIN_MANIFEST
from psim_core.test.signalling_samples import build_message


def test_given_copy_when_decoded_then_error_names_the_field(
    tmp_path: Path,
) -> None:
    index = FakeMessagesAdapter(FakeArtifactsAdapter(tmp_path))
    index.store(
        PLAIN_MANIFEST,
        [
            build_message(1, "radio.Ask"),
            build_message(2, "radio.Ask", dup_of="1.0"),
        ],
    )
    unused: Any = None
    adapter = SharkdMessageDetailsAdapter(
        unused, unused, index, unused, unused, unused
    )

    with pytest.raises(NotFoundError, match=r"2\.0 is a copy .* dup_of"):
        list(adapter.decode(PLAIN_MANIFEST, ["1.0", "2.0"]))


def test_given_frames_of_s3_when_read_then_original_bytes_from_one_pass(
    tmp_path: Path,
) -> None:
    trace = tmp_path / "merged.pcapng"
    trace.write_bytes(build_pcapng([b"aaaa", b"bbbb", b"cccc", b"dddd"]))
    originals = _OriginalFrames(trace)

    plain = originals.add_to(_build_frame(1, "of a person"))
    second = originals.add_to(_build_frame(2, "PSIM: nas-1, open"))
    fourth = originals.add_to(_build_frame(4, "PSIM: nas-1, open"))

    assert len(plain.sources) == 1
    assert [s.data for s in second.sources] == [b"XXXX", b"bbbb"]
    assert [s.data for s in fourth.sources] == [b"XXXX", b"dddd"]
    with pytest.raises(ToolError, match="has no frame 9"):
        originals.add_to(_build_frame(9, "PSIM: nas-1, open"))


def _build_frame(number: int, comment: str) -> DissectedFrame:
    node = DissectionNode("frame.comment", comment, value=comment)
    return DissectedFrame(
        number,
        (DissectionNode("pkt_comment", "", (node,)),),
        (DataSource(id=0, name="Frame", length=4, data=b"XXXX"),),
    )
