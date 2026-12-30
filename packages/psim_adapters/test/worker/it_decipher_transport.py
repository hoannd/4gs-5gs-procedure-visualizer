"""Compare S3 on the SCTP frames of a trace with S3 on all its frames."""

import struct
from collections.abc import Iterator, Sequence
from pathlib import Path

import pytest

from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.test.capture_files import (
    IP_IN_IP,
    build_ciphered_nas,
    build_ipv4,
    build_ngap_downlink,
    build_ngap_fragments,
    build_ngap_frame,
    build_pcapng,
    build_security_mode_command,
    build_udp,
    split_ipv4,
)
from psim_adapters.test.worker.golden_traces import ROOT, RULES
from psim_adapters.wireshark.part_decoding import DecodingProcesses
from psim_adapters.wireshark.pcapng_derived_traces_adapter import (
    PcapngDerivedTracesAdapter,
)
from psim_adapters.wireshark.tshark_probe_frames_adapter import (
    TsharkProbeFramesAdapter,
)
from psim_core.decoding.ports.for_decoding_probe_frames import ProbeFrame
from psim_core.decoding.probe_analysis import build_probe_report
from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.model.artifact_paths import (
    DECIPHER_REPORT_FILE,
    get_manifest_directory,
    get_probe_report_path,
)
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.run_records import DecipherReport
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.trace_reports import Transport
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.test.catalog_samples import CREATED_AT, TRACE, TRACE_ID
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.fake_time_adapter import FakeTimeAdapter
from psim_core.test.pipeline_samples import INPUTS, TOPOLOGY

pytestmark = pytest.mark.integration

GOLDEN = sorted((ROOT / "test/golden").rglob("*.pcapng"))
VXLAN_PORT = 4789
NOISE = build_ipv4("192.0.2.7", "192.0.2.8", build_udp(4000, 9, b"noise"))
COMMAND = build_ngap_frame(
    [build_ngap_downlink(1, build_security_mode_command(0, algorithms=0x02))]
)


class _Decoder(TsharkProbeFramesAdapter):
    """Note the wanted transports. It can read all frames in any case."""

    def __init__(self, processes: DecodingProcesses, *, is_whole: bool) -> None:
        super().__init__(processes)
        self._is_whole = is_whole
        self.transports: list[Transport | None] = []

    def decode(
        self,
        trace: Path,
        rules: ProbeRules,
        more_fields: Sequence[str] = (),
        key_log: bytes | None = None,
        transport: Transport | None = None,
    ) -> Iterator[ProbeFrame]:
        self.transports.append(transport)
        chosen = None if self._is_whole else transport
        return super().decode(trace, rules, more_fields, key_log, chosen)


def _decipher(
    trace: Path, directory: Path, *, is_whole: bool = False
) -> tuple[bytes, DecipherReport, list[Transport | None]]:
    """Run S2 and S3, and return the derived trace and the report."""
    area = TemporaryArea(directory / "temporary")
    processes = DecodingProcesses(1, area)
    probe_inputs = ProbeInputs.from_decode_inputs(INPUTS, RULES.compute_rev())
    report = build_probe_report(
        probe_inputs,
        RULES,
        TsharkProbeFramesAdapter(processes).decode(trace, RULES),
        {},
    )
    traces = FilesystemTracesAdapter(directory / "vault")
    traces.store(TRACE_ID, trace, [])
    entries = FakeCatalogEntriesAdapter()
    entries.store_trace(TRACE)
    (directory / "artifacts").mkdir(parents=True)
    artifacts = FakeArtifactsAdapter(directory / "artifacts")
    artifacts.store(
        get_probe_report_path(TRACE_ID, probe_inputs.compute_key()),
        report.to_json(),
    )
    time = FakeTimeAdapter(CREATED_AT)
    decoder = _Decoder(processes, is_whole=is_whole)
    manifest_id = (
        DecipherTraceUseCase(
            decoder,
            PcapngDerivedTracesAdapter(area),
            traces,
            entries,
            artifacts,
            time,
            RunRecorder(artifacts, time, "image"),
            RULES,
        )
        .execute(INPUTS, TOPOLOGY, "custodian01")
        .identifier
    )
    path = get_manifest_directory(TRACE_ID, manifest_id) / DECIPHER_REPORT_FILE
    return (
        traces.retrieve_derived(TRACE_ID, manifest_id).read_bytes(),
        DecipherReport.from_json(artifacts.retrieve(path)),
        decoder.transports,
    )


def _cipher(sequence: int) -> bytes:
    return build_ngap_downlink(1, build_ciphered_nas(sequence))


def _put_in_ip(packet: bytes) -> bytes:
    return build_ipv4("10.0.0.1", "10.0.0.2", packet, IP_IN_IP)


def _put_in_vxlan(packet: bytes) -> bytes:
    header = struct.pack(">II", 0x08000000, 1 << 8) + bytes(12) + b"\x08\x00"
    return build_ipv4(
        "10.0.0.1", "10.0.0.2", build_udp(4000, VXLAN_PORT, header + packet)
    )


@pytest.mark.parametrize(
    "trace", GOLDEN, ids=lambda path: str(path.parent.relative_to(ROOT))
)
def test_given_golden_trace_when_deciphered_then_same_bytes(
    trace: Path, tmp_path: Path
) -> None:
    whole = _decipher(trace, tmp_path / "whole", is_whole=True)
    found = _decipher(trace, tmp_path / "sctp")

    assert found[:2] == whole[:2]
    # The two traces with a real algorithm have nothing that S3 can open.
    assert found[2] == ([] if "ciphered" in trace.name else [Transport.SCTP])


@pytest.mark.parametrize(
    ("packets", "opened", "transports"),
    [
        pytest.param(
            [
                NOISE,
                COMMAND,
                NOISE,
                *split_ipv4(build_ngap_frame([_cipher(1)], tsn=2), 24),
                NOISE,
                build_ngap_frame([_cipher(2), _cipher(3)], tsn=3),
                *build_ngap_fragments(_cipher(4), tsn=5),
            ],
            4,
            [Transport.SCTP],
            id="fragments",
        ),
        pytest.param(
            [
                NOISE,
                *map(
                    _put_in_ip,
                    [COMMAND, build_ngap_frame([_cipher(1)], tsn=2)],
                ),
            ],
            1,
            [Transport.SCTP, None],
            id="ip_tunnel",
        ),
        pytest.param(
            [
                NOISE,
                *map(
                    _put_in_vxlan,
                    [COMMAND, build_ngap_frame([_cipher(1)], tsn=2)],
                ),
            ],
            1,
            [Transport.SCTP, None],
            id="udp_tunnel",
        ),
        pytest.param(
            [
                COMMAND,
                build_ngap_frame([_cipher(1)], tsn=2),
                _put_in_vxlan(build_ngap_frame([_cipher(2)], tsn=3)),
                _put_in_ip(build_ngap_frame([_cipher(3)], tsn=4)),
            ],
            # In UDP, the frame has the addresses of the tunnel, so its message
            # has no context and stays closed.
            2,
            [Transport.SCTP, None],
            id="part_in_tunnel",
        ),
    ],
)
def test_given_packets_when_deciphered_then_same_bytes(
    packets: list[bytes],
    opened: int,
    transports: list[Transport | None],
    tmp_path: Path,
) -> None:
    trace = tmp_path / "trace.pcapng"
    trace.write_bytes(build_pcapng(packets))

    whole = _decipher(trace, tmp_path / "whole", is_whole=True)
    found = _decipher(trace, tmp_path / "sctp")

    assert found[:2] == whole[:2]
    assert found[2] == transports
    (context,) = found[1].nas
    assert context.deciphered == opened
