"""Compare STATUS.md with the work packages of IMP-PSIM-001, section 13."""

import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from graphlib import CycleError, TopologicalSorter
from typing import Final

STATES: Final = frozenset(
    {"Chưa bắt đầu", "Đang làm", "Bị chặn", "Xong", "Lùi sang R2"}
)
NO_VALUE: Final = "—"

_CODE = r"R[1-9]\d*-\d{2}[a-z]"
_PLANNED: Final = re.compile(rf"^\| ({_CODE}) \|", re.MULTILINE)
_TRACKED: Final = re.compile(rf"^\| {_CODE} .*$", re.MULTILINE)
_FIRST_CELL: Final = re.compile(
    rf"(?P<code>{_CODE}) .+ \(`(?P<issue>PSIM-[1-9]\d*)`\)"
)
_PLAN_ROW: Final = re.compile(
    rf"^\| (?P<code>{_CODE}) \|.*\| (?P<waits>[^|]*) \|$", re.MULTILINE
)
_DRAFT: Final = re.compile(r"^\| Status \| Draft \|$", re.MULTILINE)
_COLUMNS = 8
_TIME_FORMAT = "%Y-%m-%d %H:%M"


@dataclass(frozen=True, slots=True)
class StatusRow:
    """One work package in STATUS.md."""

    code: str
    issue: str
    state: str
    opened: str
    merged: str


def list_planned_codes(plan: str) -> list[str]:
    """Return the code of each row in the tables of section 13."""
    return _PLANNED.findall(plan)


def is_draft(part: str) -> bool:
    """Tell if the Owner has not yet approved this part of the plan.

    A draft has no issues, thus STATUS.md must not have its rows.
    """
    return _DRAFT.search(part) is not None


def list_wait_errors(plan: str) -> list[str]:
    """Return one message for each fault in the last column, `Chờ`."""
    waits = {
        row["code"]: re.findall(_CODE, row["waits"])
        for row in _PLAN_ROW.finditer(plan)
    }
    errors = [
        f"{code}: it waits for {other}, which is not in the plan"
        for code, others in waits.items()
        for other in others
        if other not in waits
    ]
    known = {
        code: [other for other in others if other in waits]
        for code, others in waits.items()
    }
    try:
        TopologicalSorter(known).prepare()
    except CycleError as error:
        errors.append(f"a cycle: {' -> '.join(error.args[1])}")
    return errors


def parse_status_rows(status: str) -> list[StatusRow]:
    """Return the rows whose code has a letter, such as `R1-01a`.

    The rows of R0 have another form and are not in the result.

    Raises:
        ValueError: A row does not have the columns of the table.
    """
    return [_parse_row(line) for line in _TRACKED.findall(status)]


def _parse_row(line: str) -> StatusRow:
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    first = _FIRST_CELL.fullmatch(cells[0])
    if first is None or len(cells) != _COLUMNS:
        raise ValueError(f"the row does not have the right form: {line}")
    return StatusRow(
        code=first["code"],
        issue=first["issue"],
        state=cells[1],
        opened=cells[4],
        merged=cells[5],
    )


def list_status_errors(planned: list[str], rows: list[StatusRow]) -> list[str]:
    """Return one message for each difference, or an empty list."""
    tracked = [row.code for row in rows]
    errors = [
        f"{code}: IMP-PSIM-001 has it, STATUS.md does not"
        for code in sorted(set(planned) - set(tracked))
    ]
    errors += [
        f"{code}: STATUS.md has it, IMP-PSIM-001 does not"
        for code in sorted(set(tracked) - set(planned))
    ]
    issues = [row.issue for row in rows]
    errors += [
        f"{name}: it occurs {count} times"
        for names in (planned, tracked, issues)
        for name, count in Counter(names).items()
        if count > 1
    ]
    for row in rows:
        errors += _list_row_errors(row)
    return errors


def _list_row_errors(row: StatusRow) -> list[str]:
    errors = []
    if row.state not in STATES:
        errors.append(f"{row.code}: unknown state {row.state!r}")
    times = [value for value in (row.opened, row.merged) if value != NO_VALUE]
    errors += [
        f"{row.code}: write the time as 2027-01-05 09:30, not {value!r}"
        for value in times
        if not _is_time(value)
    ]
    if row.merged != NO_VALUE and row.opened == NO_VALUE:
        errors.append(f"{row.code}: a merge time needs an open time")
    return errors


def _is_time(value: str) -> bool:
    try:
        # The table is for people and gives all times in Bangkok time.
        parsed = datetime.strptime(value, _TIME_FORMAT)  # noqa: DTZ007
    except ValueError:
        return False
    return parsed.strftime(_TIME_FORMAT) == value
