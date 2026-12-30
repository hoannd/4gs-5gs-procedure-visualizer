"""Spec Entries from the tables of GTPv2-C and PFCP (D.5.5)."""

from typing import Final

from generation import Generation
from psim_core.model.spec_entry import SpecEntry, SpecSource
from psim_core.model.spec_generation import (
    SpecDifference,
    TLVCatalog,
    TLVDocument,
)
from spec_store import SpecStore
from tlv_reference import compare_message, load_reference
from tlv_tables import IETypes, TlvDocument, find_table
from word_tables import iterate_blocks

TOOL_REV: Final = "tlv-tables-1"


def generate_document(document: TLVDocument, store: SpecStore) -> Generation:
    """Return the entries of one document.

    Raises:
        PsimError: The file is absent, or a clause has no table.
    """
    blocks = list(iterate_blocks(store.get_path(document.file)))
    types = IETypes(find_table(blocks, document.type_clause), document.aliases)
    tables = TlvDocument(blocks, types)
    entries: list[SpecEntry] = []
    differences: list[SpecDifference] = []
    for item in document.messages:
        message = tables.read_message(item.clause, item.aliases)
        entry = SpecEntry(
            schema_version=1,
            spec_key=item.spec_key,
            protocol=document.protocol,
            name=message.title,
            release=store.release,
            source=SpecSource(
                doc=document.doc,
                version=store.get_source(document.file).version,
                clause=item.clause,
                kind="ie_table",
                file=document.file,
            ),
            ies=message.ies,
            generated=store.describe_generation(document.file, TOOL_REV),
        )
        entries.append(entry)
        differences += compare_message(entry, load_reference(item.reference))
    return Generation(tuple(entries), tuple(differences))


def generate(catalog: TLVCatalog, store: SpecStore) -> Generation:
    """Return the entries of all documents.

    Raises:
        PsimError: A file is absent, or a clause has no table.
    """
    return Generation.join(
        generate_document(document, store) for document in catalog.documents
    )
