from typing import Any

from psim_adapters.wireshark.frame_links import restore_numbers

# The file has these frames of the trace.
NUMBERS = [5, 70, 812, 1200]


def _link(label: str, value: int) -> dict[str, Any]:
    return {
        "l": label,
        "fn": "link",
        "f": f"link == {value}",
        "t": "framenum",
        "fnum": value,
    }


def test_given_cut_file_when_restored_then_numbers_of_the_trace() -> None:
    items = [
        {
            "l": "Frame 3: 90 bytes on wire (720 bits), 90 bytes captured",
            "fn": "frame",
            "f": "frame",
            "n": [
                {
                    "l": "Frame Number: 3",
                    "fn": "frame.number",
                    "f": "frame.number == 3",
                }
            ],
        },
        {
            "l": "[2 Reassembled Segments (90 bytes): #2(70), #3(20)]",
            "fn": "segments",
            "n": [
                _link("[Frame: 2, payload: 0-69 (70 bytes)]", 2),
                _link("[Frame: 3, payload: 70-89 (20 bytes)]", 3),
            ],
        },
        _link("[Response In: 4]", 4),
        # A text of the message is not a link.
        {"l": "Name: #2(x)", "fn": "name", "f": 'name == "#2(x)"'},
    ]

    restore_numbers(items, NUMBERS)

    frame, segments, link, name = items
    assert frame["l"].startswith("Frame 812: 90 bytes")
    assert frame["n"][0]["f"] == "frame.number == 812"
    assert segments["l"].endswith("(90 bytes): #70(70), #812(20)]")
    assert [child["l"] for child in segments["n"]] == [
        "[Frame: 70, payload: 0-69 (70 bytes)]",
        "[Frame: 812, payload: 70-89 (20 bytes)]",
    ]
    assert (link["l"], link["f"]) == ("[Response In: 1200]", "link == 1200")
    assert name["l"] == "Name: #2(x)"
