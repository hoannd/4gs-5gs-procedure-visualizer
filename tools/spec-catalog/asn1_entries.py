"""Spec Entries from the ASN.1 modules of 3GPP (SAD-PSIM-001, D.5.3).

A module has two forms of a message. S1AP and the protocols like it have a
list of IEs with codes. RRC has a tree of types. Both give the same entry.
"""

import re
from collections.abc import Mapping
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from multiprocessing import get_context
from typing import Any, Final, Literal

from asn1_modules import ASN1Modules, compile_modules, load_reference
from generation import Generation, compare_entries
from psim_core.model.errors import NotFoundError
from psim_core.model.spec_entry import (
    SpecEntry,
    SpecIE,
    SpecIEAttributes,
    SpecSource,
)
from psim_core.model.spec_generation import (
    ASN1Catalog,
    ASN1Document,
    SpecDifference,
)
from spec_store import SpecStore
from word_headings import ClauseIndex, read_clauses

TOOL_REV: Final = "asn1-1 pycrate-0.8.1"

# D.5.3: the levels below an IE. A deeper type has only its name.
_DEPTH: Final = 3
_CODE_TYPE: Final = "ProtocolIE-ID"
type Presence = Literal["M", "O", "C"]

_PRESENCE: Final[Mapping[str, Presence]] = {
    "mandatory": "M",
    "optional": "O",
    "conditional": "C",
}
_LISTS: Final = frozenset({"SEQUENCE OF", "SET OF"})
_GROUPS: Final = frozenset({"SEQUENCE", "SET", "CHOICE"})
# A place that a later release can use. It says nothing about the message.
_SPARE: Final = re.compile(r"spare[0-9]*")


class _EntryBuilder:
    """Make the entries of one document from its types."""

    def __init__(
        self, modules: ASN1Modules, document: ASN1Document, clauses: ClauseIndex
    ) -> None:
        self._document = document
        self._clauses = clauses
        self._types = modules.map_types(document.module)
        self._codes = (
            {}
            if document.codes is None
            else modules.map_codes(document.codes, _CODE_TYPE)
        )

    def build_ies(self, message: str) -> tuple[SpecIE, ...]:
        """Return the IEs of a message.

        Raises:
            NotFoundError: The module has no such message.
        """
        node = self._types.get(message)
        if node is None:
            raise NotFoundError(f"{self._document.module} has no {message}")
        ies: list[SpecIE] = []
        for part in node._cont.values():
            # The list of IEs is the message itself, not an IE of it.
            if _get_table(part) is not None:
                ies += self._build_table(part, _DEPTH)
            elif not _is_empty(part):
                ies.append(self._build_part(part, _DEPTH))
        return tuple(ies)

    def _build_table(self, node: Any, depth: int) -> list[SpecIE]:
        """Return the IEs that a list with codes can have.

        A field that is not a list has exactly one of its IEs.
        """
        rows = _get_table(node) or ()
        is_choice = node.TYPE not in _LISTS and len(rows) > 1
        condition = f"one IE of {node._name}" if is_choice else None
        result = []
        for row in rows:
            # An IE has &Value, and an extension has &Extension.
            value = row.get("Value", row.get("Extension"))
            name = self._codes.get(row["id"], str(row["id"]))
            attributes = {"ie_id": row["id"], "criticality": row["criticality"]}
            presence = "C" if is_choice else _PRESENCE[row["presence"]]
            result.append(
                self._build(
                    name,
                    value,
                    presence,
                    depth,
                    attributes=attributes,
                    condition=condition,
                )
            )
        return result

    def _build_part(
        self, node: Any, depth: int, choice: str | None = None
    ) -> SpecIE:
        """Return a part of a SEQUENCE, or of the CHOICE with this name."""
        presence: Presence = "M"
        if choice is not None:
            presence = "C"
        elif node._opt or node._def is not None:
            presence = "O"
        condition = None if choice is None else f"CHOICE in {choice}"
        return self._build(
            node._name,
            node,
            presence,
            depth,
            attributes={},
            condition=condition,
        )

    def _build(  # noqa: PLR0913
        self,
        name: str,
        node: Any,
        presence: Presence,
        depth: int,
        *,
        attributes: dict[str, Any],
        condition: str | None = None,
    ) -> SpecIE:
        kind = _get_type_name(node)
        content = getattr(node, "_const_cont", None)
        if content is not None:
            attributes = attributes | {"contains": _get_type_name(content)}
        elif kind in self._document.containers:
            protocol = self._document.containers[kind]
            attributes = attributes | {"contains": protocol}
        prefix = self._document.ie_clause
        named = self._clauses.find(name, prefix)
        typed = self._clauses.find(kind, prefix)
        has_codes = self._document.codes is not None
        clause = typed or named
        ie = SpecIE(
            id=name,
            # The parts of RRC have no title apart from their ASN.1 name.
            name=named.title if named and has_codes else name,
            presence=presence,
            type=kind,
            ref=None if clause is None else clause.number,
            condition=condition,
            children=self._build_children(content or node, depth, name),
        )
        if not attributes:
            return ie
        return ie.model_copy(update={"attrs": SpecIEAttributes(**attributes)})

    def _build_children(
        self, node: Any, depth: int, name: str
    ) -> tuple[SpecIE, ...]:
        if depth == 0:
            return ()
        if _get_table(node) is not None:
            return tuple(self._build_table(node, depth - 1))
        if node.TYPE in _LISTS:
            return self._build_item(node._cont, depth, name)
        if node.TYPE not in _GROUPS:
            return ()
        choice = None
        if node.TYPE == "CHOICE":
            kind = _get_type_name(node)
            choice = name if kind == "CHOICE" else kind
        return tuple(
            self._build_part(part, depth - 1, choice)
            for part in node._cont.values()
            if not _is_empty(part)
        )

    def _build_item(
        self, item: Any, depth: int, name: str
    ) -> tuple[SpecIE, ...]:
        """Return the item of a list. A list of simple values has none."""
        if item.TYPE not in _GROUPS | _LISTS:
            return ()
        kind = _get_type_name(item)
        if item._typeref is None:
            # The type of the item has no name, so its parts come directly.
            return self._build_children(item, depth, name)
        return (self._build(kind, item, "M", depth - 1, attributes={}),)


def _get_type_name(node: Any) -> str:
    reference = node._typeref
    if reference is None or not isinstance(reference.called[1], str):
        return str(node.TYPE)
    return str(reference.called[1])


def _get_table(node: Any) -> tuple[Mapping[str, Any], ...] | None:
    """Return the rows of a list with codes, or None for any other type.

    The fields of the list are `id`, `criticality` and a value. The table that
    limits `id` has the IEs.
    """
    if node.TYPE in _LISTS:
        node = node._cont
    if node.TYPE != "SEQUENCE" or "criticality" not in node._cont:
        return None
    table = getattr(node._cont["id"], "_const_tab", None)
    if table is None or table._val is None:
        return ()
    return (*table._val.root, *(table._val.ext or ()))


def _is_empty(node: Any) -> bool:
    """Tell if a part has no information: a spare place or no content."""
    if _SPARE.fullmatch(node._name):
        return True
    if (table := _get_table(node)) is not None:
        return not table
    return node.TYPE == "SEQUENCE" and not node._cont


def _build_entry(
    document: ASN1Document,
    message: str,
    ies: tuple[SpecIE, ...],
    clauses: ClauseIndex,
    store: SpecStore,
) -> SpecEntry:
    clause = clauses.find(message, document.message_clause)
    return SpecEntry(
        schema_version=1,
        # E-RABSetupRequest is ERABSetupRequest in table Z3-3.
        spec_key=f"{document.protocol}.{message.replace('-', '')}",
        protocol=document.protocol,
        name=message if clause is None else clause.title,
        release=store.release,
        direction=None if clause is None else clause.direction,
        source=SpecSource(
            doc=document.doc,
            version=store.get_source(document.file).version,
            clause=None if clause is None else clause.number,
            kind="asn1",
            file=document.file,
        ),
        ies=ies,
        generated=store.describe_generation(document.file, TOOL_REV),
    )


def generate_document(document: ASN1Document, store: SpecStore) -> Generation:
    """Return the entries of one document.

    Raises:
        PsimError: A file is absent, or it has no such message.
    """
    clauses = read_clauses(store.get_path(document.text))
    builder = _EntryBuilder(
        compile_modules(store.get_path(document.file)), document, clauses
    )
    second = _EntryBuilder(
        load_reference(document.reference), document, clauses
    )
    entries: list[SpecEntry] = []
    differences: list[SpecDifference] = []
    for message in document.messages:
        ies = builder.build_ies(message)
        entry = _build_entry(document, message, ies, clauses, store)
        entries.append(entry)
        try:
            reference = second.build_ies(message)
        except NotFoundError:
            reference = None
        differences += compare_entries(entry, reference)
    return Generation(tuple(entries), tuple(differences))


def generate(catalog: ASN1Catalog, store: SpecStore) -> Generation:
    """Return the entries of all documents.

    Raises:
        PsimError: A file is absent, or it has no such message.
    """
    # pycrate has global variables, so each document gets a new process.
    with ProcessPoolExecutor(
        mp_context=get_context("spawn"), max_tasks_per_child=1
    ) as pool:
        results = pool.map(generate_document, catalog.documents, repeat(store))
        return Generation.join(results)
