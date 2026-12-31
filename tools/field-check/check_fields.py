#!/usr/bin/env python3
"""Compare the fields of tshark with the fields that the SAD uses.

Without a name, the tool checks everything that annex Z.1 and table C4-2 of
SAD-PSIM-001 say: field names and types, message codes, and default values of
preferences. It also looks for each field of the privacy catalogue and of the
rules that match IEs with the spec: a filter with a wrong name would let a real
value pass, and a rule with a wrong name would find nothing. With names, it
shows only these protocols and fields.
"""

import argparse
import difflib
import re
import sys
from collections import Counter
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
from psim_adapters.input_files import read_input_file
from psim_core.model.errors import InputDataError
from psim_core.model.privacy_rules import PrivacyRules
from psim_core.model.spec_match_rules import SpecMatchRules
from wireshark_image import (
    FieldCheckError,
    Finding,
    WiresharkImage,
    write_report,
)

TOOL_NAME: Final = "check_fields.py"
ABSENT: Final = "absent"
PRESENT: Final = "present"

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


def check_fields(
    selected: Iterable[Field],
    catalogue: Iterable[Field],
    fields: Mapping[str, Sequence[Field]],
) -> list[Finding]:
    """Compare the type and the label of the selected fields.

    A lost field stops the check. Another type or label is a warning
    (SAD-PSIM-001, section Z.1.1).
    """
    lost = [field for field in catalogue if field.name not in fields]
    new_prefixes = find_new_prefixes(lost, fields)
    findings = []
    for want in selected:
        found = fields.get(want.name, [])
        if want in found:
            got = f"{want.type}, {want.label}"
        elif found:
            got = " or ".join(f"{field.type}, {field.label}" for field in found)
        else:
            similar = list_similar_names(want.name, new_prefixes, fields)
            got = f"{ABSENT}, similar: {', '.join(similar) or 'none'}"
        findings.append(
            Finding(
                want.name,
                f"{want.type}, {want.label}",
                got,
                is_only_warning=bool(found),
            )
        )
    return findings


def check_presence(
    names: Iterable[str], fields: Mapping[str, Sequence[Field]]
) -> list[Finding]:
    """Look for fields of the privacy catalogue, with any type and label."""
    findings = []
    for name in names:
        got = PRESENT
        if name not in fields:
            similar = list_similar_names(name, {}, fields)
            got = f"{ABSENT}, similar: {', '.join(similar) or 'none'}"
        findings.append(Finding(f"privacy {name}", PRESENT, got))
    return findings


def find_new_prefixes(
    lost: Iterable[Field], fields: Mapping[str, Sequence[Field]]
) -> dict[str, str]:
    """Find the new prefix of each protocol that Wireshark renamed.

    A renamed protocol keeps the rest of the field name, the type and the
    label. Other protocols can have such a field too, so the prefix that fits
    the most lost fields is the new one.
    """
    prefixes: dict[tuple[str, str, str], set[str]] = {}
    for name, found in fields.items():
        prefix, _, rest = name.partition(".")
        for field in found:
            key = (rest, field.type, field.label)
            prefixes.setdefault(key, set()).add(prefix)
    votes: dict[str, Counter[str]] = {}
    for field in lost:
        prefix, _, rest = field.name.partition(".")
        key = (rest, field.type, field.label)
        votes.setdefault(prefix, Counter()).update(prefixes.get(key, ()))
    return {
        prefix: counter.most_common(1)[0][0]
        for prefix, counter in votes.items()
        if counter
    }


def list_similar_names(
    name: str,
    new_prefixes: Mapping[str, str],
    fields: Mapping[str, Sequence[Field]],
) -> list[str]:
    """Return the fields that can be the new name of a lost field."""
    prefix, _, rest = name.partition(".")
    if prefix in new_prefixes:
        renamed = f"{new_prefixes[prefix]}.{rest}"
        if renamed in fields:
            return [renamed]
    return difflib.get_close_matches(name, fields, _MAX_SIMILAR_NAMES)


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


def select_fields(
    names: Iterable[str],
    catalogue: Sequence[Field],
    fields: Mapping[str, Sequence[Field]],
) -> list[Field]:
    """Return the catalogue fields of some protocols, and single fields."""
    selected = []
    for name in names:
        if "." in name:
            matches = [field for field in catalogue if field.name == name]
            # Not in the catalogue, so only its existence can be checked.
            unknown = [Field(name, "any type", "any label")]
            selected += matches or list(fields.get(name, unknown))
        else:
            matches = [
                field
                for field in catalogue
                if field.name.startswith(f"{name}.")
            ]
            if not matches:
                raise FieldCheckError(f"no field of {name!r} is in annex Z.1")
            selected += matches
    return selected


def run(argv: list[str]) -> int:
    """Print the findings, return 0 when all agree and 1 when not."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--image", required=True)
    parser.add_argument("--fields", type=Path, required=True)
    parser.add_argument("--preferences", type=Path, required=True)
    parser.add_argument("--privacy", type=Path, required=True)
    parser.add_argument("--match-rules", type=Path, required=True)
    parser.add_argument(
        "names", nargs="*", help="protocol such as s1ap, or a full field name"
    )
    options = parser.parse_args(argv)
    image = WiresharkImage(options.image)
    try:
        field_text = options.fields.read_text(encoding="utf-8")
        catalogue = list_fields(field_text)
        fields = parse_fields(image.read(["tshark", "-G", "fields"]))
        if options.names:
            selected = select_fields(options.names, catalogue, fields)
            findings = check_fields(selected, catalogue, fields)
        else:
            preference_text = options.preferences.read_text(encoding="utf-8")
            values = parse_values(image.read(["tshark", "-G", "values"]))
            preferences = parse_preferences(
                image.read(["tshark", "-G", "defaultprefs"])
            )
            privacy = read_input_file(options.privacy, PrivacyRules)
            matching = read_input_file(options.match_rules, SpecMatchRules)
            findings = [
                *check_fields(catalogue, catalogue, fields),
                *check_presence(privacy.list_fields(), fields),
                *check_presence(matching.list_fields(), fields),
                *(check_code(c, values) for c in list_codes(field_text)),
                *(
                    check_preference(p, preferences)
                    for p in list_preferences(preference_text)
                ),
            ]
    except (FieldCheckError, InputDataError, OSError) as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    # The whole list is long, so it is shown only for chosen names.
    return write_report(TOOL_NAME, findings, is_short=not options.names)


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
