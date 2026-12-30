"""A small privacy catalogue for the tests."""

from psim_core.model.privacy_rules import PrivacyRules

PRIVACY_DOCUMENT = {
    "schema_version": 1,
    "false_addresses": {
        "ue": {"ipv4": "248.0.0.0/5", "ipv6": "2001:db8::/32"},
        "node": {"ipv4": "240.0.0.0/5", "ipv6": "3fff::/20"},
    },
    "short_country_codes": ["1", "84"],
    "networks": [{"country": "proto.mcc", "network": "proto.mnc"}],
    "fields": {"subscriber": ["proto.imsi"], "key": ["proto.key"]},
    "choices": [
        {
            "field": "proto.data",
            "by": "proto.type",
            "kinds": {"1": "subscriber"},
        }
    ],
    "members": {
        "ue_address": ["address"],
        "node_address": ["ends/address"],
    },
    "identifiers": {
        "masked": {"subscriber": ["imsi"]},
        "by_role": {"owner": {"person": "subscriber"}},
        "kept": ["teid"],
    },
}
PRIVACY_RULES = PrivacyRules.from_document(PRIVACY_DOCUMENT)
