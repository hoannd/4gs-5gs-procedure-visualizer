from pathlib import Path

from pydantic import BaseModel

from psim_adapters.input_files import read_adapter_files, read_input_file
from psim_core.model.content_files import InterfaceRules
from psim_core.model.node_type_rules import (
    NODE_TYPE_RULES_FILE,
    NodeHint,
    NodeTypeRules,
)

CONTENT = Path(__file__).resolve().parents[3] / "content"


def _list_hints(value: object) -> list[NodeHint]:
    if isinstance(value, NodeHint):
        return [value]
    if isinstance(value, BaseModel):
        return [hint for _, item in value for hint in _list_hints(item)]
    if isinstance(value, tuple):
        return [hint for item in value for hint in _list_hints(item)]
    if isinstance(value, dict):
        return [hint for item in value.values() for hint in _list_hints(item)]
    return []


def test_given_rules_when_read_then_each_type_has_an_interface() -> None:
    rules = read_input_file(CONTENT / NODE_TYPE_RULES_FILE, NodeTypeRules)
    interfaces = read_input_file(
        CONTENT / "adapters/interfaces.yaml", InterfaceRules
    ).interfaces
    known = {
        name
        for rule in interfaces
        for names in (*(rule.between or ()), rule.among or ())
        for name in names
    }

    hints = _list_hints(rules)

    assert hints
    # S4 finds no interface for a node with another type.
    assert {name for hint in hints for name in hint.types} <= known
    assert all(hint.reason.keys() == {"vi", "en"} for hint in hints)


def test_given_rules_when_adapter_rev_is_made_then_they_do_not_count() -> None:
    # Their file changes no message, so old manifests stay valid.
    assert not any("topology" in name for name in read_adapter_files(CONTENT))
