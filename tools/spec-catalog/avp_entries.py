"""Spec Entries from the command definitions of Diameter (D.5.5)."""

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Final

from avp_reference import ReferenceAVP, load_reference
from avp_tables import AVPDefinitions, Definition, Part
from generation import Generation
from psim_core.model.spec_entry import (
    SpecEntry,
    SpecIE,
    SpecIEAttributes,
    SpecSource,
)
from psim_core.model.spec_generation import (
    AVPCatalog,
    AVPDocument,
    DifferenceKind,
    SpecDifference,
)
from spec_store import SpecStore
from word_tables import iterate_blocks

TOOL_REV: Final = "avp-tables-1"

# The levels below an AVP of the command, as for ASN.1 (D.5.3).
_DEPTH: Final = 3


@dataclass(frozen=True, slots=True)
class AVPBuilder:
    """Make the IEs of a command from the definitions of some documents.

    The first document is that of the command. Only its clauses are in `ref`.
    """

    documents: Sequence[AVPDefinitions]
    vendor_id: int
    value_types: Mapping[str, str]
    reference: Mapping[str, ReferenceAVP]

    def build_ies(
        self, definition: Definition, depth: int
    ) -> tuple[SpecIE, ...]:
        """Return one IE for each AVP of a definition."""
        ies: list[SpecIE] = []
        for part in definition.parts:
            ie = self._build(part, depth)
            count = sum(other.name == ie.name for other in ies)
            if count:
                ie = ie.model_copy(update={"id": f"{ie.id}-{count + 1}"})
            ies.append(ie)
        return tuple(ies)

    def _build(self, part: Part, depth: int) -> SpecIE:
        attributes: dict[str, Any] = {}
        value_type = None
        clause = None
        for document in self.documents:
            if kind := document.types.get(part.name):
                attributes = {
                    "avp_code": kind.code,
                    "vendor_id": self.vendor_id,
                }
                value_type = self.value_types.get(
                    kind.value_type, kind.value_type
                )
                if document is self.documents[0]:
                    clause = kind.clause
                break
        else:
            # The document says only where the AVP comes from.
            if avp := self.reference.get(part.name.lower()):
                attributes = {"avp_code": avp.code}
                if avp.vendor_id is not None:
                    attributes["vendor_id"] = avp.vendor_id
                value_type = avp.value_type
        if part.repeat is not None:
            attributes["repeat"] = part.repeat
        group = next(
            (
                document.groups[part.name]
                for document in self.documents
                if part.name in document.groups
            ),
            None,
        )
        ie = SpecIE(
            id=part.name,
            name=part.name,
            presence="M" if part.is_mandatory else "O",
            type=value_type,
            ref=clause,
            children=(
                self.build_ies(group, depth - 1) if group and depth else ()
            ),
        )
        if not attributes:
            return ie
        return ie.model_copy(update={"attrs": SpecIEAttributes(**attributes)})


def compare_avps(
    key: str,
    ies: tuple[SpecIE, ...],
    reference: Mapping[str, ReferenceAVP],
    path: str = "",
) -> Iterator[SpecDifference]:
    """Return the AVPs whose code or type is not that of pycrate."""
    for ie in ies:
        place = f"{path}/{ie.id}".removeprefix("/")
        other = reference.get(ie.name.lower())
        code = ie.attrs.model_dump().get("avp_code") if ie.attrs else None
        if other is None and code is not None:
            yield SpecDifference(
                spec_key=key, ie=place, kind=DifferenceKind.ADDED
            )
        elif other is not None and code != other.code:
            yield SpecDifference(
                spec_key=key,
                ie=place,
                kind=DifferenceKind.CODE,
                spec=str(code),
                reference=str(other.code),
            )
        elif other is not None and ie.type != other.value_type:
            yield SpecDifference(
                spec_key=key,
                ie=place,
                kind=DifferenceKind.TYPE,
                spec=ie.type,
                reference=other.value_type,
            )
        yield from compare_avps(key, ie.children, reference, place)


def generate_document(document: AVPDocument, store: SpecStore) -> Generation:
    """Return the entries of one document.

    Raises:
        PsimError: A file is absent, or a clause has no command.
    """
    documents = [
        AVPDefinitions.read(iterate_blocks(store.get_path(file)))
        for file in (document.file, *document.more)
    ]
    reference = load_reference()
    builder = AVPBuilder(
        documents, document.vendor_id, document.value_types, reference
    )
    entries: list[SpecEntry] = []
    differences: list[SpecDifference] = []
    for item in document.messages:
        command = documents[0].get_command(item.clause)
        entry = SpecEntry(
            schema_version=1,
            spec_key=item.spec_key,
            protocol=document.protocol,
            name=command.title.removesuffix(" Command"),
            release=store.release,
            source=SpecSource(
                doc=document.doc,
                version=store.get_source(document.file).version,
                clause=item.clause,
                kind="ie_table",
                file=document.file,
            ),
            ies=builder.build_ies(command, _DEPTH),
            generated=store.describe_generation(document.file, TOOL_REV),
        )
        entries.append(entry)
        differences += compare_avps(entry.spec_key, entry.ies, reference)
    return Generation(tuple(entries), tuple(differences))


def generate(catalog: AVPCatalog, store: SpecStore) -> Generation:
    """Return the entries of all documents.

    Raises:
        PsimError: A file is absent, or a clause has no command.
    """
    return Generation.join(
        generate_document(document, store) for document in catalog.documents
    )
