from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path

import pytest

from psim_adapters.wireshark import pdml_reader
from psim_adapters.wireshark.pdml_reader import (
    build_frame_filter,
    list_frame_ranges,
    read_trees,
    select_packets,
)
from psim_core.model.errors import ToolError


def _build_packet(number: int, value: str = "x") -> str:
    return (
        "<packet>\n"
        '  <proto name="geninfo" pos="0" size="4">\n'
        f'    <field name="num" pos="0" show="{number}" size="4"/>\n'
        "  </proto>\n"
        '  <proto name="s1" pos="0" size="4">\n'
        f'    <field name="num" pos="0" show="99" value="{value}"/>\n'
        "  </proto>\n"
        "</packet>\n"
        "\n"
    )


def _build_answer(numbers: Sequence[int]) -> list[str]:
    text = "".join(_build_packet(number) for number in numbers)
    return f"<pdml>\n{text}</pdml>\n".splitlines(keepends=True)


def _replace_tshark(
    monkeypatch: pytest.MonkeyPatch, answer: Sequence[str]
) -> list[Sequence[str]]:
    """Answer in place of tshark, and return the list of its commands."""
    commands: list[Sequence[str]] = []

    @contextmanager
    def open_program(
        command: Sequence[str], *, profile: Mapping[str, bytes]
    ) -> Iterator[Iterator[str]]:
        assert profile == {}
        commands.append(command)
        yield iter(answer)

    monkeypatch.setattr(pdml_reader, "open_program", open_program)
    return commands


def test_given_frames_when_filter_built_then_ranges() -> None:
    ranges = list_frame_ranges({9, 3, 1, 2, 11})

    assert ranges == [(1, 3), (9, 9), (11, 11)]
    assert build_frame_filter(ranges) == (
        "(frame.number >= 1 and frame.number <= 11 and "
        "frame.number in {1..3, 9, 11})"
    )


def test_given_many_ranges_when_filter_built_then_groups() -> None:
    ranges = [(number, number) for number in range(1, 102, 2)]

    first, last = build_frame_filter(ranges).split(" or ")

    assert first.startswith("(frame.number >= 1 and frame.number <= 99 and ")
    assert last == (
        "(frame.number >= 101 and frame.number <= 101 and "
        "frame.number in {101})"
    )


def test_given_answer_when_selected_then_only_wanted_frames() -> None:
    selected = dict(select_packets(_build_answer([1, 2, 3, 4]), {2, 4}))

    assert selected == {
        number: _build_packet(number).rstrip("\n") + "\n" for number in (2, 4)
    }


def test_given_frame_without_number_when_selected_then_error() -> None:
    lines = ["<packet>\n", "</packet>\n", *_build_answer([2])]

    with pytest.raises(ToolError, match="has no number"):
        list(select_packets(lines, {2}))


@pytest.mark.parametrize(("count", "filter_count"), [(5000, 1), (5001, 0)])
def test_given_many_ranges_when_trees_read_then_no_filter(
    monkeypatch: pytest.MonkeyPatch, count: int, filter_count: int
) -> None:
    last = 2 * count
    commands = _replace_tshark(monkeypatch, _build_answer(range(1, last + 1)))
    frames = set(range(2, last + 1, 2))

    trees = list(read_trees(Path("trace.pcapng"), frames, {}))

    assert [number for number, _ in trees] == sorted(frames)
    assert [layer.field for layer in trees[0][1]] == ["s1"]
    assert commands[0].count("-Y") == filter_count


@pytest.mark.parametrize(
    ("answer", "message"),
    [
        (_build_answer([1]), "tree of each frame"),
        (_build_answer([1, 2])[:-4], "not clear"),
    ],
)
def test_given_incomplete_answer_when_trees_read_then_error(
    monkeypatch: pytest.MonkeyPatch, answer: list[str], message: str
) -> None:
    _replace_tshark(monkeypatch, answer)

    with pytest.raises(ToolError, match=message):
        list(read_trees(Path("trace.pcapng"), {1, 2}, {}))
