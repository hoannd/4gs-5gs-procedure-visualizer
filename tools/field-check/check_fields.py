#!/usr/bin/env python3
"""Compare the fields of tshark with the fields that the SAD uses.

Without a name, the tool checks everything that annex Z.1 and table C4-2 of
SAD-PSIM-001 say: field names and types, message codes, and default values of
preferences. With names, it shows only these protocols and fields.
"""

import argparse
import difflib
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Final

from catalogue import (
    Code,
    Field,
    Preference,
    list_codes,
    list_fields,
    list_preferences,
)
from wireshark_image import (
    FieldCheckError,
    Finding,
    WiresharkImage,
    write_report,
)

TOOL_NAME: Final = "check_fields.py"
ABSENT: Final = "absent"

_MAX_SIMILAR_NAMES = 3
_INTEGER = re.compile(r"-?\d+|0x[0-9a-fA-F]+")
_PREFERENCE_LINE = re.compile(r"^#?(?P<name>[\w.-]+): ?(?P<value>.*)$")


def parse_fields(output: str) -> dict[str, list[Field]]:
    """Read the output of `tshark -G fields`.

    One name can have more than one definition, so the value is a list.
    """
    fields: dict[str, list[Field]] = {}
    for line in output.splitlines():
        match line.split("\t"):
            case ["P", label, name, *_]:
                field = Field(name, "protocol", label)
            case ["F", label, name, kind, *_]:
                field = Field(name, kind.removeprefix("FT_"), label)
            case _:
                raise FieldCheckError(f"unknown field line {line!r}")
        fields.setdefault(field.name, []).append(field)
    return fields


def parse_values(output: str) -> dict[tuple[str, int], set[str]]:
    """Read the names of single integer values from `tshark -G values`."""
    values: dict[tuple[str, int], set[str]] = {}
    for line in output.splitlines():
        match line.split("\t"):
            case ["V", field, value, label] if _INTEGER.fullmatch(value):
                key = (field, int(value, 0))
                values.setdefault(key, set()).add(label)
            case _:
                pass  # A character, a range, or the names of a boolean.
    return values


def parse_preferences(output: str) -> dict[str, str]:
    """Read the values from `tshark -G defaultprefs`."""
    return {
        match["name"]: match["value"].strip()
        for line in output.splitlines()
        if (match := _PREFERENCE_LINE.match(line))
    }


def check_field(want: Field, fields: Mapping[str, Sequence[Field]]) -> Finding:
    """Compare the type and the label of one field.

    A lost field stops the check. Another type or label is a warning
    (SAD-PSIM-001, section Z.1.1).
    """
    found = fields.get(want.name, [])
    if not found:
        similar = list_similar_names(want, fields)
        got = f"{ABSENT}, similar: {', '.join(similar) or 'none'}"
    elif want in found:
        got = f"{want.type}, {want.label}"
    else:
        got = " or ".join(f"{field.type}, {field.label}" for field in found)
    return Finding(
        want.name,
        f"{want.type}, {want.label}",
        got,
        is_only_warning=bool(found),
    )


def list_similar_names(
    want: Field, fields: Mapping[str, Sequence[Field]]
) -> list[str]:
    """Return the fields that can be the new name of a lost field.

    A changed prefix keeps the last part of the name and the label, so these
    fields come first.
    """
    _, _, last_part = want.name.partition(".")
    moved = [
        name
        for name, found in fields.items()
        if last_part
        and name.partition(".")[2] == last_part
        and any(
            (field.type, field.label) == (want.type, want.label)
            for field in found
        )
    ]
    close = difflib.get_close_matches(want.name, fields, _MAX_SIMILAR_NAMES)
    return list(dict.fromkeys(moved + close))[:_MAX_SIMILAR_NAMES]


def check_code(
    want: Code, values: Mapping[tuple[str, int], set[str]]
) -> Finding:
    """Compare the name of one message code."""
    labels = values.get((want.field, want.value), set())
    got = want.label if want.label in labels else " or ".join(sorted(labels))
    return Finding(f"{want.field} == {want.value}", want.label, got or ABSENT)


def check_preference(
    want: Preference, preferences: Mapping[str, str]
) -> Finding:
    """Compare the default value of one preference."""
    got = preferences.get(want.name, ABSENT)
    return Finding(f"preference {want.name}", want.default, got)


def check_names(
    names: Iterable[str],
    wanted: Iterable[Field],
    fields: Mapping[str, Sequence[Field]],
) -> list[Finding]:
    """Check the catalogue fields of some protocols, and single fields."""
    findings = []
    catalogue = {field.name: field for field in wanted}
    for name in names:
        if name in catalogue:
            findings.append(check_field(catalogue[name], fields))
        elif "." in name:
            # Not in the catalogue, so only its existence can be checked.
            want = fields.get(name, [Field(name, "any type", "any label")])[0]
            findings.append(check_field(want, fields))
        else:
            in_protocol = [
                field
                for field in catalogue.values()
                if field.name.startswith(f"{name}.")
            ]
            if not in_protocol:
                raise FieldCheckError(f"no field of {name!r} is in annex Z.1")
            findings += [check_field(field, fields) for field in in_protocol]
    return findings


def run(argv: list[str]) -> int:
    """Print the findings, return 0 when all agree and 1 when not."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--image", required=True)
    parser.add_argument("--fields", type=Path, required=True)
    parser.add_argument("--preferences", type=Path, required=True)
    parser.add_argument(
        "names", nargs="*", help="protocol such as s1ap, or a full field name"
    )
    options = parser.parse_args(argv)
    image = WiresharkImage(options.image)
    try:
        field_text = options.fields.read_text(encoding="utf-8")
        wanted = list_fields(field_text)
        fields = parse_fields(image.read(["tshark", "-G", "fields"]))
        if options.names:
            findings = check_names(options.names, wanted, fields)
        else:
            preference_text = options.preferences.read_text(encoding="utf-8")
            values = parse_values(image.read(["tshark", "-G", "values"]))
            preferences = parse_preferences(
                image.read(["tshark", "-G", "defaultprefs"])
            )
            findings = [
                *(check_field(field, fields) for field in wanted),
                *(check_code(c, values) for c in list_codes(field_text)),
                *(
                    check_preference(p, preferences)
                    for p in list_preferences(preference_text)
                ),
            ]
    except (FieldCheckError, OSError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    # The whole list is long, so it is shown only for chosen names.
    return write_report(TOOL_NAME, findings, is_short=not options.names)


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
