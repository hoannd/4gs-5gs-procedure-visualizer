"""Follow the NAS security contexts of a trace (C.3.2).

S2 reports the contexts, and S3 changes the messages of some of them. Both
use `NASContexts`, so a message has the same context in both stages.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import NamedTuple

from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.model.probe_rules import NASRules
from psim_core.model.run_records import AlgorithmSource, NASContextReport

type _Values = Mapping[str, tuple[str, ...]]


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


class NASContexts:
    """Follow the NAS messages of each UE on its signalling connection.

    The IDs of a UE are the temporary link of C.3.2. The stage Correlate
    makes the real one later.
    """

    def __init__(self, rules: tuple[NASRules, ...]) -> None:
        """Take the rules of each system."""
        self._rules = rules
        self._contexts: list[NASContext] = []
        self._current: dict[tuple[str, frozenset[str]], NASContext] = {}
        self.without_context = 0

    def add(self, frame: ProbeFrame) -> tuple[NASMessage, ...]:
        """Read the next frame and return its NAS PDUs.

        The PDUs have the order of the fields of the rules, and then their
        order in the frame.
        """
        return tuple(
            message
            for fields in frame.messages or (frame.fields,)
            for rules in self._rules
            if (headers := fields.get(rules.header_field))
            for message in self._add_messages(frame, fields, rules, headers)
        )

    def _add_messages(
        self,
        frame: ProbeFrame,
        fields: _Values,
        rules: NASRules,
        headers: tuple[str, ...],
    ) -> tuple[NASMessage, ...]:
        context = self._find_context(frame, fields, rules)
        ciphered = sum(header in rules.ciphered_headers for header in headers)
        if context is None:
            self.without_context += ciphered
        else:
            context.last_frame = frame.number
            context.ciphered += ciphered
        return tuple(
            NASMessage(bytes.fromhex(value), context)
            for value in _list_pdus(fields, rules)
        )

    def _find_context(
        self, frame: ProbeFrame, fields: _Values, rules: NASRules
    ) -> NASContext | None:
        ue_ref = _find_ue(fields, rules)
        if ue_ref is None:
            return None
        # Two network functions can give the same IDs to two UEs.
        nodes = frozenset((frame.source.address, frame.destination.address))
        key = (ue_ref, nodes)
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
                ue_ref=ue_ref,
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


def _find_ue(fields: _Values, rules: NASRules) -> str | None:
    """Return the IDs of the UE, or None when the message has none or more.

    A message can name a second UE context, for example the old one of a
    handover. Then nothing says to which one the NAS message belongs.
    """
    ids = [set(fields.get(name, ())) for name in rules.ue_id_fields]
    if any(len(values) != 1 for values in ids):
        return None
    return f"{rules.ue_ref_prefix}:{'/'.join(values.pop() for values in ids)}"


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
    """Return the algorithms that a Security Mode Command starts to use."""
    types = fields.get(rules.message_type_field, ())
    ciphering = fields.get(rules.ciphering_field, ())
    integrity = fields.get(rules.integrity_field, ())
    if rules.security_mode_command not in types or not (
        ciphering and integrity
    ):
        return None
    return ciphering[0], integrity[0]
