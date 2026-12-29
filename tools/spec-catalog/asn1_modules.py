"""ASN.1 modules as the objects of pycrate.

pycrate is a library with the licence LGPL. Only the tools use it, and no
package of the product imports it (SAD-PSIM-001, B.6.4).
"""

import contextlib
import importlib
import importlib.util
import io
import re
import tempfile
from collections.abc import Mapping
from pathlib import Path
from types import ModuleType
from typing import Any, Final

from pycrate_asn1c.asnproc import (
    GLOBAL,
    PycrateGenerator,
    compile_text,
    generate_modules,
)

from psim_core.model.errors import PsimError

_CODE: Final = "id-"


class CompilationError(PsimError):
    """The compiler refused the modules of a document."""


class ASN1Modules:
    """The types of all modules of one document, by their names."""

    def __init__(self, module: ModuleType) -> None:
        """Take a Python module that pycrate made."""
        self._classes = {
            _normalize(name): value
            for name, value in vars(module).items()
            if isinstance(value, type) and hasattr(value, "_name_")
        }

    def map_types(self, name: str) -> Mapping[str, Any]:
        """Return the types of one ASN.1 module.

        Raises:
            CompilationError: The document has no such module.
        """
        module = self._get_module(name)
        return {
            item._name: item
            for item in vars(module).values()
            if getattr(item, "_mode", None) == "TYPE"
        }

    def map_codes(self, name: str, kind: str) -> dict[int, str]:
        """Return the name of each code, without the first letters `id-`.

        Raises:
            CompilationError: The document has no such module.
        """
        codes = {}
        for item in vars(self._get_module(name)).values():
            reference = getattr(item, "_typeref", None)
            if (
                getattr(item, "_mode", None) == "VALUE"
                and reference is not None
                and reference.called[-1] == kind
            ):
                codes[item._val] = item._name.removeprefix(_CODE)
        return codes

    def _get_module(self, name: str) -> type:
        try:
            return self._classes[_normalize(name)]
        except KeyError:
            raise CompilationError(f"no ASN.1 module {name}") from None


def _normalize(name: str) -> str:
    return re.sub(r"[^0-9A-Za-z]", "_", name)


def compile_modules(path: Path) -> ASN1Modules:
    """Compile a file with ASN.1 modules.

    pycrate keeps its state in global variables, so one process compiles one
    file at a time.

    Raises:
        CompilationError: The compiler refused the file.
    """
    GLOBAL.clear()
    output = io.StringIO()
    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / "modules.py"
        try:
            with contextlib.redirect_stdout(output):
                compile_text(path.read_text(encoding="utf-8"))
                generate_modules(PycrateGenerator, str(target))
        except Exception as err:
            raise CompilationError(f"{path.name}: {err}") from err
        spec = importlib.util.spec_from_file_location("modules", target)
        if spec is None or spec.loader is None:
            raise CompilationError(f"{path.name}: the result is not Python")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return ASN1Modules(module)


def load_reference(name: str) -> ASN1Modules:
    """Return modules that pycrate has inside, such as `S1AP`."""
    return ASN1Modules(importlib.import_module(f"pycrate_asn1dir.{name}"))
