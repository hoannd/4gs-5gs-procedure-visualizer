from pathlib import Path

import pytest

from psim_core.decoding.usecases.build_decode_inputs_use_case import (
    BuildDecodeInputsUseCase,
    ManifestSetup,
)
from psim_core.model import DecodeInputs, KeyReference
from psim_core.model.artifact_paths import get_probe_report_path
from psim_core.model.errors import NotFoundError
from psim_core.model.run_records import TLSConnectionReport, TLSState
from psim_core.model.stage_inputs import ProbeInputs
from psim_core.model.vocabulary import KeyKind
from psim_core.test.catalog_samples import TRACE
from psim_core.test.fake_artifacts_adapter import FakeArtifactsAdapter
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.pipeline_samples import INPUTS, PROBE_REPORT, TOPOLOGY
from psim_core.test.probe_samples import RULES

FREE_PORT = "x.port==80,(none)"
KEYS = tuple(
    KeyReference(key_id=key_id, kind=KeyKind.TLS_KEYLOG, scope={})
    for key_id in ("k-1", "k-2")
)


class _World:
    """The use case, with the trace in the catalog."""

    def __init__(self, directory: Path, decode_as: tuple[str, ...]) -> None:
        self.entries = FakeCatalogEntriesAdapter()
        self.entries.store_trace(TRACE)
        for key in KEYS:
            self.entries.store_key_reference(key)
        self._artifacts = FakeArtifactsAdapter(directory)
        setup = ManifestSetup(
            wireshark=INPUTS.tools.wireshark,
            profile=INPUTS.profile.model_copy(update={"decode_as": decode_as}),
            user_plane_filter=INPUTS.user_plane_filter,
            adapter_rev=INPUTS.adapter_rev,
            free_port_rules={80: FREE_PORT, 81: "x.port==81,(none)"},
        )
        self.use_case = BuildDecodeInputsUseCase(
            self.entries, self._artifacts, RULES, setup
        )

    def add_report(
        self,
        state: TLSState = TLSState.CLEARTEXT,
        keys: tuple[KeyReference, ...] = (),
    ) -> None:
        inputs = INPUTS.model_copy(update={"keys": keys})
        probe_inputs = ProbeInputs.from_decode_inputs(
            inputs, RULES.compute_rev()
        )
        connection = TLSConnectionReport(
            stream=0,
            client="192.0.2.1:81",
            server="192.0.2.2:80",
            state=state,
        )
        report = PROBE_REPORT.model_copy(
            update={"inputs": probe_inputs, "tls": (connection,)}
        )
        self._artifacts.store(
            get_probe_report_path(TRACE.trace_id, probe_inputs.compute_key()),
            report.to_json(),
        )


def _build(world: _World, *key_ids: str) -> DecodeInputs:
    return world.use_case.execute(TOPOLOGY, key_ids)


def test_given_trace_when_built_then_inputs_have_its_values(
    tmp_path: Path,
) -> None:
    world = _World(tmp_path, INPUTS.profile.decode_as)
    world.add_report()

    inputs = _build(world)

    assert inputs.trace_class is TRACE.trace_class
    assert inputs.tools.nas_decipher.version == "none"
    # The other values are those of a manifest that a person wrote.
    tools = INPUTS.tools.model_copy(
        update={"nas_decipher": inputs.tools.nas_decipher}
    )
    assert inputs == INPUTS.model_copy(update={"tools": tools})


def test_given_keys_when_built_then_inputs_have_kind_and_scope(
    tmp_path: Path,
) -> None:
    world = _World(tmp_path, ())
    world.add_report(keys=KEYS)

    assert _build(world, "k-2", "k-1", "k-2").keys == KEYS


@pytest.mark.parametrize(
    ("state", "declared", "expected"),
    [
        (TLSState.CLEARTEXT, (), ()),
        (TLSState.DECRYPTED, (), (FREE_PORT,)),
        (TLSState.NO_SECRET, ("x.port==8,a",), ("x.port==8,a", FREE_PORT)),
        # A person knows the port better than the report.
        (TLSState.DECRYPTED, ("x.port==80,a",), ("x.port==80,a",)),
    ],
)
def test_given_port_of_profile_when_tls_is_on_it_then_port_is_free(
    state: TLSState,
    declared: tuple[str, ...],
    expected: tuple[str, ...],
    tmp_path: Path,
) -> None:
    world = _World(tmp_path, declared)
    world.add_report(state)

    assert _build(world).profile.decode_as == expected


def test_given_missing_entry_when_built_then_not_found(tmp_path: Path) -> None:
    world = _World(tmp_path, ())
    world.add_report()

    with pytest.raises(NotFoundError, match="k-3"):
        _build(world, "k-3")
    # S2 did not run with this key.
    with pytest.raises(NotFoundError, match="psim probe"):
        _build(world, "k-1")
