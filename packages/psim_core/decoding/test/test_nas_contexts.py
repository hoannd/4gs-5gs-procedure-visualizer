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


def _first_message(
    number: int, tmsi: str = "77", *, group: str = "1", key_set: str = "0"
) -> ProbeFrame:
    """Build the first message of a new connection. It has one ID only."""
    return build_frame(
        number,
        fields={
            "radio.node_id": "2",
            "nas.header": "1 0",
            "nas.key_set": key_set,
            "nas.group": group,
            "nas.tmsi": tmsi,
            "nas.pdu": "a1",
        },
    )


def _accept(number: int, ue: str = "1", tmsi: str = "77") -> ProbeFrame:
    """Build a protected message that gives the UE a temporary ID."""
    frame = _ciphered(number, ue)
    return replace(
        frame,
        fields={**frame.fields, "nas.group": ("1",), "nas.tmsi": (tmsi,)},
    )


def test_given_known_temporary_id_when_ue_returns_then_same_context() -> None:
    contexts = NASContexts(RULES.nas)
    frames = (
        _command(1, algorithm="0"),
        _accept(2),
        _first_message(3),
        _ciphered(4, "2"),
    )
    messages = [contexts.add(frame) for frame in frames]

    assert [m and m[0].context is not None for m in messages] == [
        True,
        True,
        False,
        True,
    ]
    (report,) = contexts.build_reports()
    assert (report.ue_ref, report.last_frame) == ("radio:1/1", 4)
    assert (report.ciphered, contexts.without_context) == (2, 0)


def test_given_id_of_radio_side_when_ue_returns_then_same_context() -> None:
    # A short message has no temporary ID and no key set of its own.
    first = build_frame(
        3,
        fields={
            "radio.node_id": "2",
            "radio.group": "1",
            "radio.tmsi": "77",
            "nas.header": "12",
            "nas.pdu": "a1",
        },
    )

    assert _follow(
        _command(1, algorithm="0"), _accept(2), first, _ciphered(4, "2")
    ) == [("nas-0001", 1, 2)]


@pytest.mark.parametrize(
    "first",
    [
        pytest.param(_first_message(3, "78"), id="other_id"),
        pytest.param(_first_message(3, group="2"), id="other_group"),
        pytest.param(_first_message(3, "77 78"), id="two_ids"),
        pytest.param(_first_message(3, key_set="1"), id="other_key_set"),
    ],
)
def test_given_no_match_when_ue_returns_then_no_context(
    first: ProbeFrame,
) -> None:
    assert _follow(
        _command(1, algorithm="0"), _accept(2), first, _ciphered(4, "2")
    ) == [("nas-0001", 1, 1)]


def test_given_ciphered_accept_when_ue_returns_then_its_id_is_not_used() -> (
    None
):
    # The decoder guessed the ID from bytes that it cannot read.
    assert _follow(
        _command(1, algorithm="2"),
        _accept(2),
        _first_message(3),
        _ciphered(4, "2"),
    ) == [("nas-0001", 1, 1)]


def test_given_id_of_radio_side_used_again_when_new_ue_then_no_context() -> (
    None
):
    # The first connection never got an ID of the network.
    assert _follow(
        _command(1, algorithm="0"),
        _accept(2),
        _first_message(3),
        _first_message(4, "99"),
        _ciphered(5, "2"),
    ) == [("nas-0001", 1, 1)]


def test_given_new_algorithm_after_return_when_ue_returns_again_then_new() -> (
    None
):
    command = _command(5, algorithm="1")
    ids = {"radio.core_id": ("2",), "radio.node_id": ("2",)}
    contexts = NASContexts(RULES.nas)
    for frame in (
        _command(1, algorithm="0"),
        _accept(2),
        _first_message(3),
        _ciphered(4, "2"),
        replace(command, fields={**command.fields, **ids}),
        _first_message(6),
    ):
        contexts.add(frame)
    frame = _ciphered(7)
    third = {"radio.core_id": ("3",), "radio.node_id": ("2",)}

    (message,) = contexts.add(replace(frame, fields={**frame.fields, **third}))

    assert message.context is not None
    assert message.context.name == "nas-0002"


def test_given_command_below_ciphered_header_when_followed_then_ignored() -> (
    None
):
    command = _command(2, algorithm="0")
    header = {"nas.header": ("2", "0"), "nas.pdu": ("a2ff",)}
    guess = replace(command, fields={**command.fields, **header})

    assert _follow(_command(1), guess) == [("nas-0001", 1, 1)]


def _request(
    number: int, *, header: str = "1 0", key_set: str = "0", tmsi: str = "77"
) -> ProbeFrame:
    """Build a request on a connection that a handover made."""
    frame = _first_message(number, tmsi, key_set=key_set)
    return replace(
        frame,
        fields={
            **frame.fields,
            "radio.core_id": ("2",),
            "nas.header": tuple(header.split()),
            "nas.pdu": (f"a{header[0]}",),
        },
    )


@pytest.mark.parametrize(
    ("request_", "ciphered"), [(_request(3), 2), (_request(3, header="2 0"), 3)]
)
def test_given_handover_when_ue_sends_request_then_same_context(
    request_: ProbeFrame, ciphered: int
) -> None:
    assert _follow(
        _command(1, algorithm="0"), _accept(2), request_, _ciphered(4, "2")
    ) == [("nas-0001", 1, ciphered)]


@pytest.mark.parametrize(
    "request_",
    [
        pytest.param(_request(3, tmsi="78"), id="other_id"),
        pytest.param(_request(3, key_set="1"), id="other_key_set"),
    ],
)
def test_given_no_match_when_ue_sends_request_then_no_context(
    request_: ProbeFrame,
) -> None:
    assert _follow(
        _command(1, algorithm="0"), _accept(2), request_, _ciphered(4, "2")
    ) == [("nas-0001", 1, 1)]


def test_given_ciphered_request_when_algorithm_is_real_then_id_not_used() -> (
    None
):
    accept = _accept(2)
    header = {"nas.header": ("1", "0"), "nas.pdu": ("a1",)}
    clear = replace(accept, fields={**accept.fields, **header})

    assert _follow(
        _command(1, algorithm="2"),
        clear,
        _request(3, header="2 0"),
        _ciphered(4, "2"),
    ) == [("nas-0001", 1, 0)]


def test_given_ids_of_another_ue_when_ue_arrives_then_its_own_context() -> None:
    # The connection 2/2 had another UE before, and nothing said that it ended.
    other = _command(3, algorithm="1")
    ids = {"radio.core_id": ("2",), "radio.node_id": ("2",)}

    assert _follow(
        _command(1, algorithm="0"),
        _accept(2),
        replace(other, fields={**other.fields, **ids}),
        _request(4),
        _ciphered(5, "2"),
    ) == [("nas-0001", 1, 2), ("nas-0002", 3, 0)]


def test_given_guessed_headers_when_followed_then_message_counts_once() -> None:
    # The decoder guesses a header in the ciphered bytes, also behind the
    # readable header of the last message.
    guess = {"nas.header": ("2", "4")}
    ciphered = _ciphered(2)
    readable = {**ciphered.fields, "nas.header": ("1", "0", "2")}

    assert _follow(
        _command(1),
        replace(ciphered, fields={**ciphered.fields, **guess}),
        replace(ciphered, fields={**readable, "nas.pdu": ("a1",)}),
    ) == [("nas-0001", 1, 1)]


@pytest.mark.parametrize(
    ("tmsi", "context"), [("77", "nas-0001"), ("78", None)]
)
def test_given_first_message_when_followed_then_old_context_is_named(
    tmsi: str, context: str | None
) -> None:
    contexts = NASContexts(RULES.nas)
    for frame in (_command(1, algorithm="0"), _accept(2)):
        contexts.add(frame)

    (message,) = contexts.add(_first_message(3, tmsi))

    assert message.context is None
    named = message.named_context
    assert (named and named.name) == context
