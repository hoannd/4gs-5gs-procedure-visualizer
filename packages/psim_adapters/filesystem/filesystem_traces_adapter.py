"""Trace Vault on a local disk (tree of SAD B.5.5)."""

import shutil
from collections.abc import Sequence
from pathlib import Path, PurePosixPath

from psim_adapters.filesystem.atomic_store import AtomicStore
from psim_core.model.errors import InputDataError, NotFoundError


class FilesystemTracesAdapter:
    """Adapter of ForStoringTraces."""

    def __init__(self, root: Path) -> None:
        """Use the directory of the vault, such as `/data/vault`."""
        self._store = AtomicStore(root)

    def store(
        self, trace_id: str, merged: Path, originals: Sequence[Path]
    ) -> None:
        """Copy the merged file and the uploaded files into the vault."""
        if len({path.name for path in originals}) != len(originals):
            raise InputDataError("two uploaded files have the same name")
        if self.exists(trace_id):
            return
        with self._store.write_directory(PurePosixPath(trace_id)) as directory:
            shutil.copyfile(merged, directory / "merged.pcapng")
            (directory / "original").mkdir()
            for path in originals:
                shutil.copyfile(path, directory / "original" / path.name)
            (directory / "derived").mkdir()

    def store_derived(
        self, trace_id: str, manifest_id: str, derived: Path
    ) -> None:
        """Copy the trace that S3 made under one Decode Manifest."""
        path = _get_derived_path(trace_id, manifest_id)
        if not self.exists(trace_id):
            raise NotFoundError(f"the vault has no trace {trace_id}")
        if self._store.resolve(path).exists():
            return
        self._store.copy_file(path, derived)

    def retrieve(self, trace_id: str) -> Path:
        """Return the merged file. The caller only reads it."""
        return self._get_file(PurePosixPath(trace_id, "merged.pcapng"))

    def retrieve_derived(self, trace_id: str, manifest_id: str) -> Path:
        """Return the derived file. The caller only reads it."""
        return self._get_file(_get_derived_path(trace_id, manifest_id))

    def exists(self, trace_id: str) -> bool:
        """Tell whether the vault has the trace."""
        return self._store.resolve(PurePosixPath(trace_id)).is_dir()

    def remove(self, trace_id: str) -> None:
        """Delete all files of a trace."""
        self._store.remove(PurePosixPath(trace_id))

    def _get_file(self, path: PurePosixPath) -> Path:
        file = self._store.resolve(path)
        if not file.is_file():
            raise NotFoundError(f"the vault has no file {path}")
        return file


def _get_derived_path(trace_id: str, manifest_id: str) -> PurePosixPath:
    return PurePosixPath(trace_id, "derived", f"{manifest_id}.pcapng")
