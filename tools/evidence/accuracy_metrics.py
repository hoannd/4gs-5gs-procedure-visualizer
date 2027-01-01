"""Accuracy of the pipeline on labelled traces (SAD-PSIM-001, table G3-5).

ADR-PSIM-019 has the choices that the table leaves open, such as when an
instance is the answer for a real procedure.
"""

from collections import Counter, defaultdict
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Final, NamedTuple, Self

from accuracy_labels import (
    LabelledProcedure,
    Labels,
    Message,
    format_message,
    parse_message,
)
from psim_core.binding.trial_binding import TrialBinding, TrialStep
from psim_core.model.vocabulary import BindingMethod, BindingState

GROUPS: Final = ("correlation", "detection", "binding")
# Level "sure" of table C7-6.
_SURE_SCORE: Final = 0.8
# The bindings that table G3-5 gives a target.
_TARGET_METHODS: Final = ("anchor", "typed")
# Each variant "a" has priority P1, and one more has it too (table A5-1).
_P1_LETTER: Final = "a"
_OTHER_P1: Final = "5g/1b"


@dataclass(frozen=True, slots=True)
class FoundBinding:
    """Messages that S7 gave to a step."""

    step: str
    method: str
    messages: tuple[Message, ...]
    state: BindingState
    reason: str | None = None
    # The scenario permits a network to leave the step out.
    is_optional: bool = False


@dataclass(frozen=True, slots=True)
class FoundInstance:
    """Procedure Instance of S6."""

    name: str
    variant: str
    outcome: str
    score: float
    messages: frozenset[Message]
    bindings: tuple[FoundBinding, ...]
    # One part of a larger instance, such as the TAU of variant 5a.
    is_part: bool = False
    # Score of each other variant of the family, from its discriminators.
    alternatives: Mapping[str, float] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Result:
    """What the pipeline found in one trace."""

    # UE Context of each message of the index, or None.
    contexts: Mapping[Message, str | None]
    weak_links: frozenset[Message]
    instances: Sequence[FoundInstance]

    @classmethod
    def from_document(cls, document: Mapping[str, Any]) -> Self:
        """Read the content of a file `result.json`."""
        return cls(
            contexts={
                parse_message(name): context
                for name, context in document["contexts"].items()
            },
            weak_links=frozenset(map(parse_message, document["weak_links"])),
            instances=[
                FoundInstance(
                    name=item["name"],
                    variant=item["variant"],
                    outcome=item["outcome"],
                    score=item["score"],
                    messages=frozenset(map(parse_message, item["messages"])),
                    bindings=tuple(
                        FoundBinding(
                            step=binding["step"],
                            method=binding["method"],
                            messages=tuple(
                                map(parse_message, binding["messages"])
                            ),
                            state=BindingState(binding["state"]),
                            reason=binding.get("reason"),
                            is_optional=binding.get("is_optional", False),
                        )
                        for binding in item["bindings"]
                    ),
                    is_part=item.get("is_part", False),
                    alternatives=item.get("alternatives", {}),
                )
                for item in document["instances"]
            ],
        )


class Target(NamedTuple):
    """Limit of a ratio in table G3-5."""

    text: str
    limit: float
    is_minimum: bool

    def is_met(self, ratio: float) -> bool:
        """Compare a ratio with the limit."""
        if self.is_minimum:
            return ratio >= self.limit
        # "Below 5 %" does not include 5 %, but "0" includes 0.
        return ratio < self.limit or ratio == self.limit == 0


@dataclass(frozen=True, slots=True)
class Measurement:
    """One row of the report: a ratio with its two counts."""

    group: str
    name: str
    count: int
    total: int
    target: Target | None = None

    @property
    def state(self) -> str:
        """Say if the ratio meets its target."""
        if not self.total:
            return "no data"
        if self.target is None:
            return "report"
        is_met = self.target.is_met(self.count / self.total)
        return "ok" if is_met else "MISSED"


_NONE_ALLOWED: Final = Target("0 %", 0, is_minimum=False)
_BELOW_5: Final = Target("< 5 %", 0.05, is_minimum=False)
_FROM_90: Final = Target(">= 90 %", 0.90, is_minimum=True)
_FROM_95: Final = Target(">= 95 %", 0.95, is_minimum=True)
_FROM_99: Final = Target(">= 99 %", 0.99, is_minimum=True)
_ALL: Final = Target("100 %", 1, is_minimum=True)


@dataclass(frozen=True, slots=True)
class Trial:
    """Trial binding of a variant on one labelled run (G.3.4)."""

    trace: str
    procedure: str
    variant: str
    # None when the pipeline did not find the run as this variant.
    result: TrialBinding | None

    @property
    def is_passed(self) -> bool:
        """Tell whether the content of the variant fits the run."""
        return self.result is not None and self.result.is_passed


@dataclass(frozen=True, slots=True)
class Margin:
    """How safe the choice of one variant was, in its worst instance."""

    # Lowest confidence of an instance with the right variant.
    score: float
    # The other variant that came closest, from any of these instances.
    rival: str | None = None
    rival_score: float = 0.0

    def include(self, instance: FoundInstance) -> Margin:
        """Return the margin with one more instance."""
        rival, rival_score = self.rival, self.rival_score
        for variant, score in instance.alternatives.items():
            if rival is None or score > rival_score:
                rival, rival_score = variant, score
        return Margin(min(self.score, instance.score), rival, rival_score)


class Accuracy:
    """Counts of all labelled traces, and the list of the wrong cases."""

    def __init__(self) -> None:
        """Start without a trace."""
        self.mistakes: list[str] = []
        # Real variant and found variant of each pair, for the matrix.
        self.confusion: Counter[tuple[str, str]] = Counter()
        # The right variants, to show which discriminators are weak.
        self.margins: dict[str, Margin] = {}
        self.trials: list[Trial] = []
        self._counts: Counter[str] = Counter()
        self._methods: defaultdict[str, Counter[bool]] = defaultdict(Counter)

    def add(self, trace: str, labels: Labels, result: Result) -> None:
        """Count one trace.

        Args:
            trace: Name for the list of the wrong cases, such as `lab/4g/3a`.
            labels: What a person found in the trace.
            result: What the pipeline found in it.
        """
        for mistake in (
            *self._add_correlation(labels, result),
            *self._add_detection(labels, result),
        ):
            self.mistakes.append(f"{trace}: {mistake}")
        self.trials += _list_trials(trace, labels, result)

    def _add_correlation(self, labels: Labels, result: Result) -> Iterator[str]:
        ues_of: defaultdict[str, set[str]] = defaultdict(set)
        contexts_of: defaultdict[str, set[str]] = defaultdict(set)
        for message, context in sorted(result.contexts.items()):
            ue = labels.find_ue(message)
            self._counts["labelled"] += ue is not None
            self._counts["node"] += ue is None
            if context is None:
                if ue is not None:
                    self._counts["missed"] += 1
                    yield f"{format_message(message)} of {ue} has no UE Context"
                continue
            self._counts["linked"] += 1
            self._counts["weak"] += message in result.weak_links
            ues = ues_of[context]
            if ue is None:
                self._counts["extra"] += 1
                yield (
                    f"{format_message(message)} is in {context}, but has no UE"
                )
            else:
                ues.add(ue)
                contexts_of[ue].add(context)
        yield from self._add_unknown(labels, result)
        self._counts["contexts"] += len(ues_of)
        self._counts["ues"] += len(labels.ues)
        for context, ues in sorted(ues_of.items()):
            if len(ues) > 1:
                self._counts["merged"] += 1
                yield f"{context} merges {', '.join(sorted(ues))}"
        for ue, contexts in sorted(contexts_of.items()):
            if len(contexts) > 1:
                self._counts["split"] += 1
                yield f"{ue} is split into {', '.join(sorted(contexts))}"

    def _add_unknown(self, labels: Labels, result: Result) -> Iterator[str]:
        """Count the messages that S4 did not find."""
        for ue, named in labels.ues.items():
            unknown = named.list_unknown(result.contexts)
            self._counts["labelled"] += len(unknown)
            self._counts["missed"] += len(unknown)
            for name in unknown:
                yield f"{name} of {ue} is not in the Message Index"

    def _add_detection(self, labels: Labels, result: Result) -> Iterator[str]:
        pairs = _match(labels, result)
        found = {id(instance) for instance in pairs.values()}
        for procedure in labels.procedures:
            instance = pairs.get(procedure.name)
            if _is_p1(procedure.variant):
                self._counts["p1"] += 1
                self._counts["p1 found"] += instance is not None
            if instance is None:
                yield f"{procedure.name}, {procedure.variant}, is not found"
            else:
                yield from self._add_pair(procedure, instance)
            yield from self._add_binding(procedure, instance)
        for instance in result.instances:
            if instance.is_part and id(instance) not in found:
                # The larger instance stands for it (ADR-PSIM-046).
                continue
            self._counts["instances"] += 1
            is_sure = instance.score >= _SURE_SCORE
            self._counts["sure"] += is_sure
            if id(instance) not in found:
                yield (
                    f"{instance.name}, {instance.variant}, is not a real "
                    "procedure"
                )

    def _add_pair(
        self, procedure: LabelledProcedure, instance: FoundInstance
    ) -> Iterator[str]:
        self._counts["matched"] += 1
        self.confusion[procedure.variant, instance.variant] += 1
        if instance.variant == procedure.variant:
            self._counts["right variant"] += 1
            self._counts["sure and right"] += instance.score >= _SURE_SCORE
            margin = self.margins.get(instance.variant, Margin(instance.score))
            self.margins[instance.variant] = margin.include(instance)
        else:
            yield (
                f"{procedure.name} is {procedure.variant}, found as "
                f"{instance.variant}"
            )
        outcome = instance.outcome.partition("::")[0]
        if outcome == procedure.outcome:
            self._counts["right outcome"] += 1
        else:
            yield (
                f"{procedure.name} ends with {procedure.outcome}, found as "
                f"{outcome}"
            )

    def _add_binding(
        self, procedure: LabelledProcedure, instance: FoundInstance | None
    ) -> Iterator[str]:
        if not procedure.steps:
            return
        # The steps of another variant are other steps, so they do not count.
        is_right = (
            instance is not None and instance.variant == procedure.variant
        )
        bindings = {
            binding.step: binding
            for binding in (instance.bindings if instance and is_right else ())
            if binding.messages
        }
        self._counts["steps"] += len(procedure.steps)
        for step in procedure.steps:
            if step in bindings:
                self._counts["bound steps"] += 1
            else:
                yield f"{procedure.name}, step {step}, has no binding"
        for step, binding in bindings.items():
            named = procedure.steps.get(step)
            is_correct = named is not None and all(
                message in named for message in binding.messages
            )
            self._methods[binding.method][is_correct] += 1
            if not is_correct:
                names = ", ".join(map(format_message, binding.messages))
                yield (
                    f"{procedure.name}, step {step}, has the wrong message "
                    f"{names} by {binding.method}"
                )

    def measure(self) -> list[Measurement]:
        """Return the rows of table G3-5 that labels can answer."""
        correlation, detection, binding = GROUPS
        count = self._counts
        rows = [
            (
                correlation,
                "merged UE Contexts",
                "merged",
                "contexts",
                _NONE_ALLOWED,
            ),
            (correlation, "split UEs", "split", "ues", _BELOW_5),
            (correlation, "messages with a weak link", "weak", "linked", None),
            (
                correlation,
                "messages of a UE without it",
                "missed",
                "labelled",
                None,
            ),
            (correlation, "messages of a node in a UE", "extra", "node", None),
            (detection, "coverage, P1", "p1 found", "p1", _FROM_95),
            (detection, "precision", "matched", "instances", _FROM_95),
            (detection, "right variant", "right variant", "matched", _FROM_90),
            (detection, "right outcome", "right outcome", "matched", _FROM_95),
            (
                detection,
                "sure and right variant",
                "sure and right",
                "sure",
                _FROM_95,
            ),
        ]
        measurements = [
            Measurement(group, name, count[part], count[total], target)
            for group, name, part, total, target in rows
        ]
        methods = [
            *_TARGET_METHODS,
            *sorted(self._methods.keys() - set(_TARGET_METHODS)),
        ]
        measurements += [
            Measurement(
                binding,
                f"right message, {method}",
                self._methods[method][True],
                self._methods[method].total(),
                _FROM_99 if method in _TARGET_METHODS else None,
            )
            for method in methods
        ]
        measurements.append(
            Measurement(
                binding,
                "steps with a binding",
                count["bound steps"],
                count["steps"],
                _FROM_95,
            )
        )
        measurements.append(
            Measurement(
                binding,
                "runs that pass the trial binding",
                sum(trial.is_passed for trial in self.trials),
                len(self.trials),
                _ALL,
            )
        )
        return measurements


def _list_trials(trace: str, labels: Labels, result: Result) -> list[Trial]:
    pairs = _match(labels, result)
    return [
        Trial(
            trace,
            procedure.name,
            procedure.variant,
            _try_binding(procedure, instance)
            if instance is not None and instance.variant == procedure.variant
            else None,
        )
        for procedure in labels.procedures
        if procedure.steps
        for instance in [pairs.get(procedure.name)]
    ]


def _try_binding(
    procedure: LabelledProcedure, instance: FoundInstance
) -> TrialBinding:
    return TrialBinding.from_steps(
        TrialStep(
            name=item.step,
            state=item.state,
            method=BindingMethod(item.method),
            reason=item.reason,
            is_optional=item.is_optional,
            is_named=item.step in procedure.steps,
            is_anchor=any(
                message in procedure.steps.get(item.step, ())
                for message in instance.messages
            ),
        )
        for item in instance.bindings
    )


def _is_p1(variant: str) -> bool:
    return variant.endswith(_P1_LETTER) or variant == _OTHER_P1


def _match(labels: Labels, result: Result) -> dict[str, FoundInstance]:
    """Give each real procedure at most one instance, the best one first.

    More than half of the messages of the instance must be messages of the
    procedure: they belong to its UE, from its start to its end. The variant
    plays no part, because a wrong variant has its own measurement.
    """
    candidates = []
    for place, procedure in enumerate(labels.procedures):
        real = {
            message
            for message in result.contexts
            if procedure.start <= message <= procedure.end
            and message in labels.ues[procedure.ue]
        }
        for number, instance in enumerate(result.instances):
            common = len(instance.messages & real)
            if 2 * common > len(instance.messages):
                share = common / len(instance.messages | real)
                candidates.append((-share, place, number))
    pairs: dict[str, FoundInstance] = {}
    used: set[int] = set()
    for _, place, number in sorted(candidates):
        name = labels.procedures[place].name
        if name not in pairs and number not in used:
            pairs[name] = result.instances[number]
            used.add(number)
    return pairs
