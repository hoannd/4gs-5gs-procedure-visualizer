"""Findings of the check of the content (table D1-8)."""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import PurePosixPath


class Severity(StrEnum):
    """An error stops the build. A warning does not."""

    ERROR = "error"
    WARNING = "warning"


class ContentRule(StrEnum):
    """Code of a rule. The first word is the layer of figure D1-3."""

    SCHEMA_SYNTAX = "schema-syntax"
    SCHEMA_CONTRACT = "schema-contract"
    SCHEMA_UNKNOWN_FILE = "schema-unknown-file"
    REFERENCE_LIFELINE = "reference-lifeline"
    REFERENCE_MESSAGE_TYPE = "reference-message-type"
    REFERENCE_SPEC = "reference-spec"
    REFERENCE_SIGNATURE = "reference-signature"
    REFERENCE_COUNTERPART = "reference-counterpart"
    REFERENCE_SAME_AS = "reference-same-as"
    REFERENCE_MAP = "reference-map"
    REFERENCE_STORY = "reference-story"
    REFERENCE_NAME = "reference-name"
    REFERENCE_PRIVACY = "reference-privacy"
    MEANING_INTERFACE = "meaning-interface"
    MEANING_STATE = "meaning-state"
    MEANING_STORY = "meaning-story"
    MEANING_TUNNEL = "meaning-tunnel"
    MEANING_PHASE = "meaning-phase"
    MEANING_TIMER = "meaning-timer"
    MEANING_SIGNATURE = "meaning-signature"
    MEANING_SAME_AS = "meaning-same-as"
    MEANING_SPEC = "meaning-spec"
    MEANING_VERIFICATION = "meaning-verification"
    STABILITY_STEP = "stability-step"


@dataclass(frozen=True, slots=True)
class ContentIssue:
    """One finding: where it is, which rule, and what is wrong."""

    path: PurePosixPath
    line: int
    rule: ContentRule
    message: str
    severity: Severity = Severity.ERROR

    def __str__(self) -> str:
        """Return one line, in the form that editors can open."""
        return (
            f"{self.path}:{self.line}: {self.severity} [{self.rule}] "
            f"{self.message}"
        )
