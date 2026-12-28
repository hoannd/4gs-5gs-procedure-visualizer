import pytest

from psim_core.decoding.usecases.build_decode_inputs_use_case import (
    BuildDecodeInputsUseCase,
    DecodingSetup,
)
from psim_core.model.errors import NotFoundError
from psim_core.test.catalog_samples import TRACE
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)
from psim_core.test.pipeline_samples import INPUTS, TOPOLOGY

SETUP = DecodingSetup(
    wireshark=INPUTS.tools.wireshark,
    profile=INPUTS.profile,
    user_plane_filter=INPUTS.user_plane_filter,
    adapter_rev=INPUTS.adapter_rev,
)


def test_given_trace_when_built_then_inputs_have_its_values() -> None:
    entries = FakeCatalogEntriesAdapter()
    entries.store_trace(TRACE)

    inputs = BuildDecodeInputsUseCase(entries, SETUP).execute(TOPOLOGY)

    assert inputs.trace_class is TRACE.trace_class
    assert inputs.tools.nas_decipher.version == "none"
    # The other values are those of a manifest that a person wrote.
    tools = INPUTS.tools.model_copy(
        update={"nas_decipher": inputs.tools.nas_decipher}
    )
    assert inputs == INPUTS.model_copy(update={"tools": tools})


def test_given_unknown_trace_when_built_then_not_found() -> None:
    with pytest.raises(NotFoundError):
        BuildDecodeInputsUseCase(FakeCatalogEntriesAdapter(), SETUP).execute(
            TOPOLOGY
        )
