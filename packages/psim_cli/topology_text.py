"""Show the draft of a Topology Map to a person, and write it as YAML."""

import json
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import Final

from psim_core.model.errors import InputDataError
from psim_core.model.topology_draft import (
    NodeSuggestion,
    SuggestionState,
    TopologyDraft,
)

_LANGUAGE: Final = "en"
_PROBLEMS: Final = {
    SuggestionState.SEVERAL_TYPES: "several types",
    SuggestionState.RELAY: "maybe a relay",
    SuggestionState.UNCERTAIN: "not certain",
    SuggestionState.NO_HINT: "no rule fits",
}


def describe_draft(draft: TopologyDraft) -> Iterator[str]:
    """Return one line for each node."""
    for node in draft.nodes:
        yield f"node {node.address}: {_describe(node)}"


def _describe(node: NodeSuggestion) -> str:
    reasons = "; ".join(
        hint.reason.get(_LANGUAGE, next(iter(hint.reason.values())))
        + ("" if len(hint.types) == 1 else f" ({' or '.join(hint.types)})")
        for hint in node.hints
    )
    if node.state is SuggestionState.SUGGESTED:
        return f"{node.type}, {reasons}"
    problem = f"give the type, {_PROBLEMS[node.state]}"
    return f"{problem}: {reasons}" if reasons else problem


def build_topology_text(draft: TopologyDraft) -> str:
    """Return a Topology Map with the suggested nodes, as YAML.

    A node without a type is a comment, so nobody takes it for a decision.
    """
    lines = [
        "# Draft of the Topology Map. Compare each node with the network,",
        "# and give each one the name that the diagrams show.",
        "schema_version: 1",
        f"trace: {draft.inputs.trace_id}",
        "nodes:",
    ]
    totals = Counter(node.type for node in draft.nodes)
    numbers: Counter[str] = Counter()
    for node in draft.nodes:
        address = json.dumps(node.address)
        if node.type is None:
            lines += [
                f"  # {_describe(node)}",
                f"  # - {{name: , type: , addresses: [{address}]}}",
            ]
            continue
        numbers[node.type] += 1
        name = node.type.upper()
        if totals[node.type] > 1:
            name = f"{name}-{numbers[node.type]}"
        lines += [
            f"  # {_describe(node)}",
            f"  - {{name: {name}, type: {node.type}, addresses: [{address}]}}",
        ]
    return "\n".join(lines) + "\n"


def write_new_file(path: Path, text: str) -> None:
    """Write a file that does not exist yet.

    Raises:
        InputDataError: The file exists, or the directory cannot take it.
    """
    try:
        with path.open("x", encoding="utf-8") as file:
            file.write(text)
    except FileExistsError:
        raise InputDataError(
            f"{path} exists already, and a person can have changed it"
        ) from None
    except OSError as err:
        raise InputDataError(f"cannot write {path}: {err.strerror}") from err
