from pathlib import PurePosixPath

from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter


class FakeContentAdapter:
    """Read the builds that a fake store of artifacts has."""

    def __init__(self, artifacts: FakeArtifactsAdapter) -> None:
        self._artifacts = artifacts

    def retrieve(self, content_rev: str, path: PurePosixPath) -> bytes:
        kind, *rest = path.parts
        place = PurePosixPath("publish", kind, content_rev, *rest)
        return self._artifacts.retrieve(place)

    def exists(self, content_rev: str) -> bool:
        place = PurePosixPath("publish", "scenario", content_rev)
        return self._artifacts.exists(place)
