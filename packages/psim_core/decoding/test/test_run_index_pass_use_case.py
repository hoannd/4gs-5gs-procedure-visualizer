from collections.abc import Iterator
from pathlib import Path

import pytest

from psim_core.decoding.usecases.run_index_pass_use_case import (
    RunIndexPassUseCase,
)
from psim_core.model import DecodeManifest, DecodeReport, MessageRecord
from psim_core.model.artifact_paths import get_manifest_directory
from psim_core.model.errors import NotFoundError, ToolError
from psim_core.model.message_record import Transport
from psim_core.model.run_records import (
    DecipherReport,
    DerivedTrace,
    TLSConnectionReport,
    TLSReason,
    TLSState,
)
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.test.catalog_samples import CREATED_AT, TRACE, TRACE_ID
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_message_records_adapter import (
    FakeMessageRecordsAdapter,
)
from psim_core.test.fake_messages_adapter import FakeMessagesAdapter
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.pipeline_samples import PLAIN_MANIFEST, build_records

MANIFEST_ID = PLAIN_MANIFEST.manifest_id
DIRECTORY = get_manifest_directory(TRACE_ID, MANIFEST_ID)
REPORT = DIRECTORY / "decode-report.json"
DECIPHERED = DecipherReport(
    schema_version=1,
    manifest_id=MANIFEST_ID,
    nas=(),
    tls=(),
    derived_trace=DerivedTrace(
        id=TRACE_ID, file=f"derived/{MANIFEST_ID}.pcapng"
    ),
)


class _BrokenDecoder(FakeMessageRecordsAdapter):
    def decode(self, manifest: DecodeManifest) -> Iterator[MessageRecord]:
        yield from super().decode(manifest)
        raise ToolError("the decoder stopped")


@pytest.fixture
def artifacts(tmp_path: Path) -> FakeArtifactsAdapter:
    artifacts = FakeArtifactsAdapter(tmp_path)
    artifacts.store(DIRECTORY / "decipher-report.json", DECIPHERED.to_json())
    return artifacts


def _build(
    decoder: FakeMessageRecordsAdapter, artifacts: FakeArtifactsAdapter
) -> RunIndexPassUseCase:
    entries = FakeCatalogEntriesAdapter()
    entries.store_trace(TRACE)
    entries.store_manifest(PLAIN_MANIFEST, "custodian01", CREATED_AT)
    return RunIndexPassUseCase(
        decoder,
        FakeMessagesAdapter(artifacts),
        entries,
        artifacts,
        RunRecorder(artifacts, FakeTimeAdapter(CREATED_AT), "image"),
    )


def test_given_records_when_run_then_report_has_their_counts(
    artifacts: FakeArtifactsAdapter,
) -> None:
    decoder = FakeMessageRecordsAdapter(build_records())

    result = _build(decoder, artifacts).execute(MANIFEST_ID)

    assert result == (MANIFEST_ID, False)
    report = DecodeReport.from_json(artifacts.retrieve(REPORT))
    assert report.derived_trace == DECIPHERED.derived_trace
    assert report.quality.model_dump() == {
        "frames": TRACE.frame_count,
        "messages": 3,
        "malformed": 1,
    }


def test_given_open_connection_without_message_when_run_then_failed(
    artifacts: FakeArtifactsAdapter,
) -> None:
    client, server = "192.0.2.1:40000", "[2001:db8::2]:443"
    connections = tuple(
        TLSConnectionReport(
            stream=stream, client=client, server=end, state=state
        )
        for stream, (end, state) in enumerate(
            [
                (server, TLSState.DECRYPTED),
                ("192.0.2.2:443", TLSState.DECRYPTED),
                ("192.0.2.3:443", TLSState.CLEARTEXT),
            ]
        )
    )
    artifacts.store(
        DIRECTORY / "decipher-report.json",
        DECIPHERED.model_copy(update={"tls": connections}).to_json(),
    )
    # The server sends the only message.
    message = build_records()[0].model_copy(
        update={
            "transport": Transport.TCP,
            "src_ip": "2001:db8::2",
            "src_port": 443,
            "dst_ip": "192.0.2.1",
            "dst_port": 40000,
        }
    )

    _build(FakeMessageRecordsAdapter([message]), artifacts).execute(MANIFEST_ID)

    report = DecodeReport.from_json(artifacts.retrieve(REPORT))
    assert [(item.state, item.reason) for item in report.tls] == [
        (TLSState.DECRYPTED, None),
        (TLSState.FAILED, TLSReason.VERIFY_FAILED),
        (TLSState.CLEARTEXT, None),
    ]


def test_given_complete_index_when_run_again_then_decoder_does_not_run(
    artifacts: FakeArtifactsAdapter,
) -> None:
    decoder = FakeMessageRecordsAdapter(build_records())
    use_case = _build(decoder, artifacts)
    use_case.execute(MANIFEST_ID)

    assert use_case.execute(MANIFEST_ID) == (MANIFEST_ID, True)
    assert decoder.calls == [MANIFEST_ID]


def test_given_decoder_that_fails_when_run_then_nothing_is_complete(
    artifacts: FakeArtifactsAdapter,
) -> None:
    with pytest.raises(ToolError):
        _build(_BrokenDecoder(build_records()), artifacts).execute(MANIFEST_ID)

    assert not artifacts.exists(REPORT)
    assert not artifacts.exists(DIRECTORY / "index")


def test_given_missing_result_of_s3_when_run_then_not_found(
    tmp_path: Path,
) -> None:
    decoder = FakeMessageRecordsAdapter(build_records())

    with pytest.raises(NotFoundError):
        _build(decoder, FakeArtifactsAdapter(tmp_path)).execute(MANIFEST_ID)
    assert decoder.calls == []
