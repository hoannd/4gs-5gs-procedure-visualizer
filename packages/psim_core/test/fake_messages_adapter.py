from collections.abc import Iterable, Iterator

from psim_core.model import DecodeManifest, MessageKey, MessageRecord
from psim_core.model.artifact_paths import get_index_directory
from psim_core.ports.for_storing_artifacts import ForStoringArtifacts


class FakeMessagesAdapter:
    """Keep the Message Index as one JSON file for each message."""

    def __init__(self, artifacts: ForStoringArtifacts) -> None:
        self._artifacts = artifacts

    def store(
        self, manifest: DecodeManifest, records: Iterable[MessageRecord]
    ) -> int:
        path = get_index_directory(
            manifest.inputs.trace_id, manifest.manifest_id
        )
        count = 0
        with self._artifacts.store_directory(path) as directory:
            for record in sorted(records, key=lambda r: (r.frame, r.sub)):
                name = f"part-{count:04}.json"
                (directory / name).write_bytes(record.to_json())
                count += 1
        return count

    def retrieve(
        self,
        manifest: DecodeManifest,
        keys: Iterable[MessageKey] | None = None,
    ) -> Iterator[MessageRecord]:
        path = get_index_directory(
            manifest.inputs.trace_id, manifest.manifest_id
        )
        wanted = None if keys is None else set(keys)
        directory = self._artifacts.retrieve_directory(path)
        for file in sorted(directory.iterdir()):
            record = MessageRecord.from_json(file.read_bytes())
            if wanted is None or record.key in wanted:
                yield record
