"""Labels of a trace: the correct answer that a person confirmed (G.3.3)."""

import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from jsonschema import Draft202012Validator
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

LABELS_FILE: Final = "labels.yaml"
_AFTER_LAST_SUB: Final = 1_000_000

# Frame of the original file, and place of the message in this frame.
type Message = tuple[int, int]


class LabelsError(Exception):
    """A file of labels cannot be used."""


@dataclass(frozen=True, slots=True)
class MessageSet:
    """Messages that a person named, some of them by a whole frame."""

    frames: frozenset[int]
    messages: frozenset[Message]

    def __contains__(self, message: Message) -> bool:
        """Tell if the person named this message or its frame."""
        return message[0] in self.frames or message in self.messages

    def overlaps(self, other: MessageSet) -> bool:
        """Tell if a message can be in both sets."""
        return bool(
            self.frames & other.frames
            or any(message in other for message in self.messages)
            or any(message in self for message in other.messages)
        )

    def list_unknown(self, known: Iterable[Message]) -> list[str]:
        """Return the names that fit no message of `known`."""
        found = set(known)
        frames = self.frames - {frame for frame, _ in found}
        return [str(frame) for frame in sorted(frames)] + [
            format_message(message) for message in sorted(self.messages - found)
        ]


@dataclass(frozen=True, slots=True)
class LabelledProcedure:
    """One real run of a procedure."""

    name: str
    ue: str
    variant: str
    start: Message
    end: Message
    outcome: str
    steps: Mapping[str, MessageSet]


@dataclass(frozen=True, slots=True)
class Labels:
    """The labels of one trace."""

    trace: str
    is_confirmed: bool
    labelled_by: str
    is_blind: bool
    ues: Mapping[str, MessageSet]
    procedures: Sequence[LabelledProcedure]

    def find_ue(self, message: Message) -> str | None:
        """Return the real UE of a message, or None for a message of a node."""
        return next(
            (ue for ue, named in self.ues.items() if message in named), None
        )


def parse_message(text: str) -> Message:
    """Return the message with the name `<frame>.<place in the frame>`."""
    frame, _, sub = text.partition(".")
    return int(frame), int(sub)


def format_message(message: Message) -> str:
    """Return the name of a message, such as `669.2`."""
    return f"{message[0]}.{message[1]}"


def read_labels(path: Path, schema_path: Path) -> Labels:
    """Read a file `labels.yaml`.

    Raises:
        LabelsError: The file breaks its schema, or its parts do not agree.
    """
    try:
        document = YAML(typ="safe").load(path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except (OSError, YAMLError, json.JSONDecodeError) as err:
        raise LabelsError(f"cannot read {path}: {err}") from err
    errors = [
        f"{error.json_path}: {error.message}"
        for error in Draft202012Validator(schema).iter_errors(document)
    ]
    if errors:
        raise LabelsError(f"{path}: {'; '.join(sorted(errors))}")
    labels = Labels(
        trace=document["trace"],
        is_confirmed=document["status"] == "confirmed",
        labelled_by=document["labelled_by"],
        is_blind=document["blind"],
        ues={ue: _build_set(names) for ue, names in document["ues"].items()},
        procedures=[_build_procedure(item) for item in document["procedures"]],
    )
    problems = _find_problems(labels)
    if problems:
        raise LabelsError(f"{path}: {'; '.join(problems)}")
    return labels


def _build_set(names: Sequence[int | str]) -> MessageSet:
    return MessageSet(
        frozenset(name for name in names if isinstance(name, int)),
        frozenset(
            parse_message(name) for name in names if isinstance(name, str)
        ),
    )


def _build_procedure(item: Mapping[str, Any]) -> LabelledProcedure:
    start, end = item["start"], item["end"]
    return LabelledProcedure(
        name=item["id"],
        ue=item["ue"],
        variant=item["variant"],
        start=(start, 0) if isinstance(start, int) else parse_message(start),
        end=(
            (end, _AFTER_LAST_SUB)
            if isinstance(end, int)
            else parse_message(end)
        ),
        outcome=item["outcome"],
        steps={
            step: _build_set(names)
            for step, names in item.get("steps", {}).items()
        },
    )


def _find_problems(labels: Labels) -> list[str]:
    ues = list(labels.ues.items())
    problems = [
        f"{first} and {second} have a message in common"
        for place, (first, messages) in enumerate(ues)
        for second, others in ues[place + 1 :]
        if messages.overlaps(others)
    ]
    names = [procedure.name for procedure in labels.procedures]
    if len(names) != len(set(names)):
        problems.append("two procedures have the same id")
    for procedure in labels.procedures:
        if procedure.ue not in labels.ues:
            problems.append(f"{procedure.name} has no known UE")
        if procedure.end < procedure.start:
            problems.append(f"{procedure.name} ends before it starts")
    return problems
