from pathlib import Path

import pytest

from work_package_status import (
    is_draft,
    list_planned_codes,
    list_status_errors,
    list_wait_errors,
    parse_status_rows,
)

ROOT = Path(__file__).parents[3]
PLAN_PARTS = "docs/design/IMP-PSIM-001/1_*_Work_package_cua_R*.md"
STATUS_FILE = "docs/plans/STATUS.md"

PLAN = "| R1-01a | C | One | x | y | — |\n| R1-01b | C | Two | x | y | — |\n"
ROW_A = (
    "| R1-01a One (`PSIM-78`) | Xong | `chore/PSIM-78-start-r1` | #175 "
    "| 2026-12-29 15:20 | 2026-12-29 16:00 | 1 | 0 |\n"
)
ROW_B = "| R1-01b Two (`PSIM-79`) | Chưa bắt đầu | — | — | — | — | — | — |\n"


def _list_errors(status: str) -> list[str]:
    return list_status_errors(
        list_planned_codes(PLAN), parse_status_rows(status)
    )


def _read_parts() -> list[str]:
    return [path.read_text("utf-8") for path in sorted(ROOT.glob(PLAN_PARTS))]


def test_given_repository_when_waits_checked_then_no_fault() -> None:
    plan = "\n".join(_read_parts())
    codes = list_planned_codes(plan)

    assert len(codes) == len(set(codes))
    assert list_wait_errors(plan) == []


def test_given_draft_part_when_read_then_draft() -> None:
    assert is_draft("| Field | Value |\n| Status | Draft |\n")


def test_given_approved_part_when_read_then_not_draft() -> None:
    assert not is_draft("| Field | Value |\n| Status | Approved |\n")


@pytest.mark.parametrize(
    ("wait", "want"),
    [
        pytest.param(
            "R1-01c, PD-05",
            "R1-01a: it waits for R1-01c, which is not in the plan",
            id="unknown",
        ),
        pytest.param("R1-01b", "a cycle: ", id="cycle"),
    ],
)
def test_given_wrong_wait_when_checked_then_reported(
    wait: str, want: str
) -> None:
    plan = f"| R1-01a | x | {wait} |\n| R1-01b | x | R1-01a |\n"

    (error,) = list_wait_errors(plan)

    assert error.startswith(want)


def test_given_repository_when_compared_then_no_difference() -> None:
    plan = "\n".join(part for part in _read_parts() if not is_draft(part))
    status = (ROOT / STATUS_FILE).read_text("utf-8")

    planned = list_planned_codes(plan)

    assert planned
    assert list_status_errors(planned, parse_status_rows(status)) == []


def test_given_equal_codes_when_compared_then_no_error() -> None:
    assert _list_errors(ROW_A + ROW_B) == []


def test_given_row_of_r0_when_parsed_then_ignored() -> None:
    assert parse_status_rows("| R0-01 Repo (`PSIM-9`) | Xong |\n") == []


@pytest.mark.parametrize(
    ("status", "want"),
    [
        pytest.param(ROW_A, "R1-01b: IMP-PSIM-001 has it", id="absent"),
        pytest.param(
            ROW_A + ROW_B + ROW_B.replace("01b", "01c").replace("79", "80"),
            "R1-01c: STATUS.md has it",
            id="extra",
        ),
        pytest.param(
            ROW_A + ROW_B + ROW_B.replace("79", "80"),
            "R1-01b: it occurs 2 times",
            id="code-twice",
        ),
        pytest.param(
            ROW_A + ROW_B.replace("79", "78"),
            "PSIM-78: it occurs 2 times",
            id="issue-twice",
        ),
        pytest.param(
            ROW_A.replace("Xong", "Gần xong") + ROW_B,
            "R1-01a: unknown state",
            id="state",
        ),
        pytest.param(
            ROW_A.replace("29 15:20", "29 3:20") + ROW_B,
            "R1-01a: write the time as",
            id="time",
        ),
        pytest.param(
            ROW_A.replace("2026-12-29 15:20", "—") + ROW_B,
            "R1-01a: a merge time needs an open time",
            id="merge-without-open",
        ),
    ],
)
def test_given_one_fault_when_compared_then_reported(
    status: str, want: str
) -> None:
    (error,) = _list_errors(status)

    assert error.startswith(want)


@pytest.mark.parametrize(
    "row",
    [
        pytest.param(ROW_B.replace(" (`PSIM-79`)", ""), id="no-issue"),
        pytest.param(ROW_B.replace("| — | — |\n", "|\n"), id="few-columns"),
    ],
)
def test_given_row_of_wrong_form_when_parsed_then_error(row: str) -> None:
    with pytest.raises(ValueError, match="right form"):
        parse_status_rows(row)
