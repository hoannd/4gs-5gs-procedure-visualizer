"""Compare the content with the Wireshark of the image."""

from collections import defaultdict
from dataclasses import replace
from pathlib import Path

import pytest

from psim_adapters.pipeline_factory import read_decoding_setup
from psim_adapters.wireshark.decoding_setup import DecodingSetup
from psim_adapters.wireshark.programs import (
    open_program,
    read_wireshark_version,
)
from psim_core.model import DecodeManifest
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.test.pipeline_samples import INPUTS

pytestmark = pytest.mark.integration

SETUP = read_decoding_setup(Path(__file__).resolve().parents[4] / "content")
VALUE_LINE = "V"


@pytest.fixture(scope="module")
def value_names() -> dict[str, dict[str, str]]:
    fields = {
        name
        for adapter in SETUP.rules.adapters
        for name in adapter.list_fields()
    }
    names: dict[str, dict[str, str]] = defaultdict(dict)
    with open_program(["tshark", "-G", "values"]) as lines:
        for line in lines:
            # A name can have a line break, so a line can be only its rest.
            columns = line.rstrip("\n").split("\t")
            if columns[0] == VALUE_LINE and columns[1] in fields:
                _, field, value, name = columns
                names[field][str(int(value, 0))] = name
    return names


def test_given_content_when_checked_then_wireshark_knows_it() -> None:
    SETUP.check()


def test_given_field_that_wireshark_lacks_when_checked_then_named() -> None:
    adapter = SETUP.rules.adapters[0]
    wrong = adapter.model_copy(update={"txn": ("no.such_field",)})
    setup = replace(SETUP, rules=replace(SETUP.rules, adapters=(wrong,)))

    with pytest.raises(InputDataError, match=r"no\.such_field"):
        setup.check()


def test_given_wrong_preference_when_checked_then_named() -> None:
    files = {
        name: data.replace(b"nas-5gs.null_decipher", b"nas-5gs.no_such_name")
        for name, data in SETUP.profile.files.items()
    }
    setup = DecodingSetup(SETUP.rules, replace(SETUP.profile, files=files))

    with pytest.raises(InputDataError, match=r"nas-5gs\.no_such_name"):
        setup.check()


def test_given_names_of_causes_when_compared_then_as_in_wireshark(
    value_names: dict[str, dict[str, str]],
) -> None:
    count = 0
    for adapter in SETUP.rules.adapters:
        names = (adapter.cause and adapter.cause.names) or {}
        for field, values in names.items():
            assert values == value_names[field], field
            count += len(values)

    assert count > 100


def test_given_message_codes_when_compared_then_wireshark_has_them(
    value_names: dict[str, dict[str, str]],
) -> None:
    unknown = []
    for adapter in SETUP.rules.adapters:
        for code in adapter.message.types or {}:
            values = code.split(",")
            # The last of several values is the kind of PDU, and the one before
            # it is the code. Any of the key fields can have the list.
            unknown += [
                f"{adapter.adapter} {code}"
                for value in values[-2:-1] or values
                if not any(
                    value in value_names.get(field, {})
                    for field in adapter.message.key
                )
            ]

    assert unknown == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"adapter_rev": "0" * 12}, "other adapters"),
        ({"version": "0.0.1"}, r"for Wireshark 0\.0\.1"),
    ],
)
def test_given_manifest_of_other_versions_when_used_then_refused(
    change: dict[str, str], message: str
) -> None:
    version = change.get("version", read_wireshark_version())
    tools = INPUTS.tools.model_copy(
        update={
            "wireshark": INPUTS.tools.wireshark.model_copy(
                update={"version": version}
            )
        }
    )
    manifest = DecodeManifest.from_inputs(
        INPUTS.model_copy(
            update={
                "tools": tools,
                "adapter_rev": change.get(
                    "adapter_rev", SETUP.rules.adapter_rev
                ),
            }
        )
    )

    with pytest.raises(ConflictError, match=message):
        SETUP.build_profile(manifest)
