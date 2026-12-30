"""Follow the NAS security contexts of a trace (C.3.2).

S2 reports the contexts, and S3 changes the messages of some of them. Both
use `NASContexts`, so a message has the same context in both stages.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import NamedTuple

from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.model.probe_rules import NASRules
from psim_core.model.run_records import AlgorithmSource, NASContextReport

type _Values = Mapping[str, tuple[str, ...]]
# The IDs of a UE, and the two ends of its signalling connection.
type _ConnectionKey = tuple[str, frozenset[str]]


@dataclass(slots=True, eq=False)
class NASContext:
    """A context starts at a Security Mode Command.

    The network can send the command again, and two capture points can have
    the same command. Neither starts a new context.
    """

    name: str
    rules: NASRules
    ue_ref: str
    # The value in the trace, without the prefix of the rules.
    ciphering: str
    integrity: str
    first_frame: int
    last_frame: int
    ciphered: int = 0
    # The key set, and each command of the context as it is in the trace.
    key_set: tuple[str, ...] = ()
    commands: set[tuple[str, ...]] = field(default_factory=set)

    @property
    def is_null(self) -> bool:
        """Tell whether the algorithm leaves the messages in clear text."""
        return self.ciphering == self.rules.null_ciphering

    def build_report(self) -> NASContextReport:
        """Return what the trace shows, before S3 opens a message."""
        return NASContextReport(
            context=self.name,
            ue_ref=self.ue_ref,
            rat=self.rules.rat,
            ciphering=f"{self.rules.ciphering_prefix}{self.ciphering}",
            integrity=f"{self.rules.integrity_prefix}{self.integrity}",
            source=AlgorithmSource.SMC,
            first_frame=self.first_frame,
            last_frame=self.last_frame,
            deciphered=0,
            ciphered=self.ciphered,
        )


class NASMessage(NamedTuple):
    """One NAS PDU of a frame, with its security header."""

    data: bytes
    # None when the trace does not show the context.
    context: NASContext | None
    # The first message of a new connection has no context yet, but it can
    # name an old one. A container in it is ciphered with that one.
    named_context: NASContext | None
    # Place of the signalling message in the frame, when it has several UEs.
    place: int | None
    is_ciphered: bool


class NASContexts:
    """Follow the NAS messages of each UE on its signalling connection.

    The IDs of a UE are the temporary link of C.3.2. The stage Correlate
    makes the real one later.

    A UE that comes back from idle gets a new connection and new IDs, but it
    keeps its context. The first message of the new connection names the
    temporary ID that the UE got on the old one. After a handover, the first
    request of the UE on the new connection names it.
    """

    def __init__(self, rules: tuple[NASRules, ...]) -> None:
        """Take the rules of each system."""
        self._rules = rules
        self._contexts: list[NASContext] = []
        self._current: dict[_ConnectionKey, NASContext] = {}
        # The last connection on which each temporary ID was in use.
        self._connections: dict[tuple[str, ...], _ConnectionKey] = {}
        # The temporary ID of each new connection that waits for its ID of
        # the network. The key has only the ID of the radio side.
        self._returning: dict[_ConnectionKey, tuple[str, ...]] = {}
        self.without_context = 0

    def add(self, frame: ProbeFrame) -> tuple[NASMessage, ...]:
        """Read the next frame and return its NAS PDUs.

        The PDUs have the order of the fields of the rules, and then their
        order in the frame.
        """
        return tuple(
            message
            for place, fields in _list_places(frame)
            for rules in self._rules
            if rules.header_field in fields
            for message in self._add_messages(frame, place, fields, rules)
        )

    def _add_messages(
        self,
        frame: ProbeFrame,
        place: int | None,
        fields: _Values,
        rules: NASRules,
    ) -> tuple[NASMessage, ...]:
        context = self._find_context(frame, fields, rules)
        pdus = tuple(map(bytes.fromhex, _list_pdus(fields, rules)))
        ciphered = _count_ciphered(fields, rules)
        if context is None:
            self.without_context += ciphered
        else:
            context.last_frame = frame.number
            context.ciphered += ciphered
        named = context or self._find_named_context(frame, fields, rules)
        return tuple(
            NASMessage(data, context, named, place, rules.is_ciphered(data))
            for data in pdus
        )

    def _find_named_context(
        self, frame: ProbeFrame, fields: _Values, rules: NASRules
    ) -> NASContext | None:
        """Return the old context that a first message names."""
        radio_id = _find_single(fields, rules.ue_id_fields[1])
        if radio_id is None or fields.get(rules.ue_id_fields[0]):
            return None
        temporary_id = self._returning.get(
            _build_waiting_key(frame, rules, radio_id)
        )
        if temporary_id is None:
            return None
        return self._current[self._connections[temporary_id]]

    def _find_context(
        self, frame: ProbeFrame, fields: _Values, rules: NASRules
    ) -> NASContext | None:
        core_id, radio_id = (
            _find_single(fields, name) for name in rules.ue_id_fields
        )
        if radio_id is None:
            return None
        waiting = _build_waiting_key(frame, rules, radio_id)
        if core_id is None:
            if not fields.get(rules.ue_id_fields[0]):
                self._note_first_message(waiting, fields, rules)
            return None
        ue_ref = f"{rules.ue_ref_prefix}:{core_id}/{radio_id}"
        key = (ue_ref, waiting[1])
        self._join_old_connection(
            key,
            self._returning.pop(waiting, None)
            # In a handover, the network gives the new connection its IDs, so
            # no first message comes. The next request of the UE has the ID.
            or self._find_known_id(fields, rules, needs_key_set=True),
        )
        context = self._update_context(frame, fields, rules, key)
        if context is not None and (
            context.is_null or not _has_ciphered(fields, rules)
        ):
            for temporary_id in _list_temporary_ids(fields, rules):
                self._connections[temporary_id] = key
        return context

    def _note_first_message(
        self, waiting: _ConnectionKey, fields: _Values, rules: NASRules
    ) -> None:
        """Keep the temporary ID, when it leads to a context of the UE."""
        self._returning.pop(waiting, None)
        # A Service Request of one system has no key set to compare.
        temporary_id = self._find_known_id(fields, rules, needs_key_set=False)
        if temporary_id is not None:
            self._returning[waiting] = temporary_id

    def _find_known_id(
        self, fields: _Values, rules: NASRules, *, needs_key_set: bool
    ) -> tuple[str, ...] | None:
        """Return the temporary ID in a request that leads to a context."""
        key_sets = {
            value
            for name in rules.request_key_set_fields
            for value in fields.get(name, ())
        }
        if needs_key_set and not key_sets:
            return None
        is_ciphered = _count_ciphered(fields, rules) > 0
        for temporary_id in _list_temporary_ids(fields, rules):
            old = self._connections.get(temporary_id)
            if old is None:
                continue
            context = self._current[old]
            # The decoder guesses what is in a ciphered request. The guess is
            # right only when the algorithm is null.
            if is_ciphered and not context.is_null:
                continue
            # The UE names another key set when it has another context.
            if not key_sets or key_sets.intersection(context.key_set):
                return temporary_id
        return None

    def _join_old_connection(
        self, key: _ConnectionKey, temporary_id: tuple[str, ...] | None
    ) -> None:
        if temporary_id is not None:
            self._current[key] = self._current[self._connections[temporary_id]]
            self._connections[temporary_id] = key

    def _update_context(
        self,
        frame: ProbeFrame,
        fields: _Values,
        rules: NASRules,
        key: _ConnectionKey,
    ) -> NASContext | None:
        """Return the context, a new one after a Security Mode Command."""
        current = self._current.get(key)
        algorithms = _find_algorithms(fields, rules)
        if algorithms is None:
            return current
        ciphering, integrity = algorithms
        key_set = fields.get(rules.key_set_field, ())
        command = _list_pdus(fields, rules)
        if current is None or not _is_repeated(
            current, algorithms, key_set, command
        ):
            current = NASContext(
                name=f"nas-{len(self._contexts) + 1:04d}",
                rules=rules,
                ue_ref=key[0],
                ciphering=ciphering,
                integrity=integrity,
                first_frame=frame.number,
                last_frame=frame.number,
                key_set=key_set,
            )
            self._contexts.append(current)
            self._current[key] = current
        current.commands.add(command)
        return current

    def build_reports(self) -> tuple[NASContextReport, ...]:
        """Return the contexts in the order in which they start."""
        return tuple(context.build_report() for context in self._contexts)


def _list_places(
    frame: ProbeFrame,
) -> Iterable[tuple[int | None, _Values]]:
    """Return the values of a frame by signalling message, with its place."""
    return (
        enumerate(frame.messages) if frame.messages else [(None, frame.fields)]
    )


def _build_waiting_key(
    frame: ProbeFrame, rules: NASRules, radio_id: str
) -> _ConnectionKey:
    # Two network functions can give the same IDs to two UEs.
    nodes = frozenset((frame.source.address, frame.destination.address))
    return f"{rules.ue_ref_prefix}:{radio_id}", nodes


def _find_single(fields: _Values, name: str) -> str | None:
    """Return the value, or None when the message has none or more.

    A message can name a second UE context, for example the old one of a
    handover. Then nothing says to which one the NAS message belongs.
    """
    values = set(fields.get(name, ()))
    return values.pop() if len(values) == 1 else None


def _list_temporary_ids(
    fields: _Values, rules: NASRules
) -> tuple[tuple[str, ...], ...]:
    """Return the temporary IDs, each with the prefix of its system."""
    found = []
    for names in rules.temporary_id_fields:
        values = [_find_single(fields, name) for name in names]
        parts = tuple(value for value in values if value is not None)
        if len(parts) == len(names):
            found.append((rules.ue_ref_prefix, *parts))
    return tuple(found)


def _has_ciphered(fields: _Values, rules: NASRules) -> bool:
    headers = fields.get(rules.header_field, ())
    return any(header in rules.ciphered_headers for header in headers)


def _count_ciphered(fields: _Values, rules: NASRules) -> int:
    """Count the messages whose own header says "ciphered".

    S3 lets the decoder guess what is in a ciphered message, and the guess
    can have more headers. So the bytes of the messages decide.
    """
    if pdus := _list_pdus(fields, rules):
        return sum(rules.is_ciphered(bytes.fromhex(value)) for value in pdus)
    headers = fields.get(rules.header_field, ())
    return sum(header in rules.ciphered_headers for header in headers)


def _list_pdus(fields: _Values, rules: NASRules) -> tuple[str, ...]:
    return tuple(
        value for name in rules.pdu_fields for value in fields.get(name, ())
    )


def _is_repeated(
    context: NASContext,
    algorithms: tuple[str, str],
    key_set: tuple[str, ...],
    command: tuple[str, ...],
) -> bool:
    """Tell whether a Security Mode Command belongs to the open context."""
    if (context.ciphering, context.integrity, context.key_set) != (
        *algorithms,
        key_set,
    ):
        return False
    # A second capture point has the same bytes, maybe after the answer. A
    # network that got no answer sends new bytes, with the next sequence
    # number. The answer is the first ciphered message of a context.
    return not context.ciphered or (
        bool(command) and command in context.commands
    )


def _find_algorithms(
    fields: _Values, rules: NASRules
) -> tuple[str, str] | None:
    """Return the algorithms that a Security Mode Command starts to use.

    The command itself is never ciphered. A command below a header that says
    "ciphered" is a wrong guess of the decoder about bytes it cannot read.
    """
    if _has_ciphered(fields, rules):
        return None
    types = fields.get(rules.message_type_field, ())
    ciphering = fields.get(rules.ciphering_field, ())
    integrity = fields.get(rules.integrity_field, ())
    if rules.security_mode_command not in types or not (
        ciphering and integrity
    ):
        return None
    return ciphering[0], integrity[0]
