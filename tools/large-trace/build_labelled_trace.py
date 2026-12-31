#!/usr/bin/env python3
"""Build a large trace with its labels, to measure the accuracy with many UEs.

Each session of the large trace is a copy of a lab trace with a subscriber of
its own. So the labels of the lab trace, which a person confirmed, are also
those of the copy, and no result of the pipeline has a part in them.
"""

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Final

from ruamel.yaml import YAML

from build_large_trace import FrameOrigin, write_large_trace
from lab_sources import SOURCES
from psim_core.model.errors import PsimError
from trace_sites import build_topology

TOOL_NAME: Final = "build_labelled_trace.py"
TRACE_FILE: Final = "large-trace.pcapng"
_MEGABYTE: Final = 10**6
_CONFIRMED: Final = "confirmed"
# The map needs an ID, and `measure_accuracy.py` writes the real one later.
_NO_TRACE_ID: Final = f"sha256:{'0' * 64}"


def build_labels(
    labels: Mapping[str, Mapping[str, Any]], origins: Sequence[FrameOrigin]
) -> dict[str, Any]:
    """Return the content of `labels.yaml` for a large trace.

    Args:
        labels: The content of `labels.yaml` of each source, by its name.
        origins: The origin of each frame of the large trace.
    """
    # The frame of the large trace, for each frame of each copy.
    frames: dict[tuple[int, str], dict[int, int]] = {}
    for number, (source, session, frame) in enumerate(origins, start=1):
        frames.setdefault((session, source), {})[frame] = number
    ues: dict[str, list[int | str]] = {}
    procedures: list[dict[str, Any]] = []
    for (_, source), copy in sorted(frames.items()):
        names = {}
        for ue, messages in labels[source]["ues"].items():
            names[ue] = f"ue{len(ues) + 1}"
            ues[names[ue]] = [_move(message, copy) for message in messages]
        procedures += [
            {
                "id": f"p{len(procedures) + place}",
                "ue": names[item["ue"]],
                "variant": item["variant"],
                "start": _move(item["start"], copy),
                "end": _move(item["end"], copy),
                "outcome": item["outcome"],
            }
            for place, item in enumerate(labels[source]["procedures"], start=1)
        ]
    is_confirmed = all(item["status"] == _CONFIRMED for item in labels.values())
    first = next(iter(labels.values()))
    return {
        "schema_version": 1,
        "trace": TRACE_FILE,
        "status": _CONFIRMED if is_confirmed else "draft",
        "labelled_by": f"{TOOL_NAME}, from the labels of the lab traces",
        "blind": all(item["blind"] for item in labels.values()),
        "confirmed_by": first["confirmed_by"] if is_confirmed else None,
        "confirmed_on": first["confirmed_on"] if is_confirmed else None,
        "ues": ues,
        "procedures": procedures,
    }


def _move(message: int | str, frames: Mapping[int, int]) -> int | str:
    """Return the name of a message in the large trace."""
    if isinstance(message, int):
        return frames[message]
    frame, _, sub = message.partition(".")
    return f"{frames[int(frame)]}.{sub}"


def write_labelled_trace(golden: Path, output: Path, size_bytes: int) -> None:
    """Write the trace and the files that `measure_accuracy.py` reads."""
    origins: list[FrameOrigin] = []
    write_large_trace(golden, output / TRACE_FILE, size_bytes, origins)
    labels = {
        source.name: YAML(typ="safe").load(
            (golden / source.path)
            .with_name("labels.yaml")
            .read_text(encoding="utf-8")
        )
        for source in SOURCES
    }
    documents = {
        "labels.yaml": build_labels(labels, origins),
        "topology.yaml": build_topology(golden, _NO_TRACE_ID).model_dump(
            mode="json"
        ),
        "handover.yaml": {
            "source": "lab",
            "files": [{"name": TRACE_FILE}],
            "keys": {"nas": "none", "tls": "none"},
        },
    }
    for name, document in documents.items():
        # JSON is YAML too, and it is faster to write.
        (output / name).write_text(json.dumps(document), encoding="utf-8")


def run(argv: list[str]) -> int:
    """Build the files and return 0, or 1 with a message on an error."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--golden", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--size-mb", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        write_labelled_trace(args.golden, args.output, args.size_mb * _MEGABYTE)
    except (PsimError, OSError, KeyError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    return 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
