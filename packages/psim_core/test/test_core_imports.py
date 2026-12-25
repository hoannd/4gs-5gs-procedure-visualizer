import ast
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

CORE = Path(__file__).resolve().parents[1]
# Pydantic has two packages: pydantic and pydantic_core.
ALLOWED = sys.stdlib_module_names | {
    "psim_core",
    "pydantic",
    "pydantic_core",
}
MODULES = [
    path for path in sorted(CORE.rglob("*.py")) if "test" not in path.parts
]


def _list_imported_packages(tree: ast.AST) -> Iterator[str]:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            yield (node.module or "").split(".")[0]


@pytest.mark.parametrize(
    "module",
    [
        pytest.param(path, id=str(path.relative_to(CORE.parent)))
        for path in MODULES
    ],
)
def test_given_core_module_when_imports_read_then_no_framework(
    module: Path,
) -> None:
    tree = ast.parse(module.read_text(encoding="utf-8"))

    assert set(_list_imported_packages(tree)) <= ALLOWED
