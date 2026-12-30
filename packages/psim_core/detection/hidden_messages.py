"""Messages that a trace cannot show, or that nobody can read (SAD C.7.5)."""

from collections.abc import Collection, Iterable

from psim_core.detection.signature_matcher import Candidate
from psim_core.detection.signature_set import list_conditions
from psim_core.detection.ue_history import UEHistory, get_place
from psim_core.model import MessageRecord
from psim_core.model.signature import MessageCondition
from psim_core.model.vocabulary import CipherState


def list_hidden_refs(
    candidate: Candidate, interfaces: Collection[str], history: UEHistory
) -> set[str | None]:
    """Return the refs whose absence proves nothing.

    The trace does not have the interface of the message, or a ciphered
    message of the instance can be this message.

    Args:
        candidate: The messages of the instance.
        interfaces: Interfaces on which the trace has messages of the UE.
        history: The messages of the UE.
    """
    ciphered = _list_ciphered(candidate, history)
    return {
        condition.ref
        for condition in list_conditions(candidate.signature)
        if is_on_absent_interface(condition, interfaces)
        or (
            condition.ref not in candidate.refs
            and any(_can_be(condition, item, history) for item in ciphered)
        )
    }


def is_on_absent_interface(
    condition: MessageCondition, interfaces: Collection[str]
) -> bool:
    """Tell whether the trace of the UE cannot have the message."""
    return (
        condition.interface is not None
        and condition.interface not in interfaces
    )


def list_ciphered_refs(
    candidate: Candidate,
    conditions: Iterable[MessageCondition],
    history: UEHistory,
) -> set[str | None]:
    """Return the missing refs that have a ciphered message in their place.

    The place is the message around it, so only a condition with `inside`
    has one. A ciphered message stands for one condition at most.
    """
    ciphered = _list_ciphered(candidate, history)
    places = {
        ref: get_place(record) for ref, record in reversed(candidate.messages)
    }
    found: set[str | None] = set()
    for condition in conditions:
        if condition.inside is None or condition.ref in places:
            continue
        after = places.get(condition.after or "")
        if condition.after is not None and after is None:
            continue
        for item in ciphered:
            if (after is None or get_place(item) > after) and _can_be(
                condition, item, history
            ):
                ciphered.remove(item)
                found.add(condition.ref)
                if condition.ref is not None:
                    places[condition.ref] = get_place(item)
                break
    return found


def _list_ciphered(
    candidate: Candidate, history: UEHistory
) -> list[MessageRecord]:
    return [
        record
        for record in history.list_between(
            candidate.start.ts, candidate.messages[-1][1].ts
        )
        if record.cipher_state is CipherState.CIPHERED
    ]


def _can_be(
    condition: MessageCondition, record: MessageRecord, history: UEHistory
) -> bool:
    protocol = condition.msg_type.partition(".")[0]
    return record.protocol == protocol and history.is_inside(
        condition.inside, record
    )
