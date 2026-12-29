from pathlib import Path

import pytest

from build_large_trace import write_large_trace
from measure_pipeline import describe_times, list_ranges
from psim_adapters.parquet_file import connect
from psim_adapters.wireshark.pcapng_reader import read_frames
from split_trace import PROTOCOLS, split_trace
from trace_sites import build_timeline_query, build_topology

GOLDEN = Path("test/golden")


@pytest.fixture(scope="module")
def trace(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("large") / "trace.pcapng"
    write_large_trace(GOLDEN, path, 1_000_000)
    return path


def test_given_ranges_when_listed_then_all_frames_and_an_overlap() -> None:
    assert list_ranges(10_000, 3) == [(1, 3334), (2335, 6668), (5669, 10_000)]


def test_given_times_when_described_then_milliseconds() -> None:
    times = describe_times([number / 1000 for number in range(1, 102)])

    assert times == {"p50": 51.0, "p95": 96.0, "max": 101.0}


def test_given_trace_when_split_then_each_protocol_has_its_frames(
    trace: Path, tmp_path: Path
) -> None:
    paths = split_trace(trace, tmp_path, 10**9)

    assert [path.stem for path in paths] == list(PROTOCOLS)
    transports = {
        path.stem: {frame.data[23] for frame in read_frames(path)}
        for path in paths
    }
    assert transports == {
        "s1ap": {132},
        "ngap": {132},
        # Two nodes also try TCP, and nobody answers.
        "diameter": {6, 132},
        "gtpv2": {17},
        "pfcp": {17},
        "sbi": {6},
    }


def test_given_limit_when_split_then_files_stay_small(
    trace: Path, tmp_path: Path
) -> None:
    paths = split_trace(trace, tmp_path, 5000)

    assert max(path.stat().st_size for path in paths) < 8000


def test_given_sites_when_topology_built_then_addresses_are_unique() -> None:
    topology = build_topology(GOLDEN, f"sha256:{'0' * 64}")

    addresses = [a for node in topology.nodes for a in node.addresses]
    # 8 nodes in the 4G lab and 11 in the 5GS lab.
    assert len(set(addresses)) == len(addresses) == 20 * (8 + 11)


def test_given_index_when_timeline_built_then_one_ue_for_each_session(
    trace: Path, tmp_path: Path
) -> None:
    index = str(tmp_path / "index.parquet")
    rows = [
        (number, frame.ts_ns, ".".join(map(str, frame.data[26:30])))
        for number, frame in enumerate(read_frames(trace), start=1)
    ]
    with connect() as connection:
        connection.execute(
            "CREATE TABLE m (frame UINTEGER, ts BIGINT, src_ip VARCHAR)"
        )
        connection.executemany("INSERT INTO m VALUES (?, ?, ?)", rows)
        connection.execute(
            f"COPY (SELECT *, 0::USMALLINT AS sub FROM m) TO '{index}'"  # noqa: S608
        )
        result = connection.execute(
            build_timeline_query("ue-"), {"index": index}
        ).fetchall()

    # The trace has whole sessions, and each source has the same frames.
    sizes: dict[str, int] = {}
    for _, _, ue, _, _ in result:
        sizes[ue] = sizes.get(ue, 0) + 1
    assert len(sizes) % 2 == 0
    assert len(set(sizes.values())) == 2
