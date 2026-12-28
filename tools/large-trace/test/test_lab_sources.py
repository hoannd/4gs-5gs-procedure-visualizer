from identifier_forms import Form
from lab_sources import MAX_SESSIONS, SITE_COUNT, SOURCES


def test_given_all_sessions_when_rules_made_then_values_are_unique() -> None:
    values: dict[tuple[str, Form, str], set[str]] = {}
    for source in SOURCES:
        for session in range(MAX_SESSIONS):
            for form, old, new in source.list_subscriber_rules(session):
                assert len(new) == len(old)
                values.setdefault((source.name, form, old), set()).add(new)

    assert {len(found) for found in values.values()} == {MAX_SESSIONS}


def test_given_two_sources_when_rules_made_then_no_common_imsi() -> None:
    imsis = [
        {
            source.list_subscriber_rules(session)[0][2]
            for session in range(MAX_SESSIONS)
        }
        for source in SOURCES
    ]

    assert not imsis[0] & imsis[1]


def test_given_all_sites_when_rules_made_then_no_common_network() -> None:
    networks = [
        new
        for source in SOURCES
        for site in range(SITE_COUNT)
        for form, _, new in source.list_address_rules(site)
        if form is Form.BYTES
    ]

    assert len(networks) == len(set(networks))
