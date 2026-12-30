"""Test what S8 answers before it starts sharkd."""

from pathlib import Path
from typing import Any

import pytest

from psim_adapters.wireshark.sharkd_message_details_adapter import (
    SharkdMessageDetailsAdapter,
)
from psim_core.model.errors import NotFoundError
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.pipeline_samples import PLAIN_MANIFEST
from psim_core.test.signalling_samples import build_message


def test_given_copy_when_decoded_then_error_names_the_field(
    tmp_path: Path,
) -> None:
    index = FakeMessagesAdapter(FakeArtifactsAdapter(tmp_path))
    index.store(
        PLAIN_MANIFEST,
        [
            build_message(1, "radio.Ask"),
            build_message(2, "radio.Ask", dup_of="1.0"),
        ],
    )
    unused: Any = None
    adapter = SharkdMessageDetailsAdapter(
        unused, unused, index, unused, unused, unused
    )

    with pytest.raises(NotFoundError, match=r"2\.0 is a copy .* dup_of"):
        list(adapter.decode(PLAIN_MANIFEST, ["1.0", "2.0"]))
