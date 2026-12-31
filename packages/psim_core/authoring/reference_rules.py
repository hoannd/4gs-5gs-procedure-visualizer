"""Second layer of table D1-8: each name points to something that exists."""

from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import PurePosixPath
from typing import assert_never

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
from psim_core.authoring.map_rules import list_map_issues
from psim_core.authoring.story_rules import (
    list_story_plan_issues,
    list_story_reference_issues,
)
from psim_core.model.content_files import LifelinesFile, TopologyFile
from psim_core.model.privacy_rules import PrivacyRules
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.scenario import (
    ActionStep,
    MessageStep,
    NoteStep,
    ScenarioVariant,
    StateStep,
    Step,
    StepMatch,
    TimerStep,
    TunnelStep,
)
from psim_core.model.signature import (
    BadMessage,
    CompositeSignature,
    ConditionChoice,
    FailureSignatureFile,
    MessageCondition,
    PriorMessage,
    SignatureFile,
    SimpleSignature,
    VariantTest,
)
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_override import SpecOverride

_STEP_ID_PARTS = 4


def list_reference_issues(content: ContentSet) -> Iterator[ContentIssue]:
    """Return the findings of the second layer."""
    yield from _check_file_names(content)
    yield from _check_lifelines_file(content)
    yield from list_map_issues(content)
    yield from list_story_reference_issues(content)
    yield from list_story_plan_issues(content)
    yield from _check_signature_types(content)
    yield from _check_privacy_rules(content)
    for file in content.list_files(ScenarioVariant):
        yield from _check_screens(file, content)
        yield from _check_message_references(file, content)
        yield from _check_signature_key(file, content)
        yield from _check_links(file, content)


def _check_file_names(content: ContentSet) -> Iterator[ContentIssue]:
    for file in content.list_files(ScenarioVariant):
        generation, name = file.model.variant.split("/")
        expected = PurePosixPath(
            generation, f"case-{int(name[:-1]):02}", f"{name}.yaml"
        )
        if file.path.parts[-3:] != expected.parts:
            message = f"the file of {file.model.variant} must be {expected}"
            yield file.report(ContentRule.REFERENCE_NAME, ("variant",), message)
    for topology in content.list_files(TopologyFile):
        name = f"topology-{topology.model.generation}.yaml"
        if topology.path.name != name:
            message = f"the file must be {name}"
            yield topology.report(
                ContentRule.REFERENCE_NAME, ("generation",), message
            )
    entries: list[ContentFile[SpecEntry] | ContentFile[SpecOverride]] = [
        *content.list_files(SpecEntry),
        *content.list_files(SpecOverride),
    ]
    for entry in entries:
        name = f"{entry.model.spec_key}.yaml"
        if entry.path.name != name:
            message = f"the file must be {name}"
            yield entry.report(
                ContentRule.REFERENCE_NAME, ("spec_key",), message
            )
    signatures = content.list_files(SignatureFile)
    families = Counter(item.model.root.family for item in signatures)
    for signature in signatures:
        family = signature.model.root.family
        if families[family] > 1:
            message = f"the family {family} has more than one file"
            yield signature.report(
                ContentRule.REFERENCE_NAME, ("family",), message
            )


def _check_privacy_rules(content: ContentSet) -> Iterator[ContentIssue]:
    """Compare the catalogue with the identifiers of the adapters."""
    rule = ContentRule.REFERENCE_PRIVACY
    adapters = content.list_files(ProtocolAdapter)
    for file in content.list_files(PrivacyRules):
        known = file.model.identifiers.list_names()
        used: set[str] = set()
        for adapter in adapters:
            names = adapter.model.list_identifier_names()
            used.update(names)
            for name in names:
                if name not in known:
                    message = (
                        f"{file.path.name} does not say if {name} is masked"
                    )
                    yield adapter.report(rule, ("ids", name), message)
        for name in known:
            if name not in used:
                message = f"no adapter declares {name}"
                yield file.report(rule, ("identifiers",), message)


def _check_lifelines_file(content: ContentSet) -> Iterator[ContentIssue]:
    rule = ContentRule.REFERENCE_LIFELINE
    for file in content.list_files(LifelinesFile):
        for key, lifeline in file.model.lifelines.items():
            if lifeline.group not in file.model.groups:
                location = ("lifelines", key, "group")
                message = f"no group {lifeline.group}"
                yield file.report(rule, location, message)
        for key, role in file.model.roles.items():
            if role.base not in file.model.lifelines:
                message = f"no lifeline {role.base}"
                yield file.report(rule, ("roles", key, "base"), message)
            if key in file.model.lifelines:
                message = f"{key} is a role and a lifeline"
                yield file.report(rule, ("roles", key), message)
        types = {item.type for item in file.model.lifelines.values()}
        for name, passed in file.model.passes.items():
            for unknown in sorted(set(passed) - types):
                message = f"no lifeline has the type {unknown}"
                yield file.report(rule, ("passes", name), message)


def _check_screens(
    file: ContentFile[ScenarioVariant], content: ContentSet
) -> Iterator[ContentIssue]:
    rule = ContentRule.REFERENCE_LIFELINE
    vocabulary = content.get_model(LifelinesFile)
    known = (
        set()
        if vocabulary is None
        else vocabulary.lifelines.keys() | vocabulary.roles.keys()
    )
    screens = file.model.screens
    for key in _list_repeated(screen.key for screen in screens):
        message = f"two screens have the key {key}"
        yield file.report(ContentRule.REFERENCE_NAME, ("screens",), message)
    for number, screen in enumerate(screens):
        location = ("screens", number)
        lifelines = screen.list_lifeline_keys()
        for index, key in enumerate(lifelines):
            if key not in known:
                message = f"lifelines.yaml has no {key}"
                yield file.report(
                    rule, (*location, "lifelines", index), message
                )
        for key in _list_repeated(lifelines):
            message = f"the lifeline {key} occurs twice"
            yield file.report(rule, (*location, "lifelines"), message)
        for key in _list_repeated(step.id for step in screen.steps):
            message = f"two steps have the ID {key}"
            yield file.report(
                ContentRule.REFERENCE_NAME, (*location, "steps"), message
            )
    for placed in list_steps(file):
        screen = screens[int(placed.location[1])]
        for name, key in _list_step_lifelines(placed.step):
            if key not in screen.list_lifeline_keys():
                message = f"the screen has no lifeline {key}"
                yield placed.report(rule, name, message)


def _list_step_lifelines(step: Step) -> list[tuple[str, str]]:
    """Return the field and the key of each lifeline of a step."""
    match step:
        case MessageStep():
            ends = [("from", step.from_), ("to", step.to)]
            if step.through is not None:
                ends.append(("through", step.through))
            return ends
        case ActionStep() | TimerStep() | StateStep():
            return [("at", step.at)]
        case NoteStep():
            return [("over", key) for key in step.over]
        case TunnelStep():
            return [("between", key) for key in step.between]
        case _:
            assert_never(step)


def _list_repeated(keys: Iterable[str]) -> list[str]:
    return [key for key, count in Counter(keys).items() if count > 1]


def _check_message_references(
    file: ContentFile[ScenarioVariant], content: ContentSet
) -> Iterator[ContentIssue]:
    types = content.list_message_types()
    entries = content.map_spec_entries()
    vocabulary = content.get_model(LifelinesFile)
    for placed, step in list_message_steps(file):
        if step.match is not None:
            for name in step.match.list_message_types():
                if name not in types:
                    yield placed.report(
                        ContentRule.REFERENCE_MESSAGE_TYPE,
                        "match",
                        f"no protocol adapter gives the message type {name}",
                    )
            for key in _list_via(step.match):
                if vocabulary is None or key not in vocabulary.lifelines:
                    yield placed.report(
                        ContentRule.REFERENCE_LIFELINE,
                        "match",
                        f"lifelines.yaml has no {key}",
                    )
        yield from _check_spec(placed, step, entries)


def _list_via(match: StepMatch) -> list[str]:
    inner = [key for choice in match.any or () for key in _list_via(choice)]
    return [*(match.via or ()), *inner]


def _check_spec(
    placed: PlacedStep, step: MessageStep, entries: dict[str, SpecEntry]
) -> Iterator[ContentIssue]:
    rule = ContentRule.REFERENCE_SPEC
    if step.spec is None:
        if step.key_ies:
            yield placed.report(rule, "key_ies", "key_ies needs spec")
        return
    if step.spec not in entries:
        yield placed.report(rule, "spec", f"no Spec Entry {step.spec}")
        return
    names = entries[step.spec].list_ie_names()
    for item in step.key_ies:
        if item.ie not in names:
            message = f"the Spec Entry {step.spec} has no IE {item.ie}"
            yield placed.report(rule, "key_ies", message)


def _check_signature_key(
    file: ContentFile[ScenarioVariant], content: ContentSet
) -> Iterator[ContentIssue]:
    variant = file.model
    if variant.signature is None:
        if any(step.observable for _, step in list_message_steps(file)):
            yield file.report(
                ContentRule.REFERENCE_SIGNATURE,
                (),
                f"{variant.variant} has steps that a trace can show, "
                "so it needs a signature",
            )
        return
    if not any(
        item.variant == variant.variant and item.signature == variant.signature
        for signature in content.map_signatures().values()
        for item in signature.variants or ()
    ):
        message = (
            f"no signature file gives {variant.variant} "
            f"the signature {variant.signature}"
        )
        yield file.report(
            ContentRule.REFERENCE_SIGNATURE, ("signature",), message
        )


def _check_links(
    file: ContentFile[ScenarioVariant], content: ContentSet
) -> Iterator[ContentIssue]:
    variants = content.map_variants()
    rule = ContentRule.REFERENCE_COUNTERPART
    counterpart = file.model.counterpart
    generation = file.model.variant.split("/")[0]
    if counterpart is not None and counterpart not in variants:
        # D.6.1: each variant has its own pull request, so one of the two
        # files exists before the other.
        message = f"the variant {counterpart} has no file yet"
        yield file.report(rule, ("counterpart",), message, Severity.WARNING)
    if counterpart is not None and counterpart.startswith(f"{generation}/"):
        message = "the counterpart must be in the other generation"
        yield file.report(rule, ("counterpart",), message)
    for placed in list_steps(file):
        step = placed.step
        if step.counterpart is not None:
            yield from _check_step_link(
                placed, step.counterpart, "counterpart", rule, variants
            )
        if step.same_as is not None:
            yield from _check_step_link(
                placed,
                step.same_as,
                "same_as",
                ContentRule.REFERENCE_SAME_AS,
                variants,
            )


def _check_step_link(
    placed: PlacedStep,
    target: str,
    field: str,
    rule: ContentRule,
    variants: dict[str, ContentFile[ScenarioVariant]],
) -> Iterator[ContentIssue]:
    parts = target.split("/")
    if len(parts) != _STEP_ID_PARTS:
        message = f"{target} is not a step ID such as 4g/3a/main/s2"
        yield placed.report(rule, field, message)
        return
    variant = "/".join(parts[:2])
    if variant not in variants:
        message = f"the variant {variant} has no file yet"
        yield placed.report(rule, field, message, Severity.WARNING)
    elif target not in {item.step_id for item in list_steps(variants[variant])}:
        yield placed.report(rule, field, f"no step {target}")


def _check_signature_types(content: ContentSet) -> Iterator[ContentIssue]:
    types = content.list_message_types()
    families = content.map_signatures()
    for file in content.list_files(SignatureFile):
        signature = file.model.root
        for name in sorted(_list_signature_types(signature) - types):
            message = f"no protocol adapter gives the message type {name}"
            yield file.report(ContentRule.REFERENCE_MESSAGE_TYPE, (), message)
        if isinstance(signature, CompositeSignature):
            for index, item in enumerate(signature.sequence):
                if item.family not in families:
                    yield file.report(
                        ContentRule.REFERENCE_SIGNATURE,
                        ("sequence", index, "family"),
                        f"no signature file has the family {item.family}",
                    )
    for failures in content.list_files(FailureSignatureFile):
        for name in sorted(_list_failure_types(failures.model) - types):
            message = f"no protocol adapter gives the message type {name}"
            yield failures.report(
                ContentRule.REFERENCE_MESSAGE_TYPE, (), message
            )


def _list_signature_types(
    signature: SimpleSignature | CompositeSignature,
) -> set[str]:
    conditions: list[MessageCondition] = [
        *signature.expected,
        *signature.exclude,
    ]
    if isinstance(signature, SimpleSignature):
        choices: tuple[ConditionChoice, ...] = (signature.start, signature.end)
        conditions += signature.required
        conditions += [item for choice in choices for item in choice.any]
    names = {condition.msg_type for condition in conditions}
    for condition in conditions:
        for neighbour in (condition.without_prior, condition.without_next):
            if neighbour is not None and neighbour.msg_type is not None:
                names.add(neighbour.msg_type)
        names.update(condition.inside or ())
    tests = [
        test
        for variant in signature.variants or ()
        for test in variant.when or ()
    ]
    return names.union(*map(_list_test_types, tests))


def _list_test_types(test: VariantTest) -> set[str]:
    targets = (test.present, test.absent)
    names = {t.msg_type for t in targets if isinstance(t, PriorMessage)}
    return names.union(*map(_list_test_types, test.any or ()))


def _list_failure_types(file: FailureSignatureFile) -> set[str]:
    names: set[str] = set()
    for failure in file.failures:
        for item in failure.when.any:
            if isinstance(item, BadMessage):
                names.add(item.msg_type)
            else:
                names |= {item.request, item.response}
    return {name for name in names if not name.endswith(".*")}
