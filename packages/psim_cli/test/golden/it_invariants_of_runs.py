"""The rows of table G3-2 that compare several runs on one golden trace."""

import shutil
from collections.abc import Iterator
from functools import partial
from pathlib import Path
from typing import Any, Final

import pytest
from ruamel.yaml import YAML

from psim_adapters import pipeline_factory
from psim_adapters.postgres.database import build_engine, migrate_database
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.test.database.temporary_database import create_database
from psim_adapters.wireshark.pcapng_reader import read_frames
from psim_adapters.wireshark.programs import run_program
from psim_adapters.wireshark.trace_lanes import PartSizes
from psim_adapters.wireshark.trace_parts import split_trace
from psim_cli.test.golden.golden_run import (
    CONTENT_REV,
    GOLDEN,
    LOG_FILE,
    GoldenRun,
    run_pipeline,
    run_psim,
)
from psim_core.model import EvidencePack
from psim_core.model.artifact_paths import PACK_FILE
from psim_core.model.identifiers import compute_trace_id
from psim_core.test.reproducibility import list_differences, list_files

pytestmark = pytest.mark.integration

ALL_LEVELS: Final = 6
# So small that each of these traces has several ranges of frames.
SMALL_PARTS: Final = PartSizes(
    undivided_frames=0, range_frames=60, connection_bytes=60_000, overlap=20
)
DIVIDED_ADAPTERS: Final = (
    "TsharkProbeFramesAdapter",
    "TsharkMessageRecordsAdapter",
)
CONTENT: Final = GOLDEN.parents[1] / "content"
SIGNATURE: Final = "signatures/4g/s1-release.yaml"


@pytest.mark.parametrize("name", ["lab/4g/1a", "lab/5g/1a"])
@pytest.mark.invariant("Tái lập")
def test_given_other_ranges_of_frames_when_run_again_then_files_are_equal(
    name: str,
    tmp_path: Path,
    server_url: str,
    content: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    monkeypatch.setenv("PSIM_WORKER_CONCURRENCY", "1")
    (run,) = run_pipeline(
        GOLDEN / name, first, server_url, last_level=ALL_LEVELS, content=content
    )
    monkeypatch.setenv("PSIM_WORKER_CONCURRENCY", "4")
    parts = _count_parts(monkeypatch)
    (again,) = run_pipeline(
        GOLDEN / name,
        second,
        server_url,
        last_level=ALL_LEVELS,
        content=content,
    )

    assert len(parts) == len(DIVIDED_ADAPTERS)
    assert min(parts) > 1
    (evidence,) = run.evidence
    assert again.records == run.records
    assert again.evidence[0].instance_id == evidence.instance_id
    pack_id = evidence.pack.pack_id
    summaries = [
        f"{root}/{pack_id}/{PACK_FILE}"
        for root in ("packs", "publish/evidence")
    ]
    # The log has the time of each line.
    assert list_differences(first, second) == [LOG_FILE, *summaries]
    for path in summaries:
        left, right = (
            EvidencePack.from_json((data_dir / path).read_bytes())
            for data_dir in (first, second)
        )
        # A person gives this time, so it is an input (G.3.2).
        assert left.approved_at != right.approved_at
        same_time = left.model_copy(update={"approved_at": right.approved_at})
        assert same_time.to_json() == (second / path).read_bytes()


def _count_parts(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Divide each trace from now on, and return the numbers of parts."""
    for name in DIVIDED_ADAPTERS:
        adapter = getattr(pipeline_factory, name)
        monkeypatch.setattr(
            pipeline_factory, name, partial(adapter, sizes=SMALL_PARTS)
        )
    counts: list[int] = []
    for module in (
        "psim_adapters.wireshark.part_decoding",
        "psim_adapters.wireshark.tshark_probe_frames_adapter",
    ):
        _watch_split(monkeypatch, f"{module}.split_trace", counts)
    return counts


def _watch_split(
    monkeypatch: pytest.MonkeyPatch, target: str, counts: list[int]
) -> None:
    def split(*args: Any) -> Any:
        parts = split_trace(*args)
        counts.append(len(parts))
        return parts

    monkeypatch.setattr(target, split)


@pytest.mark.invariant("Định danh")
def test_given_two_machines_when_same_files_merged_then_same_trace_id(
    tmp_path: Path, server_url: str
) -> None:
    sources = [
        GOLDEN / "lab/4g/3a/lab-4g-3a.pcapng",
        GOLDEN / "lab/5g/3a/lab-5g-3a.pcapng",
    ]
    trace_ids = []
    for name, points in (("first", (0, 1)), ("second", (1, 0))):
        # Other places, and the files in the other order.
        machine = tmp_path / name
        machine.mkdir()
        files = []
        for point in points:
            path = machine / f"{name}-{point}.pcapng"
            shutil.copyfile(sources[point], path)
            files.append(f"point-{point}={path}")
        for url in create_database(server_url):
            migrate_database(url)
            environment = {
                "PSIM_DATA_DIR": str(machine / "data"),
                "PSIM_DATABASE_URL": url,
                "PSIM_IMAGE": name,
            }
            trace_ids.append(
                run_psim(environment, "ingest", "--trace-class=lab", *files)
            )

    assert trace_ids[0] == trace_ids[1]
    # Another machine can write another head into the merged file.
    (merged,) = (tmp_path / "first/data").rglob("merged.pcapng")
    other = tmp_path / "other.pcapng"
    run_program(
        [
            "editcap",
            "--capture-comment",
            "another machine",
            str(merged),
            str(other),
        ]
    )
    assert other.read_bytes() != merged.read_bytes()
    assert compute_trace_id(read_frames(other)) == trace_ids[0]


@pytest.fixture
def run(tmp_path: Path, server_url: str, content: Path) -> Iterator[GoldenRun]:
    # A run of its own, because the test adds results to it.
    yield from run_pipeline(
        GOLDEN / "lab/4g/3a",
        tmp_path / "data",
        server_url,
        last_level=ALL_LEVELS,
        content=content,
    )


@pytest.mark.invariant("Định danh")
def test_given_new_signature_when_detected_again_then_old_instance_opens(
    run: GoldenRun, tmp_path: Path
) -> None:
    (evidence,) = run.evidence
    old = evidence.instance_id
    (correlation,) = run.data_dir.glob("evidence/*/*/correlate/*")
    engine = build_engine(run.environment["PSIM_DATABASE_URL"])
    entries = PostgresCatalogEntriesAdapter(engine)
    instance = entries.retrieve_instance(old)
    files = list_files(run.data_dir)

    new_revision = run_psim(
        run.environment,
        "detect",
        correlation.name,
        f"--content-dir={_change_signature(tmp_path)}",
    )

    try:
        new = entries.retrieve_instances(new_revision)
        assert new
        assert old not in {item.instance_id for item in new}
        assert entries.retrieve_instance(old) == instance
    finally:
        engine.dispose()
    # Nobody wrote to a file that was there.
    after = list_files(run.data_dir)
    assert len(after) > len(files)
    assert {
        name for name, data in files.items() if after.get(name) != data
    } == {LOG_FILE}
    # A person can still open the instance and its bindings.
    sheet = run_psim(
        run.environment,
        "review",
        "show",
        old,
        f"--content-rev={CONTENT_REV}",
        "--by=reviewer02",
    )
    assert sheet.startswith("approved: ")


def _change_signature(tmp_path: Path) -> Path:
    """Return the content with another weight in one signature."""
    content = tmp_path / "content"
    content.mkdir()
    for path in CONTENT.iterdir():
        if path.name != "signatures":
            (content / path.name).symlink_to(path)
    shutil.copytree(CONTENT / "signatures", content / "signatures")
    yaml = YAML()
    path = content / SIGNATURE
    document = yaml.load(path.read_text(encoding="utf-8"))
    document["variants"][0]["when"][0]["weight"] -= 1
    with path.open("w", encoding="utf-8") as file:
        yaml.dump(document, file)
    return content
