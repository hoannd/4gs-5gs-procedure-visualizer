from collections.abc import Mapping

import pytest

from psim_core.model import MessageDetail
from psim_core.model.catalog import UEIdentifier
from psim_core.model.errors import InputDataError
from psim_core.model.message_detail import DetailNode, FrameInfo
from psim_core.model.privacy_rules import ValueKind
from psim_core.model.vocabulary import PrivacyProfile
from psim_core.publication.privacy_filter import (
    FilteredDetails,
    TraceIdentifiers,
    filter_details,
)
from psim_core.publication.real_values import RealValue, list_ue_values
from psim_core.test.message_filter_samples import (
    FILTER_RULES,
    build_detail,
    build_node,
)

IMSI = "001010000000001"
OTHER_IMSI = "001010987654321"
KEY = bytes(range(16)).hex()


def _identify(kind: str, value: str) -> UEIdentifier:
    return UEIdentifier(
        kind=kind, value=value, valid_from=0, valid_to=0, evidence_key="7.0"
    )


OWN = (_identify("imsi", IMSI),)


def _filter(
    details: Mapping[str, MessageDetail],
    profile: PrivacyProfile = PrivacyProfile.PSEUDONYMIZED,
    identifiers: TraceIdentifiers | None = None,
) -> FilteredDetails:
    return filter_details(
        details,
        profile,
        secret=b"a" * 32,
        rules=FILTER_RULES,
        identifiers=identifiers or TraceIdentifiers(OWN),
    )


def _build(node: DetailNode, *blocks: bytes) -> dict[str, MessageDetail]:
    return {"7.0": build_detail([node], *blocks or (b"\1",))}


def test_given_known_field_when_filtered_then_messages_returned() -> None:
    node = build_node(f"IMSI: {IMSI}", "proto.imsi", (0, 0, 15))

    result = _filter(_build(node, IMSI.encode()))

    assert IMSI not in result.details["7.0"].tree[0].label
    # The caller looks at the other texts of the pack with the same values.
    assert result.scanner.scan_text(f"UE {IMSI} fails") == [
        ValueKind.SUBSCRIBER
    ]


def test_given_unknown_field_when_filtered_then_stops_without_value() -> None:
    node = build_node(f"New: {IMSI}", "proto.new")

    with pytest.raises(InputDataError) as caught:
        _filter(_build(node))

    message = str(caught.value)
    assert "proto.new (subscriber, message 7.0, label)" in message
    assert "adapters/privacy.yaml" in message
    assert IMSI not in message


def test_given_imsi_of_other_ue_when_filtered_then_stops() -> None:
    node = build_node(f"New: {OTHER_IMSI}", "proto.new")
    others = (_identify("imsi", OTHER_IMSI),)

    with pytest.raises(InputDataError, match=r"proto\.new"):
        _filter(_build(node), identifiers=TraceIdentifiers(OWN, others))


def test_given_address_of_the_frame_when_in_unknown_field_then_stops() -> None:
    # `build_detail` has this address at one end of the message.
    node = build_node("Peer is 10.0.0.2", "proto.new")

    with pytest.raises(InputDataError, match="node_address"):
        _filter(_build(node))


def test_given_many_places_when_stopped_then_message_is_short() -> None:
    nodes = [build_node(f"New: {IMSI}", f"proto.new{i}") for i in range(12)]

    with pytest.raises(InputDataError, match="and 2 more"):
        _filter({"7.0": build_detail(nodes, b"\1")})


def test_given_raw_profile_when_filtered_then_only_keys_count() -> None:
    known = build_node(f"Key: {KEY}", "proto.key", (0, 0, 16))
    detail = build_detail(
        [known, build_node(f"New: {IMSI}", "proto.new")], bytes.fromhex(KEY)
    )

    result = _filter({"7.0": detail}, PrivacyProfile.RAW)

    assert result.details["7.0"].tree[1].label == f"New: {IMSI}"
    assert result.details["7.0"].frame == detail.frame

    copy = build_node("Copy", "proto.new", (1, 0, 18))
    detail = build_detail(
        [known, copy], bytes.fromhex(KEY), bytes.fromhex(f"01{KEY}02")
    )
    with pytest.raises(InputDataError, match=r"proto\.new \(key"):
        _filter({"7.0": detail}, PrivacyProfile.RAW)


def test_given_two_messages_when_filtered_then_interval_stays() -> None:
    times = (1798536638_000000001, 1798536638_123456789)
    details = {
        f"{number}.0": build_detail([], b"\1").model_copy(
            update={
                "key": f"{number}.0",
                "frame": FrameInfo(number=number, ts=ts, len=1, cap_len=1),
            }
        )
        for number, ts in enumerate(times, 1)
    }

    result = _filter(details).details

    first, second = (result[key].frame.ts for key in details)
    assert second - first == times[1] - times[0]
    assert first != times[0]


def test_given_no_messages_when_filtered_then_empty() -> None:
    assert _filter({}).details == {}


@pytest.mark.parametrize(
    ("kind", "value", "expected"),
    [
        ("imsi", IMSI, (ValueKind.SUBSCRIBER, IMSI)),
        ("imsi", f"imsi-{IMSI}", (ValueKind.SUBSCRIBER, IMSI)),
        # The form of this text is not in the catalogue.
        ("imsi", f"supi:{IMSI}", (ValueKind.SUBSCRIBER, IMSI)),
        ("imsi", "guti-001010000000f", (ValueKind.TEMPORARY_ID, "15")),
        # Its role is lost, and the catalogue has one kind for all of them.
        ("owner", IMSI, (ValueKind.SUBSCRIBER, IMSI)),
    ],
)
def test_given_identifier_when_listed_then_value_in_common_form(
    kind: str, value: str, expected: tuple[ValueKind, str]
) -> None:
    values = list(list_ue_values([_identify(kind, value)], FILTER_RULES))

    assert values == [RealValue(*expected)]


def test_given_kept_identifier_when_listed_then_no_value() -> None:
    assert not list(list_ue_values([_identify("teid", "0x1")], FILTER_RULES))
