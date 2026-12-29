"""Spec Entries from the message content tables of NAS (D.5.2)."""

from typing import Final

from generation import Generation
from nas_reference import compare_message, load_reference
from nas_tables import NasMessage, read_nas_messages
from psim_core.model.spec_entry import SpecEntry, SpecSource
from psim_core.model.spec_generation import (
    Layer3Catalog,
    Layer3Document,
    TableMessage,
)
from spec_store import SpecStore
from word_tables import iterate_blocks

TOOL_REV: Final = "nas-tables-1"


def _build_entry(
    document: Layer3Document,
    item: TableMessage,
    message: NasMessage,
    store: SpecStore,
) -> SpecEntry:
    return SpecEntry(
        schema_version=1,
        spec_key=item.spec_key,
        protocol=document.protocol,
        name=message.title,
        release=store.release,
        direction=message.direction,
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


def generate_document(document: Layer3Document, store: SpecStore) -> Generation:
    """Return the entries of one document.

    Raises:
        PsimError: The file is absent, or a clause has no table.
    """
    messages = read_nas_messages(
        iterate_blocks(store.get_path(document.file)),
        [item.clause for item in document.messages],
    )
    entries = tuple(
        _build_entry(document, item, messages[item.clause], store)
        for item in document.messages
    )
    return Generation(
        entries,
        tuple(
            difference
            for entry, item in zip(entries, document.messages, strict=True)
            for difference in compare_message(
                entry, load_reference(item.reference)
            )
        ),
    )


def generate(catalog: Layer3Catalog, store: SpecStore) -> Generation:
    """Return the entries of all documents.

    Raises:
        PsimError: A file is absent, or a clause has no table.
    """
    return Generation.join(
        generate_document(document, store) for document in catalog.documents
    )
