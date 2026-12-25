from collections.abc import Iterable, Iterator

from psim_core.model import DecodeManifest, MessageDetail, MessageKey
from psim_core.test.sad_contract import load_json_example


class FakeMessageDetailsAdapter:
    """Return the message detail of the SAD under each key."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, list[MessageKey]]] = []

    def decode(
        self, manifest: DecodeManifest, keys: Iterable[MessageKey]
    ) -> Iterator[MessageDetail]:
        requested = list(keys)
        self.calls.append((manifest.manifest_id, requested))
        document = load_json_example("Z02", "tree")
        for key in requested:
            yield MessageDetail.from_document(document | {"key": key})
