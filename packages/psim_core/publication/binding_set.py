"""The bindings that a person reviews, with the data around them."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Final

from psim_core.model import (
    Binding,
    DecodeManifest,
    MessageDetail,
    MessageKey,
)
from psim_core.model.artifact_paths import get_message_detail_path
from psim_core.model.catalog import CatalogedPack, ProcedureInstance
from psim_core.model.errors import NotFoundError, StateError
from psim_core.model.evidence_pack import ROLE_CONFLICT
from psim_core.model.identifiers import parse_message_key
from psim_core.model.review import BindingReview
from psim_core.model.scenario import BuiltVariant, MessageStep
from psim_core.model.vocabulary import BindingMethod
from psim_core.ports.for_retrieving_content import ForRetrievingContent
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)

_SCENARIO: Final = PurePosixPath("scenario")
# The reviewer confirms each binding with one of these (table C8-2).
_WEAK_METHODS: Final = frozenset(
    {
        BindingMethod.TYPED_FIRST,
        BindingMethod.TYPED_WEAK,
        BindingMethod.POSITIONAL,
        BindingMethod.WINDOW,
        BindingMethod.MANUAL,
    }
)


@dataclass(frozen=True, slots=True)
class BindingSet:
    """All bindings of an instance to one build of the content."""

    instance: ProcedureInstance
    content_rev: str
    # In the order of the steps of the variant.
    bindings: Sequence[Binding]
    steps: Mapping[str, MessageStep]
    details: Mapping[MessageKey, MessageDetail]
    # The name that the pack shows for each server of a TLS connection.
    server_names: Mapping[str, str] = field(default_factory=dict)

    def find_steps_to_confirm(self) -> dict[str, str]:
        """Return why the reviewer must look at a step, by its ID."""
        return find_steps_to_confirm(self.bindings)

    def list_server_names(self) -> frozenset[str]:
        """Return the names of servers in the TLS connections."""
        return frozenset(
            connection.server_name
            for binding in self.bindings
            for connection in binding.hidden_connections
            if connection.server_name is not None
        )

    def find_roles(self) -> dict[str, str]:
        """Return the node of the trace for each lifeline (Z.2.4)."""
        roles: dict[str, str] = {}
        for binding in self.bindings:
            step = self.steps[binding.step_id]
            if not binding.message_keys or (step.match and step.match.via):
                continue
            summary = self.details[binding.message_keys[0]].summary
            for lifeline, node in (
                (step.from_, summary.src_node),
                (step.to, summary.dst_node),
            ):
                if node is not None:
                    roles.setdefault(lifeline, node)
        return dict(sorted(roles.items()))


class BindingSetReader:
    """Read a binding set, and refuse one that is not complete."""

    def __init__(
        self,
        content: ForRetrievingContent,
        entries: ForStoringCatalogEntries,
        artifacts: ForStoringArtifacts,
    ) -> None:
        """Take the stores that S7 and S8 wrote to."""
        self._content = content
        self._entries = entries
        self._artifacts = artifacts

    def read(
        self, manifest: DecodeManifest, instance_id: str, content_rev: str
    ) -> BindingSet:
        """Return the bindings, their steps and their messages.

        Raises:
            NotFoundError: The instance or the build does not exist.
            StateError: S7 or S8 did not run.
        """
        instance = self._entries.retrieve_instance(instance_id)
        variant = BuiltVariant.from_json(
            self._content.retrieve(
                content_rev, _SCENARIO / f"{instance.variant_key}.json"
            )
        )
        steps = _map_steps(variant)
        known = {
            item.step_id: item
            for item in self._entries.retrieve_bindings(
                instance_id, content_rev
            )
        }
        if known.keys() != steps.keys():
            raise StateError(
                f"{instance_id} is not bound to {content_rev}, run `psim bind`"
            )
        bindings = [known[step_id] for step_id in steps]
        return BindingSet(
            instance=instance,
            content_rev=content_rev,
            bindings=bindings,
            steps=steps,
            details=self._read_details(manifest, bindings),
        )

    def _read_details(
        self, manifest: DecodeManifest, bindings: Sequence[Binding]
    ) -> dict[MessageKey, MessageDetail]:
        details: dict[MessageKey, MessageDetail] = {}
        waiting = [key for item in bindings for key in item.message_keys]
        while waiting:
            key = waiting.pop()
            if key in details:
                continue
            path = get_message_detail_path(
                manifest.inputs.trace_id, manifest.manifest_id, key
            )
            try:
                data = self._artifacts.retrieve(path)
            except NotFoundError:
                raise StateError(
                    f"message {key} has no detail, run `psim detail`"
                ) from None
            details[key] = MessageDetail.from_json(data)
            parent = details[key].parent
            if parent is not None:
                waiting.append(parent)
        return {
            key: details[key] for key in sorted(details, key=parse_message_key)
        }


def find_steps_to_confirm(bindings: Iterable[Binding]) -> dict[str, str]:
    """Return why the reviewer must look at a step, by its ID.

    These are the steps with a weak binding or a conflict of roles.
    """
    steps: dict[str, str] = {}
    for item in bindings:
        if item.reason is not None and item.reason.startswith(ROLE_CONFLICT):
            steps[item.step_id] = item.reason
        elif item.method in _WEAK_METHODS:
            steps[item.step_id] = item.method
    return steps


def find_review(
    entries: ForStoringCatalogEntries, instance_id: str, content_rev: str
) -> BindingReview | None:
    """Return the review of a binding set, or None before the first one."""
    try:
        return entries.retrieve_review(instance_id, content_rev)
    except NotFoundError:
        return None


def find_newest_pack(
    packs: Sequence[CatalogedPack], instance_id: str, content_rev: str
) -> CatalogedPack | None:
    """Return the last pack that was made of a binding set.

    Args:
        packs: Packs of the trace in the order of their numbers.
        instance_id: The instance of the set.
        content_rev: The build of the content of the set.
    """
    return next(
        (
            pack
            for pack in reversed(packs)
            if (pack.instance_id, pack.content_rev)
            == (instance_id, content_rev)
        ),
        None,
    )


def _map_steps(variant: BuiltVariant) -> dict[str, MessageStep]:
    return {
        f"{variant.variant}/{screen.key}/{step.id}": step
        for screen in variant.screens
        for step in screen.steps
        if isinstance(step, MessageStep)
    }
