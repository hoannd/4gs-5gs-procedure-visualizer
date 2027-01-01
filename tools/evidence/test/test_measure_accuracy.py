import json
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from ruamel.yaml import YAML

import measure_accuracy
from accuracy_labels import LabelsError, read_labels
from accuracy_metrics import Accuracy, Result

ROOT = Path(__file__).resolve().parents[3]
GOLDEN = ROOT / "test/golden"
SCHEMA = GOLDEN / "schemas/labels-1.json"
EXAMPLE = Path(__file__).parent / "accuracy-example"
# Table 2 of accuracy-example/README.md, calculated by hand.
BY_HAND = {
    "merged UE Contexts": (1, 4, "MISSED"),
    "split UEs": (1, 4, "MISSED"),
    "messages with a weak link": (2, 21, "report"),
    "messages of a UE without it": (1, 21, "report"),
    "messages of a node in a UE": (1, 2, "report"),
    "coverage, P1": (4, 5, "MISSED"),
    "precision": (4, 5, "MISSED"),
    "right variant": (3, 4, "MISSED"),
    "right outcome": (3, 4, "MISSED"),
    "sure and right variant": (2, 3, "MISSED"),
    "right message, anchor": (2, 2, "ok"),
    "right message, typed": (1, 2, "MISSED"),
    "steps with a binding": (4, 5, "MISSED"),
    "runs that pass the trial binding": (0, 1, "MISSED"),
}

type Edit = Callable[[dict[str, Any]], object]


@pytest.fixture
def results(tmp_path: Path) -> Path:
    return shutil.copytree(EXAMPLE, tmp_path / "results")


def _run(results: Path, *options: str) -> int:
    return measure_accuracy.run(
        [f"--golden={GOLDEN}", f"--results={results}", *options]
    )


def _measure(directory: Path) -> Accuracy:
    accuracy = Accuracy()
    accuracy.add(
        "small-set",
        read_labels(directory / "labels.yaml", SCHEMA),
        Result.from_document(
            json.loads((directory / "result.json").read_text())
        ),
    )
    return accuracy


def _edit_labels(results: Path, edit: Edit) -> Path:
    path = results / "small-set/labels.yaml"
    document = YAML(typ="safe").load(path.read_text())
    edit(document)
    path.write_text(json.dumps(document))
    return path


def test_given_small_set_when_measured_then_numbers_are_those_by_hand() -> None:
    accuracy = _measure(EXAMPLE / "small-set")

    assert {
        item.name: (item.count, item.total, item.state)
        for item in accuracy.measure()
    } == BY_HAND
    assert accuracy.confusion["4g/1a", "4g/1c"] == 1
    assert accuracy.confusion.total() == 4


def test_given_part_of_larger_instance_when_unmatched_then_not_counted() -> (
    None
):
    directory = EXAMPLE / "small-set"
    document = json.loads((directory / "result.json").read_text())
    # The last instance is not a real procedure. The others are.
    for item in document["instances"]:
        item["is_part"] = True
    accuracy = Accuracy()

    accuracy.add(
        "small-set",
        read_labels(directory / "labels.yaml", SCHEMA),
        Result.from_document(document),
    )

    (precision,) = (
        item for item in accuracy.measure() if item.name == "precision"
    )
    assert (precision.count, precision.total) == (4, 4)


def test_given_small_set_when_run_then_report_has_counts_and_wrong_cases(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert _run(EXAMPLE) == 0

    report = capsys.readouterr().out
    (row,) = (line for line in report.splitlines() if "split UEs" in line)
    assert " ".join(row.split()) == (
        "correlation split UEs 1/4 25.0 % < 5 % MISSED"
    )
    assert "small-set: DRAFT, not blind" in report
    for mistake in (
        "c1 merges ue1, ue2",
        "ue3 is split into c2, c3",
        "p2 is 4g/1a, found as 4g/1c",
        "p5, 4g/2a, is not found",
        "i5, 4g/3b, is not a real procedure",
        "p4 ends with success, found as timeout",
        "p1, step main/s4, has the wrong message 11.0 by typed",
        "p1, step main/s8, has no binding",
        "53.0 of ue4 has no UE Context",
        "5.0 is in c4, but has no UE",
    ):
        assert f"small-set: {mistake}" in report


def test_given_other_variants_when_measured_then_closest_one_is_in_report(
    results: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = results / "small-set/result.json"
    document = json.loads(path.read_text())
    first, second = (
        item for item in document["instances"] if item["variant"] == "4g/3a"
    )
    first["alternatives"] = {"4g/3b": 0.5, "4g/3c": 0.1667}
    second["alternatives"] = {"4g/3b": 0.25}
    path.write_text(json.dumps(document))

    assert _run(results) == 0

    assert "  4g/3a   0.9000  4g/3b with 0.5000\n" in capsys.readouterr().out


def test_given_small_set_when_run_then_report_has_trial_binding(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert _run(EXAMPLE) == 0

    report = " ".join(capsys.readouterr().out.split())
    assert "4g/3a small-set p1 4/5 4/5 FAILED main/s8: not_found" in report
    assert "Optional steps that no run has: 4g/3a main/s9" in report


def test_given_wrong_variant_when_measured_then_trial_fails(
    results: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = results / "small-set/result.json"
    document = json.loads(path.read_text())
    document["instances"][0]["variant"] = "4g/3b"
    path.write_text(json.dumps(document))

    assert _run(results) == 0

    assert "p1 not found as this variant, FAILED" in " ".join(
        capsys.readouterr().out.split()
    )


def test_given_missed_target_when_group_is_required_then_fails() -> None:
    assert _run(EXAMPLE, "--require=binding") == 1


def test_given_correct_result_when_required_then_passes(results: Path) -> None:
    path = results / "small-set/result.json"
    document = json.loads(path.read_text())
    contexts = {"1": "c1", "2": "c2", "3": "c3", "4": "c4", "5": "c4"}
    document["contexts"] = {
        name: contexts[name[0]] if len(name) == 4 else None
        for name in document["contexts"]
    }
    path.write_text(json.dumps(document))

    assert _run(results, "--require=correlation") == 0


def test_given_two_traces_when_measured_then_counts_are_added(
    results: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.copytree(results / "small-set", results / "other-set")

    assert _run(results) == 0

    assert "8/10" in capsys.readouterr().out


def test_given_named_trace_when_measured_then_no_other_one(
    results: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    document = json.loads((results / "small-set/result.json").read_text())
    monkeypatch.setattr(measure_accuracy, "run_psim", lambda *_: "")
    monkeypatch.setattr(measure_accuracy, "build_environment", lambda _: {})
    monkeypatch.setattr(measure_accuracy, "run_pipeline", lambda *_: document)

    code = measure_accuracy.run(
        [
            f"--golden={GOLDEN}",
            f"--trace={results / 'small-set'}",
            f"--data-dir={tmp_path / 'data'}",
            "--content-rev=c0ffee1",
        ]
    )

    assert code == 0
    assert "4/5" in capsys.readouterr().out
    assert (tmp_path / "data/results/small-set/result.json").exists()


def test_given_message_outside_index_when_measured_then_missed(
    results: Path,
) -> None:
    _edit_labels(results, lambda d: d["ues"]["ue2"].append(99))

    accuracy = _measure(results / "small-set")

    (missed,) = (
        item
        for item in accuracy.measure()
        if item.name == "messages of a UE without it"
    )
    assert (missed.count, missed.total) == (2, 22)
    assert "small-set: 99 of ue2 is not in the Message Index" in (
        accuracy.mistakes
    )


@pytest.mark.parametrize(
    ("edit", "message"),
    [
        (lambda d: d["ues"]["ue2"].append(10), "ue1 and ue2 have a message"),
        (lambda d: d["ues"]["ue2"].append("10.0"), "a message in common"),
        (lambda d: d["procedures"][1].update(ue="ue9"), "no known UE"),
        (lambda d: d["procedures"][1].update(end=19), "before it starts"),
        (lambda d: d["procedures"][1].update(id="p1"), "the same id"),
        (lambda d: d.update(status="confirmed"), "confirmed_by"),
        (lambda d: d.pop("blind"), "'blind' is a required property"),
        # YAML reads 669.2 without quotes as a number.
        (lambda d: d["ues"]["ue2"].append(669.2), "669.2"),
    ],
)
def test_given_wrong_labels_when_read_then_refused(
    results: Path, edit: Edit, message: str
) -> None:
    path = _edit_labels(results, edit)

    with pytest.raises(LabelsError, match=message):
        read_labels(path, SCHEMA)


def test_given_no_labels_when_run_then_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _run(tmp_path) == 1

    assert "no labels.yaml" in capsys.readouterr().err


def test_given_stage_that_fails_when_run_then_stops(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *_, **__: SimpleNamespace(stdout="", returncode=1),
    )

    code = measure_accuracy.run(
        [
            f"--golden={GOLDEN}",
            f"--data-dir={tmp_path}",
            "--content-rev=c0ffee1",
        ]
    )

    assert code == 1
    assert "psim database failed" in capsys.readouterr().err


@pytest.mark.parametrize(
    "directory", sorted(p.parent for p in GOLDEN.rglob("labels.yaml")), ids=str
)
def test_given_golden_labels_when_read_then_steps_are_those_of_the_checklist(
    directory: Path,
) -> None:
    labels = read_labels(directory / "labels.yaml", SCHEMA)
    checklist = YAML(typ="safe").load(
        (directory / "checklist.yaml").read_text()
    )["procedure"]
    frames: dict[str, list[int]] = {}
    for message in checklist["messages"]:
        step = message["step"]
        name = step if "/" in step else f"main/{step}"
        frames.setdefault(name, []).append(message["frame"])

    # Another run of the trace can have steps too, but not in the checklist.
    (procedure,) = [
        p for p in labels.procedures if p.variant == checklist["variant"]
    ]
    named = {
        step: messages.frames | {frame for frame, _ in messages.messages}
        for step, messages in procedure.steps.items()
    }
    assert named.keys() == frames.keys()
    for step, found in named.items():
        # The body of a message can be in a second frame, without a name.
        assert frames[step][0] in found
        assert found <= set(frames[step])


@pytest.mark.parametrize(
    "path", sorted(GOLDEN.rglob("labels-blind.yaml")), ids=str
)
def test_given_blind_answer_when_labels_are_completed_then_it_is_kept(
    path: Path,
) -> None:
    answer = read_labels(path, SCHEMA)
    labels = read_labels(path.with_name("labels.yaml"), SCHEMA)

    assert answer.is_blind
    assert not labels.is_blind
    assert all(p in labels.procedures for p in answer.procedures)


def test_given_coverage_when_read_then_53_variants_with_their_labels() -> None:
    rows = {
        cells[0]: cells
        for line in (GOLDEN / "COVERAGE.md").read_text().splitlines()
        if line.startswith(("| 4g/", "| 5g/"))
        for cells in [[cell.strip() for cell in line.strip("|").split("|")]]
        # The table of the variants that wait for a trace has four columns.
        if len(cells) == 6
    }
    labelled = {
        key: cells[4]
        for key, cells in rows.items()
        if cells[4] in {"Nháp", "Đã xác nhận"}
    }

    assert len(rows) == 53
    assert labelled == {
        path.parent.relative_to(GOLDEN / "lab").as_posix(): (
            "Đã xác nhận" if read_labels(path, SCHEMA).is_confirmed else "Nháp"
        )
        for path in GOLDEN.glob("lab/*/*/labels.yaml")
    }
