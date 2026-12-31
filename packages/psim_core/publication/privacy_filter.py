"""The privacy filter: both layers, on all messages of one pack (C.9.4).

Layer one replaces what the catalogue names, and layer two looks for real
values that stayed. With a real value left, there is no result, so no pack
can be made from these messages.
"""

from collections.abc import Collection, Iterable, Iterator, Mapping
from dataclasses import dataclass
from typing import Final

from psim_core.model import MessageDetail, MessageKey
from psim_core.model.catalog import UEIdentifier
from psim_core.model.errors import InputDataError
from psim_core.model.privacy_rules import (
    PRIVACY_RULES_FILE,
    PrivacyRules,
    ValueKind,
)
from psim_core.model.vocabulary import PrivacyProfile
from psim_core.publication.leak_scanner import Leak, LeakScanner
from psim_core.publication.message_filter import MessageFilter
from psim_core.publication.real_values import RealValue, list_ue_values

_SHOWN_LEAKS: Final = 10


@dataclass(frozen=True, slots=True)
class TraceIdentifiers:
    """What S5 knows about the UEs of the trace."""

    # The UE of the pack.
    own: tuple[UEIdentifier, ...]
    # All other UEs. A frame can have a message of one of them.
    others: tuple[UEIdentifier, ...] = ()


@dataclass(frozen=True, slots=True)
class FilteredDetails:
    """Messages without a real value, and the scanner that says so.

    The caller scans the other texts of the pack with it, such as an
    annotation.
    """

    details: Mapping[MessageKey, MessageDetail]
    scanner: LeakScanner
    # The name that the pack shows for each name of a server.
    server_names: Mapping[str, str]


def filter_details(  # noqa: PLR0913 - the parts of one pack
    details: Mapping[MessageKey, MessageDetail],
    profile: PrivacyProfile,
    *,
    secret: bytes,
    rules: PrivacyRules,
    identifiers: TraceIdentifiers,
    server_names: Collection[str] = (),
) -> FilteredDetails:
    """Return the messages of a pack as this profile shows them.

    Args:
        details: All messages of the pack, with their real values.
        profile: A `raw` pack keeps the identifiers, so the scan looks only
            for the keys.
        secret: The secret of the trace.
        rules: The catalogue.
        identifiers: The real values that must not stay.
        server_names: Names of servers from the start of a TLS connection.

    Raises:
        InputDataError: A real value is in a place that the catalogue does
            not know, or two real values have one false value. The message
            has no value in it.
    """
    layer_one = MessageFilter(secret, rules, details.values())
    changed = {
        key: layer_one.apply(detail, profile) for key, detail in details.items()
    }
    names = {
        name: name
        if profile is PrivacyProfile.RAW
        else layer_one.change_server_name(name)
        for name in server_names
    }
    values = layer_one.list_real_values()
    if profile is PrivacyProfile.RAW:
        keys = (value for value in values if value.kind is ValueKind.KEY)
        scanner = LeakScanner(keys)
    else:
        times = [detail.frame.ts for detail in details.values()]
        scanner = LeakScanner(
            (
                *list_ue_values(identifiers.own, rules),
                *values,
                *_list_node_addresses(details.values()),
            ),
            list_ue_values(identifiers.others, rules),
            (min(times), max(times)) if times else None,
        )
    leaks = [leak for item in changed.values() for leak in scanner.scan(item)]
    if leaks:
        raise InputDataError(_describe(leaks))
    return FilteredDetails(changed, scanner, names)


def _list_node_addresses(
    details: Iterable[MessageDetail],
) -> Iterator[RealValue]:
    """Return both ends of each message, as S4 read them."""
    for detail in details:
        for end in (detail.summary.src, detail.summary.dst):
            if end is not None:
                # The port is after the last colon.
                address = end.rpartition(":")[0].strip("[]")
                yield RealValue(ValueKind.NODE_ADDRESS, address)


def _describe(leaks: Iterable[Leak]) -> str:
    """Say what a person must add to the catalogue, without the values."""
    places: dict[tuple[str | None, ValueKind], Leak] = {}
    for leak in leaks:
        places.setdefault((leak.field, leak.kind), leak)
    texts = [
        f"{leak.field or 'no field'} ({leak.kind}, message {leak.key}, "
        f"{leak.place})"
        for leak in places.values()
    ]
    rest = len(texts) - _SHOWN_LEAKS
    more = f", and {rest} more" if rest > 0 else ""
    return (
        "the pack still has real values, so it is not made; add these places "
        f"to {PRIVACY_RULES_FILE}: {', '.join(texts[:_SHOWN_LEAKS])}{more}"
    )
