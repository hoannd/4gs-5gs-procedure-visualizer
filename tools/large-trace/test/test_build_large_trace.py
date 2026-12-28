import json
from collections import defaultdict
from pathlib import Path

import pytest

from build_large_trace import SESSION_PERIOD_NS, run, write_large_trace
from ip_frames import rewrite_frame
from lab_sources import SITE_COUNT, SOURCES
from psim_adapters.wireshark.pcapng_reader import read_frames

GOLDEN = Path(__file__).parents[3] / "test" / "golden"
# 20 sessions of each source, one for each site, and some more.
SIZE_BYTES = 6_000_000


def read_lab_frames() -> list[bytes]:
    return [
        frame.data
        for source in SOURCES
        for frame in read_frames(GOLDEN / source.path)
    ]


def test_given_lab_traces_when_built_twice_then_same_file(
    tmp_path: Path,
) -> None:
    paths = [tmp_path / name for name in ("a.pcapng", "b.pcapng")]

    summaries = [write_large_trace(GOLDEN, path, SIZE_BYTES) for path in paths]

    assert summaries[0] == summaries[1]
    assert paths[0].read_bytes() == paths[1].read_bytes()
    assert paths[0].stat().st_size == summaries[0].byte_count >= SIZE_BYTES


def test_given_large_trace_when_read_then_whole_sessions_in_order(
    tmp_path: Path,
) -> None:
    path = tmp_path / "large.pcapng"
    summary = write_large_trace(GOLDEN, path, SIZE_BYTES)

    frames = list(read_frames(path))

    assert summary.sessions_per_source > SITE_COUNT
    assert len(frames) == summary.frame_count
    assert len(frames) == summary.sessions_per_source * len(read_lab_frames())
    assert max(frame.ts_ns for frame in frames) == summary.last_ts_ns
    # The second session of a site starts after the first one.
    assert summary.last_ts_ns - summary.first_ts_ns > SESSION_PERIOD_NS


def test_given_large_trace_when_read_then_no_copy_shares_a_connection(
    tmp_path: Path,
) -> None:
    path = tmp_path / "large.pcapng"
    summary = write_large_trace(GOLDEN, path, SIZE_BYTES)
    lab_syns = [frame for frame in read_lab_frames() if is_syn(frame)]

    times = defaultdict(list)
    for frame in read_frames(path):
        if is_syn(frame.data):
            times[frame.data[26:38]].append(frame.ts_ns)

    connections = {frame[26:38] for frame in lab_syns}
    want = len(connections) * summary.sessions_per_source
    assert len(times) == want


def is_syn(frame: bytes) -> bool:
    return frame[23] == 6 and frame[47] == 2


def test_given_first_session_ports_when_rewritten_then_valid_checksums() -> (
    None
):
    # The lab left the TCP and UDP checksums to the network card, so only the
    # checksum of IP has a correct value to compare with.
    for frame in read_lab_frames():
        copy = rewrite_frame(frame, 0)

        assert copy[:34] == frame[:34]
        assert rewrite_frame(copy, 0) == copy
        assert add_words(copy[14:34]) == 0xFFFF
        if frame[23] in (6, 17):
            end = 14 + int.from_bytes(copy[16:18])
            length = (end - 34).to_bytes(2)
            pseudo_header = copy[26:34] + bytes([0, copy[23]]) + length
            assert add_words(pseudo_header + copy[34:end]) == 0xFFFF


def add_words(data: bytes) -> int:
    data += bytes(len(data) % 2)
    total = sum(
        int.from_bytes(data[start : start + 2])
        for start in range(0, len(data), 2)
    )
    while total > 0xFFFF:
        total = (total & 0xFFFF) + (total >> 16)
    return total


def test_given_too_large_size_when_run_then_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "large.pcapng"

    code = run([f"--golden={GOLDEN}", f"--output={output}", "--size-mb=9999"])

    assert code == 1
    assert "the limit is" in capsys.readouterr().err
    assert not output.exists()


def test_given_small_size_when_run_then_one_session_and_summary(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "large.pcapng"

    assert run([f"--golden={GOLDEN}", f"--output={output}", "--size-mb=0"]) == 0

    summary = json.loads(capsys.readouterr().out)
    assert summary["sessions_per_source"] == 1
    # The 4G session has the subscriber ...001, so this one is only in 5GS.
    assert b"imsi-001010000000002" in output.read_bytes()
