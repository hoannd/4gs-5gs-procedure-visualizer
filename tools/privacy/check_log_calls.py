#!/usr/bin/env python3
"""Check that no call of the log can write a value of a trace.

A log has a fixed text, and arguments that say nothing about a subscriber,
such as the code of an error (SAD-PSIM-001, B.4.5 and C.9.5). The check knows
the arguments that are safe, and refuses all others.
"""

import argparse
import ast
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Final

TOOL_NAME: Final = "check_log_calls.py"

_LOGGER_NAMES: Final = frozenset({"_LOG", "LOG", "_LOGGER", "log", "logger"})
_LEVELS: Final = frozenset(
    {"debug", "info", "warning", "error", "exception", "critical", "log"}
)
# The last part of a name, such as `code` in `err.code`.
_SAFE_NAMES: Final = frozenset(
    {"PROGRAM", "code", "concurrency", "count", "job_id", "stage"}
)
# These errors come before the program reads a trace: a wrong setting, or a
# server for the login that does not answer.
_SAFE_IN_FILE: Final = frozenset(
    {
        ("psim_api/main.py", "err"),
        ("psim_worker/main.py", "err"),
        ("psim_adapters/oidc_identities_adapter.py", "err"),
    }
)


def list_log_errors(path: str, text: str) -> list[str]:
    """Return one message for each argument that is not known as safe."""
    errors = []
    for call in ast.walk(ast.parse(text)):
        if not isinstance(call, ast.Call) or not _is_log_call(call):
            continue
        for value in _list_values(call):
            if not _is_safe(value, path):
                errors.append(
                    f"{path}:{value.lineno}: a log must not have "
                    f"`{ast.unparse(value)}`, it can hold a value of a trace"
                )
    return errors


def _is_log_call(call: ast.Call) -> bool:
    function = call.func
    if not isinstance(function, ast.Attribute) or function.attr not in _LEVELS:
        return False
    match function.value:
        case ast.Name(id=name) | ast.Attribute(attr=name):
            return name in _LOGGER_NAMES
        case ast.Call(func=ast.Attribute(attr="getLogger")):
            return True
        case _:
            return False


def _list_values(call: ast.Call) -> Iterator[ast.expr]:
    """Return the text, its arguments and the extra fields."""
    yield from call.args
    for keyword in call.keywords:
        # The formatter writes only fixed names of `extra`, and no text of an
        # exception. A dictionary with a name was made in the lines before.
        if keyword.arg == "extra" and isinstance(keyword.value, ast.Dict):
            yield from keyword.value.values


def _is_safe(value: ast.expr, path: str) -> bool:
    match value:
        case ast.Constant():
            return True
        case ast.Attribute(
            value=ast.Call(func=ast.Name(id="type")), attr="__name__"
        ):
            return True
        case ast.Name(id=name) | ast.Attribute(attr=name):
            return name in _SAFE_NAMES or any(
                path.endswith(f"/{file}") and name == safe
                for file, safe in _SAFE_IN_FILE
            )
        case _:
            return False


def run(argv: list[str]) -> int:
    """Check all modules and return 0 for no finding, 1 for a finding."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("directories", type=Path, nargs="+")
    modules = sorted(
        path
        for directory in parser.parse_args(argv).directories
        for path in directory.rglob("*.py")
        if not {"test", "node_modules"}.intersection(path.parts)
    )
    if not modules:
        sys.stderr.write(f"{TOOL_NAME}: no Python module\n")
        return 1
    errors = [
        error
        for path in modules
        for error in list_log_errors(
            path.as_posix(), path.read_text(encoding="utf-8")
        )
    ]
    for error in errors:
        sys.stderr.write(f"{error}\n")
    return 1 if errors else 0


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
