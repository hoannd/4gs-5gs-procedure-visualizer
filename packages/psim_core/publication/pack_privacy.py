"""The privacy filter at S9: what goes into a pack, and its other texts.

S9 has no way around this filter (ADR-PSIM-061). With the profile `raw`, only
the keys and the contents of a user go (ADR-PSIM-065).
"""

from collections.abc import Collection, Mapping, Sequence

from psim_core.model import MessageDetail, MessageKey
from psim_core.model.catalog import CatalogedPack, ProcedureInstance
from psim_core.model.errors import InputDataError
from psim_core.model.privacy_rules import PrivacyRules
from psim_core.model.vocabulary import PrivacyProfile
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.leak_scanner import LeakScanner
from psim_core.publication.ports.for_storing_pseudonym_secrets import (
    ForStoringPseudonymSecrets,
)
from psim_core.publication.privacy_filter import (
    FilteredDetails,
    TraceIdentifiers,
    filter_details,
)
from psim_core.publication.pseudonym_secrets import open_secret


class PackPrivacy:
    """Filter the messages of a pack with the secret of its trace."""

    def __init__(
        self,
        entries: ForStoringCatalogEntries,
        secrets: ForStoringPseudonymSecrets,
        rules: PrivacyRules,
    ) -> None:
        """Take the catalog, the store of the secrets and the catalogue."""
        self._entries = entries
        self._secrets = secrets
        self._rules = rules

    def filter_messages(  # noqa: PLR0913, PLR0917 - the parts of one pack
        self,
        trace_id: str,
        packs: Sequence[CatalogedPack],
        instance: ProcedureInstance,
        details: Mapping[MessageKey, MessageDetail],
        profile: PrivacyProfile,
        server_names: Collection[str] = (),
    ) -> FilteredDetails:
        """Return the messages as the profile shows them, and the scanner.

        Args:
            trace_id: The trace of the pack.
            packs: All packs of the trace, with each status.
            instance: The instance of the pack. Its UE is the own one.
            details: The messages of the pack with their real values.
            profile: `raw` keeps the identifiers.
            server_names: Names of servers in the bindings.

        Raises:
            InputDataError: The secret of the trace is lost, or a real value
                is in a place that the catalogue does not know.
        """
        return filter_details(
            details,
            profile,
            secret=open_secret(self._secrets, trace_id, packs),
            rules=self._rules,
            identifiers=self._read_identifiers(instance),
            server_names=server_names,
        )

    def _read_identifiers(
        self, instance: ProcedureInstance
    ) -> TraceIdentifiers:
        run = self._entries.retrieve_detection(instance.detection_rev)
        contexts = self._entries.retrieve_contexts(run.inputs.correlation_rev)
        return TraceIdentifiers(
            own=tuple(
                item
                for context in contexts
                if context.ue_id == instance.ue_id
                for item in context.identifiers
            ),
            others=tuple(
                item
                for context in contexts
                if context.ue_id != instance.ue_id
                for item in context.identifiers
            ),
        )


def check_texts(scanner: LeakScanner, texts: Mapping[str, str | None]) -> None:
    """Refuse a text of the pack that has a real value.

    Args:
        scanner: The scanner of the messages of this pack.
        texts: Each text by the place that a person can change.

    Raises:
        InputDataError: A text has a real value. The message says where, and
            not which value.
    """
    found = [
        f"{place} ({', '.join(kinds)})"
        for place, text in texts.items()
        if text is not None and (kinds := scanner.scan_text(text))
    ]
    if found:
        raise InputDataError(
            "these texts have real values of the trace, change them: "
            f"{'; '.join(found)}"
        )
