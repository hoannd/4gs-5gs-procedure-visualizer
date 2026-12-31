"""All content files as objects of the model, and the way to load them."""

import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final, cast

from pydantic import BaseModel, ValidationError

from psim_core.authoring.content_issue import (
    ContentIssue,
    ContentRule,
    Severity,
)
from psim_core.authoring.ports.for_retrieving_content_sources import (
    ForRetrievingContentSources,
)
from psim_core.authoring.source_document import (
    ContentSyntaxError,
    Location,
    SourceDocument,
)
from psim_core.authoring.spec_overrides import apply_override
from psim_core.model.content_files import (
    InterfaceRules,
    LifelinesFile,
    PackManifest,
    StatesFile,
    StoryFile,
    TopologyFile,
    VerificationFile,
)
from psim_core.model.dissection_rules import (
    DISSECTION_RULES_FILE,
    DissectionRules,
)
from psim_core.model.frame_lists import FRAME_LISTS_FILE, FrameLists
from psim_core.model.link_rules import LinkRules
from psim_core.model.node_type_rules import (
    NODE_TYPE_RULES_FILE,
    NodeTypeRules,
)
from psim_core.model.privacy_rules import PRIVACY_RULES_FILE, PrivacyRules
from psim_core.model.probe_rules import PROBE_RULES_FILE, ProbeRules
from psim_core.model.protocol_adapter import ProtocolAdapter
from psim_core.model.scenario import MessageStep, ScenarioVariant, Step
from psim_core.model.signature import (
    CompositeSignature,
    FailureSignatureFile,
    SignatureFile,
    SimpleSignature,
)
from psim_core.model.spec_entry import SpecEntry
from psim_core.model.spec_generation import (
    ASN1Catalog,
    AVPCatalog,
    Layer3Catalog,
    OpenAPICatalog,
    SpecDifferences,
    TLVCatalog,
)
from psim_core.model.spec_match_rules import (
    SPEC_MATCH_RULES_FILE,
    SpecMatchRules,
)
from psim_core.model.spec_override import SpecOverride
from psim_core.model.spec_sources import SpecSources

_PACK: Final = "scenario-packs/core"
_GENERATED: Final = "spec-catalog/generated"

# The first pattern that fits decides which contract the file has.
_CONTRACTS: Final[tuple[tuple[str, type[BaseModel]], ...]] = (
    (f"{_PACK}/pack.yaml", PackManifest),
    (f"{_PACK}/lifelines.yaml", LifelinesFile),
    (f"{_PACK}/story/story.yaml", StoryFile),
    (f"{_PACK}/story/states.yaml", StatesFile),
    (f"{_PACK}/story/topology-[45]g.yaml", TopologyFile),
    (f"{_PACK}/[45]g/case-*/verification.yaml", VerificationFile),
    (f"{_PACK}/[45]g/case-*/*.yaml", ScenarioVariant),
    ("signatures/**/*.failures.yaml", FailureSignatureFile),
    ("signatures/**/*.yaml", SignatureFile),
    ("adapters/interfaces.yaml", InterfaceRules),
    (PROBE_RULES_FILE, ProbeRules),
    (DISSECTION_RULES_FILE, DissectionRules),
    (FRAME_LISTS_FILE, FrameLists),
    (PRIVACY_RULES_FILE, PrivacyRules),
    (NODE_TYPE_RULES_FILE, NodeTypeRules),
    ("adapters/correlation/*.yaml", LinkRules),
    ("adapters/*.yaml", ProtocolAdapter),
    ("spec-catalog/sources.yaml", SpecSources),
    (SPEC_MATCH_RULES_FILE, SpecMatchRules),
    ("spec-catalog/entries/*.yaml", SpecEntry),
    (f"{_GENERATED}/*.yaml", SpecEntry),
    ("spec-catalog/overrides/*.yaml", SpecOverride),
    ("spec-catalog/generators/asn1.yaml", ASN1Catalog),
    ("spec-catalog/generators/layer3.yaml", Layer3Catalog),
    ("spec-catalog/generators/tlv.yaml", TLVCatalog),
    ("spec-catalog/generators/avp.yaml", AVPCatalog),
    ("spec-catalog/generators/openapi.yaml", OpenAPICatalog),
    ("spec-catalog/differences/*.yaml", SpecDifferences),
)


@dataclass(frozen=True, slots=True)
class ContentFile[M: BaseModel]:
    """One file with its object."""

    document: SourceDocument
    model: M

    @property
    def path(self) -> PurePosixPath:
        """Return the path in the content directory."""
        return self.document.path

    def report(
        self,
        rule: ContentRule,
        location: Location,
        message: str,
        severity: Severity = Severity.ERROR,
    ) -> ContentIssue:
        """Return a finding at the line of a value of this file."""
        line = self.document.find_line(location)
        return ContentIssue(self.path, line, rule, message, severity)


@dataclass(frozen=True, slots=True)
class PlacedStep:
    """One step, and where it is."""

    file: ContentFile[ScenarioVariant]
    screen_key: str
    location: Location
    step: Step

    @property
    def step_id(self) -> str:
        """Return the full ID, such as `4g/3a/main/s2`."""
        return f"{self.file.model.variant}/{self.screen_key}/{self.step.id}"

    def report(
        self,
        rule: ContentRule,
        field: str,
        message: str,
        severity: Severity = Severity.ERROR,
    ) -> ContentIssue:
        """Return a finding at a field of this step."""
        return self.file.report(
            rule,
            (*self.location, field),
            f"step {self.step.id}: {message}",
            severity,
        )


def list_steps(file: ContentFile[ScenarioVariant]) -> Iterator[PlacedStep]:
    """Return the steps of all screens, in the order of the drawing."""
    for number, screen in enumerate(file.model.screens):
        for index, step in enumerate(screen.steps):
            location = ("screens", number, "steps", index)
            yield PlacedStep(file, screen.key, location, step)


def list_message_steps(
    file: ContentFile[ScenarioVariant],
) -> Iterator[tuple[PlacedStep, MessageStep]]:
    """Return the steps of kind `message`."""
    for placed in list_steps(file):
        if isinstance(placed.step, MessageStep):
            yield placed, placed.step


class ContentSet:
    """All files that have a valid form."""

    def __init__(self, files: list[ContentFile[BaseModel]]) -> None:
        """Take the files in the order of their paths."""
        self._files = files

    def list_files[M: BaseModel](self, model: type[M]) -> list[ContentFile[M]]:
        """Return the files that have this contract."""
        return [
            cast("ContentFile[M]", file)
            for file in self._files
            if isinstance(file.model, model)
        ]

    def get_model[M: BaseModel](self, model: type[M]) -> M | None:
        """Return the object of a file that exists once, if it exists."""
        return next((file.model for file in self.list_files(model)), None)

    def map_variants(self) -> dict[str, ContentFile[ScenarioVariant]]:
        """Return the file of each variant."""
        files = self.list_files(ScenarioVariant)
        return {file.model.variant: file for file in files}

    def map_spec_entries(self) -> dict[str, SpecEntry]:
        """Return the complete Spec Entry of each key.

        A generated entry has the additions of its override. An entry that a
        person wrote is for a message without a generator.
        """
        written, generated = self.split_spec_entries()
        overrides = {
            file.model.spec_key: file.model
            for file in self.list_files(SpecOverride)
        }
        entries = {file.model.spec_key: file.model for file in generated}
        for key in entries.keys() & overrides.keys():
            entries[key], _ = apply_override(entries[key], overrides[key])
        return entries | {file.model.spec_key: file.model for file in written}

    def split_spec_entries(
        self,
    ) -> tuple[list[ContentFile[SpecEntry]], list[ContentFile[SpecEntry]]]:
        """Return the entries that a person wrote, and the generated ones."""
        files = self.list_files(SpecEntry)
        generated = [
            file for file in files if file.path.full_match(f"{_GENERATED}/*")
        ]
        return [file for file in files if file not in generated], generated

    def map_signatures(
        self,
    ) -> dict[str, SimpleSignature | CompositeSignature]:
        """Return the signature of each family."""
        files = self.list_files(SignatureFile)
        return {file.model.root.family: file.model.root for file in files}

    def list_message_types(self) -> set[str]:
        """Return the standard names that the protocol adapters give."""
        names = set()
        for file in self.list_files(ProtocolAdapter):
            adapter = file.model
            message = adapter.message
            names |= {item.type for item in (message.types or {}).values()}
            names |= {rule.set.type for rule in message.rules}
            # C.5.3: the answer has the name of the operation and a suffix.
            notifications = message.notifications
            for operation in (
                *(line.operation for line in message.operations or ()),
                *(
                    rule.operation
                    for rule in (notifications.types if notifications else ())
                ),
            ):
                name = f"{adapter.adapter}.{operation}"
                names |= {name, f"{name}.response"}
        return names


def load_content(
    sources: ForRetrievingContentSources,
) -> tuple[ContentSet, list[ContentIssue]]:
    """Read all files and check their form, the first layer of D1-8."""
    files: list[ContentFile[BaseModel]] = []
    issues: list[ContentIssue] = []
    for path in sources.list_paths():
        contract = _find_contract(path)
        if contract is None:
            issues.append(
                ContentIssue(
                    path,
                    1,
                    ContentRule.SCHEMA_UNKNOWN_FILE,
                    "no contract covers a file with this path",
                    Severity.WARNING,
                )
            )
            continue
        try:
            document = sources.retrieve(path)
        except ContentSyntaxError as err:
            rule = ContentRule.SCHEMA_SYNTAX
            issues.append(ContentIssue(path, err.line, rule, str(err)))
            continue
        try:
            model = contract.model_validate_json(json.dumps(document.value))
        except ValidationError as err:
            issues += _list_contract_issues(document, err)
        else:
            files.append(ContentFile(document, model))
    return ContentSet(files), issues


def _find_contract(path: PurePosixPath) -> type[BaseModel] | None:
    return next(
        (model for pattern, model in _CONTRACTS if path.full_match(pattern)),
        None,
    )


def _list_contract_issues(
    document: SourceDocument, err: ValidationError
) -> Iterator[ContentIssue]:
    errors = err.errors(include_url=False, include_input=False)
    places = [error["loc"] for error in errors]
    for error in errors:
        location = error["loc"]
        # A list whose items all have faults is not an empty list.
        if error["type"] == "too_short" and any(
            len(place) > len(location) and place[: len(location)] == location
            for place in places
        ):
            continue
        name = ".".join(map(str, location)) or "file"
        yield ContentIssue(
            document.path,
            document.find_line(location),
            ContentRule.SCHEMA_CONTRACT,
            f"{name}: {error['msg']}",
        )
