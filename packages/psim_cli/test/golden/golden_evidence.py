"""Levels 3 to 6 of the comparison with `expected/` (table G3-4 of the SAD)."""

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any, Final

from psim_cli.test.golden.golden_run import Evidence, GoldenRun
from psim_core.model import ProcedureInstance
from psim_core.model.timeline import TimelineEntry

EVIDENCE_FILE: Final = "evidence.json"
PROCEDURES: Final = "procedures"
# A person gives this time, so it is an input and not a result (G.3.2).
_APPROVED_AT: Final = "2026-01-01T00:00:00Z"


def build_evidence(run: GoldenRun) -> dict[str, Any]:
    """Return what the levels 3 to 6 compare, by the name of the level.

    A long trace has the levels 5 and 6 once for each of its procedures.
    """
    document: dict[str, Any] = {"ue_contexts": _build_contexts(run.timeline)}
    if run.instances is not None:
        document["instances"] = _build_instances(run.instances)
    levels = [_build_levels_5_and_6(item) for item in run.evidence]
    if run.is_long:
        return document | {PROCEDURES: levels}
    for level in levels:
        document |= level
    return document


def list_level(evidence: dict[str, Any], level: str) -> list[Any]:
    """Return level 5 or 6 of each procedure that the trace has to compare."""
    return [item[level] for item in evidence.get(PROCEDURES, [evidence])]


def _build_contexts(timeline: Iterable[TimelineEntry]) -> dict[str, list[str]]:
    contexts: dict[str, list[str]] = {}
    for entry in timeline:
        if entry.ue_id is not None:
            # The rest of the ID comes from the revisions of the inputs.
            number = entry.ue_id.rpartition("-")[2]
            contexts.setdefault(number, []).append(entry.message_key)
    return contexts


def _build_instances(
    instances: Iterable[ProcedureInstance],
) -> list[dict[str, Any]]:
    return [
        {
            "family": item.family,
            "variant": item.variant_key,
            "outcome": item.outcome,
            "messages": [
                f"{match.message_key} {match.ref}"
                for match in item.message_keys
            ],
            "confidence": item.confidence.model_dump(mode="json"),
        }
        for item in instances
    ]


def _build_levels_5_and_6(evidence: Evidence) -> dict[str, Any]:
    return {
        "bindings": [
            item.model_dump(
                mode="json",
                include={"step", "state", "method", "message_keys", "reason"},
            )
            for item in evidence.bindings.bindings
        ],
        # This file has the hash of each other file, so it stands for each
        # byte of the pack.
        "pack": evidence.pack.model_dump(mode="json")
        | {"approved_at": _APPROVED_AT},
    }


def split_scores(evidence: dict[str, Any]) -> tuple[Any, list[float]]:
    """Return the evidence without the scores, and the scores in order."""
    instances = [
        {name: value for name, value in item.items() if name != "confidence"}
        for item in evidence["instances"]
    ]
    scores = [
        value
        for item in evidence["instances"]
        for _, value in sorted(item["confidence"].items())
    ]
    return evidence | {"instances": instances}, scores


def write_expected_evidence(run: GoldenRun, expected: Path) -> None:
    """Write the file of this run in the place of the expected file."""
    text = json.dumps(build_evidence(run), ensure_ascii=False, indent=1)
    (expected / EVIDENCE_FILE).write_text(text + "\n", encoding="utf-8")


def read_expected_evidence(expected: Path) -> dict[str, Any]:
    """Return the expected results of the levels 3 to 6."""
    document: dict[str, Any] = json.loads(
        (expected / EVIDENCE_FILE).read_text(encoding="utf-8")
    )
    return document
