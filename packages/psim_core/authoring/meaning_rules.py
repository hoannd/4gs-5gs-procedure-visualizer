"""Third layer of table D1-8: the parts of the content agree."""

from collections.abc import Iterator, Sequence

from psim_core.authoring.content_issue import (
    ContentIssue,
    ContentRule,
    Severity,
)
from psim_core.authoring.content_set import (
    ContentFile,
    ContentSet,
    PlacedStep,
    list_message_steps,
    list_steps,
)
from psim_core.authoring.source_document import Location
from psim_core.authoring.story_rules import list_story_state_issues
from psim_core.model.content_files import (
    InterfaceRules,
    LifelinesFile,
    StatesFile,
    VerificationFile,
)
from psim_core.model.content_values import TunnelState
from psim_core.model.identifiers import compute_json_rev
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.scenario import (
    MessageStep,
    ScenarioVariant,
    StateStep,
    Step,
    TimerStep,
    TunnelStep,
)
from psim_core.model.signature import (
    CompositeSignature,
    SimpleSignature,
)
from psim_core.model.spec_entry import SpecEntry, SpecIE
from psim_core.model.spec_sources import SpecSources


def list_meaning_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return the findings of the third layer."""
    yield from _check_displayed_states(content)
    yield from _check_verifications(content)
    yield from _check_entry_versions(content)
    yield from _check_written_entries(content)
    yield from _check_message_entries(content)
    yield from list_story_state_issues(content)
    for file in content.list_files(ScenarioVariant):
        yield from _check_interfaces(file, content)
        yield from _check_states(file)
        yield from _check_tunnels(file)
        yield from _check_phases(file)
        yield from _check_timers(file)
        yield from _check_signature(file, content)
        yield from _check_copies(file, content)


def compute_step_hash(step: Step) -> str:
    """Return the hash that says whether a verification is still valid."""
    fields = step.model_dump(mode="json", include={"match", "spec_ref"})
    return compute_json_rev(fields)


def _check_interfaces(
    file: ContentFile[ScenarioVariant], content: ContentSet
) -> Iterator[ContentIssue]:
    vocabulary = content.get_model(LifelinesFile)
    rules = content.get_model(InterfaceRules)
    table = {} if rules is None else {r.interface: r for r in rules.interfaces}
    if vocabulary is None:
        return
    for placed, step in list_message_steps(file):
        left, right = (
            _get_node_type(vocabulary, key) for key in (step.from_, step.to)
        )
        rule = table.get(step.interface)
        if rule is None:
            message = f"interfaces.yaml has no interface {step.interface}"
        elif not rule.joins(left, right):
            message = f"{step.interface} does not join {left} and {right}"
        else:
            continue
        yield placed.report(ContentRule.MEANING_INTERFACE, "interface", message)


def _get_node_type(vocabulary: LifelinesFile, key: str) -> str:
    role = vocabulary.roles.get(key)
    return vocabulary.lifelines[role.base if role else key].type


def _check_states(
    file: ContentFile[ScenarioVariant],
) -> Iterator[ContentIssue]:
    """Go from `before` through all steps to `after` (figure D1-2)."""
    state = file.model.before.list_values()
    for placed in list_steps(file):
        if isinstance(placed.step, StateStep):
            state |= placed.step.set.list_values()
    after = file.model.after.list_values()
    for name in sorted(state.keys() | after.keys()):
        if state.get(name) != after.get(name):
            message = (
                f"the steps end with {name} = {state.get(name, 'no value')}, "
                f"but after has {after.get(name, 'no value')}"
            )
            yield file.report(
                ContentRule.MEANING_STATE, ("after", name), message
            )


def _check_tunnels(
    file: ContentFile[ScenarioVariant],
) -> Iterator[ContentIssue]:
    tunnels = file.model.tunnels
    state = dict(tunnels.before or {}) if tunnels else {}
    after = dict(tunnels.after or {}) if tunnels else {}
    for placed in list_steps(file):
        step = placed.step
        # A tunnel that changes keeps its state.
        if isinstance(step, TunnelStep) and step.event != "modified":
            state[step.name] = TunnelState(step.event)
    for name in sorted(state.keys() | after.keys()):
        actual = state.get(name, TunnelState.NONE)
        expected = after.get(name, TunnelState.NONE)
        if actual is not expected:
            message = (
                f"the steps end with {name} = {actual}, "
                f"but after has {expected}"
            )
            yield file.report(
                ContentRule.MEANING_TUNNEL, ("tunnels", "after", name), message
            )


def _check_phases(
    file: ContentFile[ScenarioVariant],
) -> Iterator[ContentIssue]:
    rule = ContentRule.MEANING_PHASE
    for number, screen in enumerate(file.model.screens):
        order = {step.id: index for index, step in enumerate(screen.steps)}
        last = -1
        for index, phase in enumerate(screen.phases):
            location = ("screens", number, "phases", index)
            missing = {phase.from_, phase.to} - order.keys()
            if missing:
                message = f"no step {', '.join(sorted(missing))}"
                yield file.report(rule, location, message)
                continue
            first, end = order[phase.from_], order[phase.to]
            if first > end:
                message = f"phase {phase.key} ends before it starts"
                yield file.report(rule, location, message)
            elif first <= last:
                message = f"phase {phase.key} starts inside an earlier phase"
                yield file.report(rule, location, message)
            last = max(last, end)


def _check_timers(
    file: ContentFile[ScenarioVariant],
) -> Iterator[ContentIssue]:
    running: dict[str, PlacedStep] = {}
    for placed in list_steps(file):
        step = placed.step
        if not isinstance(step, TimerStep):
            continue
        if step.event == "start" and not step.carries_over:
            running[step.timer] = placed
        else:
            running.pop(step.timer, None)
    for name, placed in running.items():
        message = (
            f"timer {name} does not stop or expire, "
            "so the step needs carries_over: true"
        )
        yield placed.report(ContentRule.MEANING_TIMER, "timer", message)


def _check_signature(
    file: ContentFile[ScenarioVariant], content: ContentSet
) -> Iterator[ContentIssue]:
    """Compare the steps with the signature that finds the procedure.

    A signature is short on purpose (C.7.1). So each message it needs must
    be a step, but a step does not need to be in the signature.
    """
    needed: set[str] = set()
    possible: set[str] = set()
    for _, step in list_message_steps(file):
        names = step.match.list_message_types() if step.match else []
        possible.update(names)
        if not step.optional:
            needed.update(names)
    for signature in _list_simple_signatures(file.model, content):
        family = signature.family
        for name in sorted({item.msg_type for item in signature.required}):
            if name not in needed:
                message = (
                    f"the signature {family} needs {name}, "
                    "but no mandatory step has it"
                )
                yield file.report(
                    ContentRule.MEANING_SIGNATURE, ("signature",), message
                )
        for word, choice in (
            ("start", signature.start),
            ("end", signature.end),
        ):
            if possible.isdisjoint(item.msg_type for item in choice.any):
                message = f"no step has a message of {word} in {family}"
                yield file.report(
                    ContentRule.MEANING_SIGNATURE, ("signature",), message
                )


def _list_simple_signatures(
    variant: ScenarioVariant, content: ContentSet
) -> Iterator[SimpleSignature]:
    families = content.map_signatures()
    for signature in families.values():
        if not any(
            item.variant == variant.variant for item in signature.variants or ()
        ):
            continue
        parts: Sequence[SimpleSignature | CompositeSignature | None] = (
            [families.get(item.family) for item in signature.sequence]
            if isinstance(signature, CompositeSignature)
            else [signature]
        )
        yield from (p for p in parts if isinstance(p, SimpleSignature))


def _check_copies(
    file: ContentFile[ScenarioVariant], content: ContentSet
) -> Iterator[ContentIssue]:
    variants = content.map_variants()
    for placed in list_steps(file):
        target = placed.step.same_as
        if target is None:
            continue
        origin = variants.get("/".join(target.split("/")[:2]))
        steps = {} if origin is None else _map_steps(origin)
        other = steps.get(target)
        if other is not None and _get_copy_part(other) != _get_copy_part(
            placed.step
        ):
            message = f"kind, interface or match differs from {target}"
            yield placed.report(ContentRule.MEANING_SAME_AS, "same_as", message)


def _map_steps(file: ContentFile[ScenarioVariant]) -> dict[str, Step]:
    return {placed.step_id: placed.step for placed in list_steps(file)}


def _get_copy_part(step: Step) -> tuple[object, ...]:
    if isinstance(step, MessageStep):
        return (step.kind, step.interface, step.match)
    return (step.kind,)


def _check_displayed_states(content: ContentSet) -> Iterator[ContentIssue]:
    for file in content.list_files(StatesFile):
        seen: dict[str, str] = {}
        for key, state in file.model.states.items():
            for generation, values in state.when.items():
                name = f"{generation} {sorted(values.list_values().items())}"
                if name in seen:
                    message = f"{key} has the same values as {seen[name]}"
                    yield file.report(
                        ContentRule.MEANING_STATE,
                        ("states", key, "when", generation),
                        message,
                    )
                seen[name] = key


def _check_verifications(content: ContentSet) -> Iterator[ContentIssue]:
    """Find steps that a person must compare again (figure D6-3)."""
    rule = ContentRule.MEANING_VERIFICATION
    steps = {
        step_id: step
        for file in content.list_files(ScenarioVariant)
        for step_id, step in _map_steps(file).items()
    }
    sources = content.get_model(SpecSources)
    versions = {} if sources is None else sources.get_versions()
    for file in content.list_files(VerificationFile):
        for index, item in enumerate(file.model.root):
            step = steps.get(item.step)
            if step is None:
                yield file.report(rule, (index, "step"), f"no step {item.step}")
                continue
            if compute_step_hash(step) != item.step_hash:
                message = f"{item.step} changed, compare it with the spec again"
                yield file.report(
                    rule, (index, "step_hash"), message, Severity.WARNING
                )
            current = versions.get(item.spec.doc)
            if current != item.spec.version:
                message = (
                    f"{item.step}: {item.spec.doc} is {item.spec.version} "
                    f"here and {current or 'absent'} in sources.yaml"
                )
                yield file.report(
                    rule, (index, "spec"), message, Severity.WARNING
                )


def _check_entry_versions(content: ContentSet) -> Iterator[ContentIssue]:
    sources = content.get_model(SpecSources)
    versions = {} if sources is None else sources.get_versions()
    for file in content.list_files(SpecEntry):
        source = file.model.source
        current = versions.get(source.doc)
        if current != source.version:
            message = (
                f"{source.doc} is {source.version} here "
                f"and {current or 'absent'} in sources.yaml"
            )
            yield file.report(
                ContentRule.REFERENCE_SPEC, ("source", "version"), message
            )


def _check_written_entries(content: ContentSet) -> Iterator[ContentIssue]:
    """Compare each entry that a person wrote with the generated one (D.5.6)."""
    written, generated = content.split_spec_entries()
    entries = {file.model.spec_key: file.model for file in generated}
    for file in written:
        entry = entries.get(file.model.spec_key)
        if entry is not None:
            ies = entry.ies
            if entry.source.kind == "openapi":
                ies = _copy_conditions(file.model.ies, ies)
            yield from _compare_ies(file, ("ies",), file.model.ies, ies)


def _copy_conditions(
    written: Sequence[SpecIE], generated: Sequence[SpecIE]
) -> tuple[SpecIE, ...]:
    """Return the generated IEs with C where the person found a condition.

    An OpenAPI file only says if a property is mandatory. The condition of an
    optional property is in the text of the spec.
    """
    known = {ie.id: ie for ie in written}
    result = []
    for ie in generated:
        other = known.get(ie.id)
        if other is None:
            result.append(ie)
            continue
        children = _copy_conditions(other.children, ie.children)
        is_condition = (other.presence, ie.presence) == ("C", "O")
        presence = "C" if is_condition else ie.presence
        changes = {"children": children, "presence": presence}
        result.append(ie.model_copy(update=changes))
    return tuple(result)


def _check_message_entries(content: ContentSet) -> Iterator[ContentIssue]:
    """Report a message type that has no entry in a family of entries.

    A family is the part of the name before the last point. It has no
    generated entry as long as nobody wrote its generator.
    """
    _, generated = content.split_spec_entries()
    families = {_get_family(file.model.spec_key) for file in generated}
    # A message with one table for each direction has two entries, and the
    # message type is the family of both.
    known = {
        name
        for key in content.map_spec_entries()
        for name in (key, _get_family(key))
    }
    for file in content.list_files(ProtocolAdapter):
        for location, name in _iterate_message_types(file.model):
            if _get_family(name) in families and name not in known:
                message = f"{name} has no Spec Entry"
                yield file.report(ContentRule.MEANING_SPEC, location, message)


def _get_family(name: str) -> str:
    return name.rpartition(".")[0]


def _iterate_message_types(
    adapter: ProtocolAdapter,
) -> Iterator[tuple[Location, str]]:
    for key, item in (adapter.message.types or {}).items():
        yield ("message", "types", key), item.type
    for index, rule in enumerate(adapter.message.rules):
        yield ("message", "rules", index), rule.set.type


def _compare_ies(
    file: ContentFile[SpecEntry],
    location: Location,
    written: Sequence[SpecIE],
    generated: Sequence[SpecIE],
) -> Iterator[ContentIssue]:
    """Return the IEs that differ in presence, type or attributes.

    The generated entry can have more IEs, because a person stops earlier.
    """
    known = {ie.id: ie for ie in generated}
    for index, ie in enumerate(written):
        place = (*location, index)
        other = known.get(ie.id)
        if other is None:
            message = f"the generated entry has no IE {ie.id} here"
            yield file.report(ContentRule.MEANING_SPEC, place, message)
            continue
        for name, value, expected in (
            ("presence", ie.presence, other.presence),
            ("type", ie.type, other.type),
            ("attrs", *_list_shared_attributes(ie, other)),
        ):
            if value != expected:
                message = (
                    f"{name} of {ie.id} is {value} here "
                    f"and {expected} in the generated entry"
                )
                yield file.report(
                    ContentRule.MEANING_SPEC, (*place, name), message
                )
        yield from _compare_ies(
            file, (*place, "children"), ie.children, other.children
        )


def _list_shared_attributes(
    written: SpecIE, generated: SpecIE
) -> tuple[dict[str, object], dict[str, object]]:
    """Return the attributes that the person wrote, with both values."""
    left = {} if written.attrs is None else written.attrs.model_dump()
    right = {} if generated.attrs is None else generated.attrs.model_dump()
    return left, {name: right.get(name) for name in left}
