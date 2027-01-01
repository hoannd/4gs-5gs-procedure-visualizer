"""Each row of table G3-2 has a test that carries its name."""

import ast
from collections.abc import Iterator
from typing import Final

from psim_core.test.sad_contract import SAD, load_sad_table

GOLDEN_TESTS: Final = SAD.parents[2] / "packages/psim_cli/test/golden"
# The MCP server comes in R2, and so do its two rows (IMP-PSIM-001, part 1.13).
LATER_ROWS: Final = {"Riêng tư ở MCP", "Stdout của MCP"}


def test_given_table_g3_2_when_tests_listed_then_each_row_has_one() -> None:
    table = {row["Bất biến"] for row in load_sad_table("G03", "Bảng G3-2")}

    assert table > LATER_ROWS
    assert set(_list_tested_rows()) == table - LATER_ROWS


def _list_tested_rows() -> Iterator[str]:
    """Return the row in each `@pytest.mark.invariant(...)` of a test."""
    for path in GOLDEN_TESTS.glob("it_*.py"):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if not isinstance(node, ast.FunctionDef):
                continue
            for mark in node.decorator_list:
                if (
                    isinstance(mark, ast.Call)
                    and ast.unparse(mark.func) == "pytest.mark.invariant"
                ):
                    (row,) = mark.args
                    yield ast.literal_eval(row)
