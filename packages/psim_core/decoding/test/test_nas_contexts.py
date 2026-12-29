from dataclasses import replace

import pytest

from psim_core.decoding.nas_contexts import NASContexts
from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.test.probe_samples import RULES, build_frame


def _command(
    number: int, *, pdu: str = "a301", key_set: str = "0", algorithm: str = "2"
) -> ProbeFrame:
    return build_frame(
        number,
        fields={
            "radio.core_id": "1",
            "radio.node_id": "1",
            "nas.header": "3 0",
            "nas.type": "0x5d",
            "nas.enc": algorithm,
            "nas.int": "2",
            "nas.key_set": key_set,
            "nas.pdu": pdu,
        },
    )


def _ciphered(number: int, ue: str = "1") -> ProbeFrame:
    return build_frame(
        number,
        fields={
            "radio.core_id": ue,
            "radio.node_id": ue,
            "nas.header": "2",
            "nas.pdu": "a2ff",
        },
    )


def _follow(*frames: ProbeFrame) -> list[tuple[str, int | None, int]]:
    contexts = NASContexts(RULES.nas)
    for frame in frames:
        contexts.add(frame)
    return [
        (report.context, report.first_frame, report.ciphered)
        for report in contexts.build_reports()
    ]


@pytest.mark.parametrize("pdu", ["a301", "a302"])
def test_given_command_sent_again_when_followed_then_same_context(
    pdu: str,
) -> None:
    # The third command is a copy from a second point, after the answer.
    assert _follow(
        _command(1), _command(2, pdu="a302"), _ciphered(3), _command(4, pdu=pdu)
    ) == [("nas-0001", 1, 1)]


@pytest.mark.parametrize(
    "second",
    [
        pytest.param(_command(2, key_set="1"), id="other_key"),
        pytest.param(_command(2, algorithm="1"), id="other_algorithm"),
    ],
)
def test_given_other_security_when_commanded_then_new_context(
    second: ProbeFrame,
) -> None:
    assert _follow(_command(1), second, _ciphered(3)) == [
        ("nas-0001", 1, 0),
        ("nas-0002", 2, 1),
    ]


def test_given_new_command_after_answer_when_followed_then_new_context() -> (
    None
):
    frames = _command(1), _ciphered(2), _command(3, pdu="a309"), _ciphered(4)

    assert _follow(*frames) == [("nas-0001", 1, 1), ("nas-0002", 3, 1)]


def test_given_divided_frame_when_followed_then_each_ue_has_its_message() -> (
    None
):
    contexts = NASContexts(RULES.nas)
    contexts.add(_command(1))
    parts = _ciphered(2, "2"), _ciphered(2)
    frame = replace(parts[0], messages=tuple(part.fields for part in parts))

    messages = contexts.add(frame)

    assert [m.context and m.context.ue_ref for m in messages] == [
        None,
        "radio:1/1",
    ]
    assert contexts.without_context == 1
