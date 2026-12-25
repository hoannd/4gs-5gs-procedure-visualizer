import json
from collections.abc import Sequence
from pathlib import Path, PurePosixPath
from typing import Any

from pydantic import JsonValue
from ruamel.yaml import YAML

from psim_core.authoring.source_document import SourceDocument
from psim_core.model.errors import NotFoundError

EXAMPLE = Path(__file__).resolve().parents[3] / "test/content/example"


def load_example_content() -> dict[str, Any]:
    """Return the data of each file of the example, by its path."""
    loader = YAML(typ="safe")
    return {
        path.relative_to(EXAMPLE).as_posix(): json.loads(
            json.dumps(loader.load(path.read_text(encoding="utf-8")))
        )
        for path in EXAMPLE.rglob("*.yaml")
    }


class FakeContentSourcesAdapter:
    """Keep the data of the files in memory. Every line number is 1."""

    def __init__(self, files: dict[str, JsonValue]) -> None:
        self.files = files

    def list_paths(self) -> Sequence[PurePosixPath]:
        return sorted(map(PurePosixPath, self.files))

    def retrieve(self, path: PurePosixPath) -> SourceDocument:
        try:
            return SourceDocument(path, self.files[str(path)])
        except KeyError:
            raise NotFoundError(f"no content file {path}") from None
