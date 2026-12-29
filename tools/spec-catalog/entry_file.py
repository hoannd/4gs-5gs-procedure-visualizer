"""The YAML file of a generated Spec Entry."""

import io
from typing import Any, Final

from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap

from psim_core.model.spec_entry import SpecEntry

_NOTE: Final = (
    "# `make spec-generate` writes this file. Do not change it by hand.\n"
    "# It has names, codes and presence only, and no text of the spec.\n"
)


def _to_flow(value: dict[str, Any]) -> CommentedMap:
    result = CommentedMap(value)
    result.fa.set_flow_style()
    return result


def _convert_ie(ie: dict[str, Any]) -> CommentedMap:
    """Return an IE. One without parts goes on one line."""
    fields = {
        name: value
        for name, value in ie.items()
        if value is not None and value != []
    }
    if "attrs" in fields:
        fields["attrs"] = _to_flow(fields["attrs"])
    if "children" not in fields:
        return _to_flow(fields)
    fields["children"] = [_convert_ie(child) for child in fields["children"]]
    return CommentedMap(fields)


def format_entry(entry: SpecEntry) -> bytes:
    """Return the bytes of the file, the same for the same entry."""
    document = entry.model_dump(mode="json")
    document["source"] = _to_flow(document["source"])
    document["generated"] = _to_flow(document["generated"])
    document["ies"] = [_convert_ie(ie) for ie in document["ies"]]
    writer = YAML()
    writer.width = 100_000
    writer.indent(mapping=2, sequence=4, offset=2)
    text = io.StringIO()
    writer.dump(CommentedMap(document), text)
    return (_NOTE + text.getvalue()).encode()
