#!/usr/bin/env python3
"""Take one measurement of the pipeline on one trace, as one line of JSON.

Each measurement needs a process of its own, because Linux tells the peak
memory of the programs that a process started only for all of them together.
The tool runs in the image of the worker. The nine measurements of R0 are in
IMP-PSIM-001, table 33.
"""

import argparse
import hashlib
import json
import marshal
import resource
import shutil
import sys
import time
from collections import Counter
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from statistics import quantiles
from tempfile import TemporaryDirectory, gettempdir
from threading import Event, Thread
from typing import Any, Final, Self

from early_stages import EarlyStages
from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.parquet_file import connect
from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.wireshark.decoding_setup import DecodingSetup
from psim_adapters.wireshark.listed_frames import NUMBER_FIELD
from psim_adapters.wireshark.part_decoding import (
    DecodingProcesses,
    RecordSource,
    decode_trace,
)
from psim_adapters.wireshark.pdml_reader import list_frame_ranges
from psim_adapters.wireshark.programs import (
    PROFILE_NAME,
    open_program,
    run_program,
)
from psim_adapters.wireshark.sharkd_frame_reader import SharkdFrameReader
from psim_adapters.wireshark.sharkd_session import SharkdSession
from psim_adapters.wireshark.simple_frames import (
    list_fields,
    read_simple_frame,
)
from psim_adapters.wireshark.trace_cut import TraceCutter
from psim_adapters.wireshark.trace_lanes import PartSizes
from psim_adapters.wireshark.tshark_fields import (
    build_reading_command,
    read_field_rows,
)
from psim_adapters.wireshark.tshark_message_records_adapter import (
    build_field_request,
)
from psim_core.decoding.message_details import list_frames
from psim_core.model import DecodeInputs, DecodeManifest
from psim_core.model.artifact_paths import get_index_directory
from psim_core.model.decode_manifest import DECODING_ENGINE_REV
from psim_core.model.errors import PsimError
from psim_core.model.nas_notes import NASNotes
from split_trace import split_trace
from trace_sites import build_timeline_query, build_topology

TOOL_NAME: Final = "measure_pipeline.py"

_GIBIBYTE: Final = 1 << 30
_MEGABYTE: Final = 10**6
_KIBIBYTE: Final = 1024
_FRAME_REQUESTS: Final = 200
_QUERY_RUNS: Final = 20
_WATCH_SECONDS: Final = 0.5
_UE_PREFIX: Final = "ue-000000000000-"
_TIMELINE_FILE: Final = "timeline.parquet"
# Frames that a range shares with the one before it (SAD C.4.6).
_OVERLAP: Final = 1000
_TCP_LANE: Final = ("--disable-protocol", "sctp", "--disable-protocol", "udp")
_OTHER_LANE: Final = ("--disable-protocol", "tcp")

# The timeline of one UE, the first query of SAD C.5.6.
_TIMELINE_QUERY: Final = """
    SELECT m.frame, m.sub, m.ts, m.interface, m.src_node, m.dst_node,
           m.msg_type, m.cause, m.cipher_state
    FROM read_parquet($index) AS m
    JOIN read_parquet($timeline) AS t USING (frame, sub)
    WHERE t.ue = $ue AND m.dup_of IS NULL
    ORDER BY m.ts, m.frame, m.sub
"""


@dataclass(frozen=True, slots=True)
class Bench:
    """What each measurement gets."""

    trace: Path
    setup: DecodingSetup
    golden: Path
    content: Path
    work_dir: Path
    ranges: int
    processes: int

    @property
    def area(self) -> TemporaryArea:
        """The place for the parts of the trace."""
        return TemporaryArea(self.work_dir / "temporary")

    @property
    def profile(self) -> dict[str, bytes]:
        """Files of the Wireshark profile, without ports of one trace."""
        return dict(self.setup.profile.files)

    def build_manifest(self) -> DecodeManifest:
        """Return a manifest that only gives the index its place.

        The trace never went through S1 to S3, so the values are not real.
        """
        zeros = "0" * 64
        name = hashlib.sha256(self.trace.name.encode()).hexdigest()
        inputs = {
            "trace_id": f"sha256:{name}",
            "trace_class": "lab",
            "tools": {
                "wireshark": {"version": "none", "source_sha256": zeros},
                "nas_decipher": dict.fromkeys(
                    ("version", "pycrate", "cryptomobile"), "none"
                ),
                "engine_rev": DECODING_ENGINE_REV,
            },
            "profile": self.setup.profile.describe().model_dump(mode="json"),
            "user_plane_filter": "none",
            "keys": [],
            "nas_declared": [],
            "adapter_rev": self.setup.rules.adapter_rev,
            "topology_rev": zeros[:12],
        }
        return DecodeManifest.from_inputs(DecodeInputs.from_document(inputs))

    def find_index(self) -> str:
        """Return the path of the index that `measure_index` wrote."""
        manifest = self.build_manifest()
        path = get_index_directory(
            manifest.inputs.trace_id, manifest.manifest_id
        )
        store = FilesystemArtifactsAdapter(self.work_dir)
        return str(store.retrieve_directory(path) / "part-*.parquet")


def measure_split(bench: Bench) -> dict[str, Any]:
    """Write one file for each protocol, for the other measurements."""
    limit = 200 * _MEGABYTE
    paths = split_trace(bench.trace, bench.work_dir / "protocols", limit)
    return {"files": [str(path) for path in paths]}


def measure_tshark(bench: Bench) -> dict[str, Any]:
    """Run only the first command of the Index pass."""
    return {"seconds": _run_tshark(bench, bench.trace)}


def _run_tshark(
    bench: Bench, trace: Path, options: Sequence[str] = ()
) -> float:
    fields = list_fields(
        bench.setup.rules.dissection,
        build_field_request(bench.setup),
        bench.setup.rules.frame_lists,
    )
    command = build_reading_command(
        trace, ["-C", PROFILE_NAME, *options, "-T", "fields"]
    )
    for name in fields:
        command += ["-e", name]
    start = time.perf_counter()
    with open_program(command, profile=bench.profile) as lines:
        for _ in lines:
            pass
    return round(time.perf_counter() - start, 2)


def measure_lanes(bench: Bench) -> dict[str, Any]:
    """Run the processes of figure C4-5 at the same time."""
    lanes: list[tuple[Path, Sequence[str]]] = [(bench.trace, _TCP_LANE)]
    with TemporaryDirectory(dir=bench.work_dir) as directory:
        start = time.perf_counter()
        for number, (first, last) in enumerate(
            list_ranges(count_frames(bench.trace), bench.ranges)
        ):
            part = Path(directory, f"range-{number}.pcapng")
            _cut_trace(bench.trace, part, first, last)
            lanes.append((part, _OTHER_LANE))
        cut_seconds = time.perf_counter() - start
        with ThreadPoolExecutor(len(lanes)) as pool:
            seconds = list(
                pool.map(lambda lane: _run_tshark(bench, *lane), lanes)
            )
        total = time.perf_counter() - start
    return {
        "seconds": round(total, 2),
        "cut_seconds": round(cut_seconds, 2),
        "tcp_lane_seconds": seconds[0],
        "range_seconds": seconds[1:],
    }


def measure_range(bench: Bench) -> dict[str, Any]:
    """Run only the first range of the lane of SCTP and UDP."""
    first, last = list_ranges(count_frames(bench.trace), bench.ranges)[0]
    with TemporaryDirectory(dir=bench.work_dir) as directory:
        part = Path(directory, "range.pcapng")
        _cut_trace(bench.trace, part, first, last)
        seconds = _run_tshark(bench, part, _OTHER_LANE)
    return {"seconds": seconds, "range_frames": last - first + 1}


def _cut_trace(trace: Path, part: Path, first: int, last: int) -> None:
    files = [str(path.resolve()) for path in (trace, part)]
    run_program(["editcap", "-r", *files, f"{first}-{last}"])


def list_ranges(frame_count: int, count: int) -> list[tuple[int, int]]:
    """Divide the frames into ranges that begin with some earlier frames."""
    size = -(-frame_count // count)
    return [
        (max(1, first - _OVERLAP), min(first + size - 1, frame_count))
        for first in range(1, frame_count + 1, size)
    ]


def count_frames(trace: Path) -> int:
    """Return the number of frames in a file."""
    command = ["capinfos", "-T", "-r", "-M", "-c", str(trace.resolve())]
    return int(run_program(command).split()[-1])


def measure_rows(bench: Bench) -> dict[str, Any]:
    """Count the frames whose tree S4 reads in its second pass."""
    rules = bench.setup.rules.dissection
    frame_lists = bench.setup.rules.frame_lists
    request = build_field_request(bench.setup)
    unclear: list[int] = []
    protocols: Counter[str] = Counter()
    frame_count = waiting_bytes = 0
    start = time.perf_counter()
    for row in read_field_rows(
        bench.trace,
        list_fields(rules, request, frame_lists),
        ("-C", PROFILE_NAME),
        profile=bench.profile,
    ):
        pdus = read_simple_frame(row, rules, request, frame_lists)
        if pdus == ():
            continue
        frame_count += 1
        # S4 keeps these rows in a temporary file until the second pass.
        waiting_bytes += len(marshal.dumps(row))
        if pdus is None:
            unclear.append(int(row[NUMBER_FIELD][0]))
            layers = row["frame.protocols"][0].split(":")
            protocols[next(n for n in layers if rules.find_protocol(n))] += 1
    return {
        "seconds": round(time.perf_counter() - start, 2),
        "frames_with_pdu": frame_count,
        "second_pass_frames": dict(protocols),
        "waiting_rows_bytes": waiting_bytes,
        "second_pass_ranges": len(list_frame_ranges(unclear)),
    }


def measure_index(bench: Bench) -> dict[str, Any]:
    """Run the whole S4 with `--processes`, and keep the index."""
    manifest = bench.build_manifest()
    source = RecordSource(
        bench.setup.rules,
        build_topology(bench.golden, manifest.inputs.trace_id),
        bench.profile,
        build_field_request(bench.setup),
        # The notes have no effect on the time that S4 needs.
        NASNotes(schema_version=1, manifest_id=manifest.manifest_id, notes=()),
    )
    processes = DecodingProcesses(bench.processes, bench.area)
    index = DuckDBMessagesAdapter(FilesystemArtifactsAdapter(bench.work_dir))
    start = time.perf_counter()
    message_count = index.store(
        manifest,
        decode_trace(source, bench.trace, processes, PartSizes()),
    )
    seconds = time.perf_counter() - start
    files = Path(bench.find_index())
    size = sum(f.stat().st_size for f in files.parent.glob(files.name))
    with connect() as connection:
        columns = connection.execute(
            "SELECT split_part(path_in_schema, ',', 1) AS name,"
            " sum(total_compressed_size)::BIGINT AS size"
            " FROM parquet_metadata($files) GROUP BY name"
            " ORDER BY size DESC LIMIT 6",
            {"files": str(files)},
        ).fetchall()
        protocols = connection.execute(
            "SELECT protocol, count(*) FROM read_parquet($files)"
            " GROUP BY ALL ORDER BY ALL",
            {"files": str(files)},
        ).fetchall()
    return {
        "seconds": round(seconds, 2),
        "processes": bench.processes,
        "messages": message_count,
        "messages_by_protocol": dict(protocols),
        "index_bytes": size,
        "largest_columns": dict(columns),
    }


def measure_timeline(bench: Bench) -> dict[str, Any]:
    """Query the timeline of one UE in the index of `measure_index`."""
    index = bench.find_index()
    timeline = bench.work_dir / f"{bench.trace.stem}-{_TIMELINE_FILE}"
    with connect() as connection:
        connection.execute(
            f"COPY ({build_timeline_query(_UE_PREFIX)})"
            f" TO '{timeline}' (FORMAT parquet, COMPRESSION zstd)",
            {"index": index},
        )
        ues = connection.execute(
            "SELECT DISTINCT ue FROM read_parquet($file) ORDER BY ue",
            {"file": str(timeline)},
        ).fetchall()
    step = max(1, len(ues) // _QUERY_RUNS)
    seconds, sizes = [], []
    for (ue,) in ues[::step][:_QUERY_RUNS]:
        # The product opens DuckDB for each query, with one thread.
        start = time.perf_counter()
        with connect() as connection:
            rows = connection.execute(
                _TIMELINE_QUERY,
                {"index": index, "timeline": str(timeline), "ue": ue},
            ).fetchall()
        seconds.append(time.perf_counter() - start)
        sizes.append(len(rows))
    return {
        "ues": len(ues),
        "timeline_bytes": timeline.stat().st_size,
        "messages_of_a_ue": [min(sizes), max(sizes)],
        "query_ms": describe_times(seconds),
    }


def measure_probe(bench: Bench) -> dict[str, Any]:
    """Run the whole S2 with `--processes`, and keep its report."""
    return _open_early_stages(bench).probe(bench.trace)


def measure_decipher(bench: Bench) -> dict[str, Any]:
    """Run the whole S3 on the copy and the report of `measure_probe`."""
    trace_id = bench.build_manifest().inputs.trace_id
    topology = build_topology(bench.golden, trace_id)
    return _open_early_stages(bench).decipher(topology)


def _open_early_stages(bench: Bench) -> EarlyStages:
    inputs = bench.build_manifest().inputs
    processes = DecodingProcesses(bench.processes, bench.area)
    return EarlyStages(bench.work_dir, bench.content, processes, inputs)


def measure_detail(bench: Bench) -> dict[str, Any]:
    """Decode the messages of one session in full, like stage S8.

    The index comes from `measure_index`. A session has all procedures of
    one UE, so it is larger than each of its instances.
    """
    index = bench.find_index()
    timeline = build_timeline_query(_UE_PREFIX)
    sessions = f"SELECT DISTINCT ue FROM ({timeline}) ORDER BY ue"  # noqa: S608 - a constant
    query = f"SELECT frame, sub FROM ({timeline}) WHERE ue = $ue"  # noqa: S608 - a constant
    with connect() as connection:
        ues = connection.execute(sessions, {"index": index}).fetchall()
        # One session in the middle of the trace.
        (ue,) = ues[len(ues) // 2]
        rows = connection.execute(query, {"index": index, "ue": ue}).fetchall()
    keys = [f"{frame}.{sub}" for frame, sub in rows]
    messages = DuckDBMessagesAdapter(FilesystemArtifactsAdapter(bench.work_dir))
    records = list(messages.retrieve(bench.build_manifest(), keys))
    cutter = TraceCutter(bench.area)
    start = time.perf_counter()
    with cutter.open(bench.trace, count_frames(bench.trace), records) as file:
        cut_seconds = time.perf_counter() - start
        reader = SharkdFrameReader(bench.profile)
        count = sum(
            frame.error is None
            for frame in reader.read(
                file.path, list_frames(records), file.numbers
            )
        )
    return {
        "seconds": round(time.perf_counter() - start, 2),
        "cut_seconds": round(cut_seconds, 2),
        "messages": len(records),
        "decoded_frames": count,
        "loaded_frames": None if file.numbers is None else len(file.numbers),
    }


def measure_sharkd(bench: Bench) -> dict[str, Any]:
    """Load the trace into sharkd and ask for frames in all parts of it."""
    frame_count = count_frames(bench.trace)
    step = max(1, frame_count // _FRAME_REQUESTS)
    numbers = range(1, frame_count + 1, step)[:_FRAME_REQUESTS]
    start = time.perf_counter()
    with SharkdSession.open(bench.trace, bench.profile) as session:
        load_seconds = time.perf_counter() - start
        seconds = []
        for number in numbers:
            start = time.perf_counter()
            session.request("frame", frame=number, proto=True, bytes=True)
            seconds.append(time.perf_counter() - start)
    return {
        "seconds": round(load_seconds, 2),
        "frame_request_ms": describe_times(seconds),
    }


def describe_times(seconds: Sequence[float]) -> dict[str, float]:
    """Return the median, the percentile 95 and the maximum in ms."""
    cuts = quantiles(seconds, n=20, method="inclusive")
    values = {"p50": cuts[9], "p95": cuts[18], "max": max(seconds)}
    return {name: round(value * 1000, 1) for name, value in values.items()}


_MEASUREMENTS: Final[dict[str, Callable[[Bench], dict[str, Any]]]] = {
    "split": measure_split,
    "tshark": measure_tshark,
    "lanes": measure_lanes,
    "range": measure_range,
    "rows": measure_rows,
    "index": measure_index,
    "timeline": measure_timeline,
    "probe": measure_probe,
    "decipher": measure_decipher,
    "detail": measure_detail,
    "sharkd": measure_sharkd,
}


def _get_peak_megabytes(who: int) -> int:
    # For the children, Linux gives the peak of the largest one.
    peak = resource.getrusage(who).ru_maxrss * _KIBIBYTE
    return round(peak / _MEGABYTE)


class _PeakWatch:
    """Find the peak memory and disk space of this and its programs.

    Each process counts with its share of the pages that others use too.
    The files in `/tmp` are in the memory of the worker as well.
    """

    def __init__(self, work_dir: Path) -> None:
        self.programs_bytes = 0
        self.disk_bytes = 0
        self._work_dir = work_dir
        self._disk_start = shutil.disk_usage(work_dir).used
        self.tmp_bytes = 0
        self._ended = Event()
        self._thread = Thread(target=self._watch, daemon=True)

    def __enter__(self) -> Self:
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._ended.set()
        self._thread.join()

    def _watch(self) -> None:
        while not self._ended.wait(_WATCH_SECONDS):
            self.programs_bytes = max(self.programs_bytes, _sum_memory())
            used = shutil.disk_usage(gettempdir()).used
            self.tmp_bytes = max(self.tmp_bytes, used)
            # An open file without a name counts here too.
            used = shutil.disk_usage(self._work_dir).used - self._disk_start
            self.disk_bytes = max(self.disk_bytes, used)


def _sum_memory() -> int:
    total = 0
    for path in Path("/proc").glob("[0-9]*/smaps_rollup"):
        try:
            text = path.read_text(encoding="ascii")
        except OSError:
            # The process has ended.
            continue
        total += sum(
            int(line.split()[1])
            for line in text.splitlines()
            if line.startswith("Pss:")
        )
    return total * _KIBIBYTE


def run(argv: Sequence[str]) -> int:
    """Take one measurement and return 0, or 1 with a message on an error."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("measurement", choices=_MEASUREMENTS)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--content", type=Path, default=Path("content"))
    parser.add_argument("--golden", type=Path, default=Path("test/golden"))
    parser.add_argument("--ranges", type=int, default=3)
    parser.add_argument("--processes", type=int, default=4)
    parser.add_argument(
        "--memory-limit-gb",
        type=int,
        default=13,
        help="Address space of each program. Without a limit, a large trace "
        "can take the memory of the whole machine.",
    )
    args = parser.parse_args(argv)
    limit = args.memory_limit_gb * _GIBIBYTE
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    try:
        args.work_dir.mkdir(parents=True, exist_ok=True)
        bench = Bench(
            args.trace,
            read_decoding_setup(args.content),
            args.golden,
            args.content,
            args.work_dir,
            args.ranges,
            args.processes,
        )
        with _PeakWatch(args.work_dir) as watch:
            result = _MEASUREMENTS[args.measurement](bench)
        document = {
            "measurement": args.measurement,
            "trace": args.trace.name,
            "bytes": args.trace.stat().st_size,
            "frames": count_frames(args.trace),
            **result,
            "total_peak_mb": round(watch.programs_bytes / _MEGABYTE),
            "tmp_peak_mb": round(watch.tmp_bytes / _MEGABYTE),
            "disk_peak_mb": round(watch.disk_bytes / _MEGABYTE),
            "tool_peak_mb": _get_peak_megabytes(resource.RUSAGE_CHILDREN),
            "python_peak_mb": _get_peak_megabytes(resource.RUSAGE_SELF),
        }
    except (PsimError, OSError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    sys.stdout.write(f"{json.dumps(document)}\n")
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
