from typing import Any

from psim_cli.mermaid_preview import render_variant
from psim_core.model.scenario import BuiltVariant

TEXT = {"vi": "Text"}
LIFELINES = [
    {
        "key": key,
        "label": label,
        "type": key,
        "group": "all",
        "group_label": {"vi": "All"},
        "collapsed": False,
    }
    for key, label in (("ue", "UE"), ("enb", "eNB"), ("mme", "MME"))
]


def _render(*steps: dict[str, Any]) -> list[str]:
    state = {"emm": "EMM-REGISTERED"}
    variant = {
        "schema_version": 1,
        "content_rev": "preview",
        "variant": "4g/3a",
        "title": {"vi": "Title"},
        "summary": {"vi": "Summary"},
        "scope": "P1",
        "spec_refs": [{"doc": "TS 23.401", "clause": "1"}],
        "signature": "4g/3a",
        "before": state,
        "after": state,
        "screens": [
            {
                "key": "main",
                "title": {"vi": "Screen"},
                "lifelines": LIFELINES,
                "phases": [],
                "steps": [
                    {"id": f"s{number}", "label": {"vi": "Text"}} | step
                    for number, step in enumerate(steps, 1)
                ],
            }
        ],
    }
    lines = render_variant(BuiltVariant.model_validate(variant, strict=False))
    return [line.strip() for line in lines.splitlines()]


def test_given_each_kind_of_note_when_rendered_then_place_and_text() -> None:
    lines = _render(
        {"kind": "timer", "at": "mme", "timer": "T1", "event": "start"},
        {"kind": "note", "over": ["mme", "ue", "enb"], "text": TEXT},
        {"kind": "note", "over": ["enb"], "text": TEXT},
        {
            "kind": "tunnel",
            "between": ["mme", "enb"],
            "name": "s1",
            "event": "established",
        },
    )

    assert "Note over p2: s1 Text (T1 start)" in lines
    assert "Note over p0,p2: s2 Text" in lines
    assert "Note over p1: s3 Text" in lines
    assert "Note over p1,p2: s4 Text (s1 established)" in lines


def test_given_optional_message_when_rendered_then_dashed_arrow() -> None:
    step = {
        "kind": "message",
        "from": "ue",
        "to": "enb",
        "interface": "Uu",
        "observable": False,
        "optional": True,
        "spec_ref": {"doc": "TS 23.401", "clause": "1"},
    }

    assert "p0-->>p1: s1 Text [Uu] (-)" in _render(step)


def test_given_signs_of_mermaid_when_rendered_then_codes() -> None:
    label = {"vi": "a; b # c\n<script> end"}

    lines = _render({"kind": "action", "at": "ue", "label": label})

    text = "a#59; b #35; c #lt;script#gt; end"
    assert f"Note over p0: s1 {text}" in lines
