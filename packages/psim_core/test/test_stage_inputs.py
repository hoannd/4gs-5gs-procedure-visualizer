import pytest
from pydantic import ValidationError

from psim_core.model import KeyReference
from psim_core.model.stage_inputs import (
    CapturedFile,
    DecipherInputs,
    IngestInputs,
    ProbeInputs,
)
from psim_core.model.vocabulary import KeyKind
from psim_core.test.catalog_samples import MANIFEST

FILTER = "drop-gpdu-keep-end-marker"
FIRST = CapturedFile(capture_point="s1-mme", sha256="b" * 64, clock_offset_ns=0)
SECOND = CapturedFile(capture_point="s11", sha256="a" * 64, clock_offset_ns=0)
INPUTS = MANIFEST.inputs
KEY = KeyReference(key_id="k-0099", kind=KeyKind.KAMF, scope={})


def _build_ingest_key(*files: CapturedFile, rule: str = FILTER) -> str:
    return IngestInputs(files=files, user_plane_filter=rule).compute_key()


def test_given_other_upload_order_when_key_computed_then_same_key() -> None:
    assert _build_ingest_key(FIRST, SECOND) == _build_ingest_key(SECOND, FIRST)


def test_given_files_when_listed_then_order_is_point_then_hash() -> None:
    third = FIRST.model_copy(update={"sha256": "0" * 64})
    inputs = IngestInputs(
        files=(SECOND, FIRST, third), user_plane_filter=FILTER
    )

    assert inputs.list_files() == (third, FIRST, SECOND)


@pytest.mark.parametrize(
    "change",
    [{"capture_point": "s6a"}, {"sha256": "c" * 64}, {"clock_offset_ns": -5}],
)
def test_given_changed_file_when_ingest_key_computed_then_other_key(
    change: dict[str, object],
) -> None:
    changed = FIRST.model_copy(update=change)

    assert _build_ingest_key(changed) != _build_ingest_key(FIRST)


def test_given_other_filter_when_ingest_key_computed_then_other_key() -> None:
    assert _build_ingest_key(FIRST, rule="none") != _build_ingest_key(FIRST)


def test_given_no_file_when_ingest_inputs_built_then_refused() -> None:
    with pytest.raises(ValidationError):
        IngestInputs(files=(), user_plane_filter=FILTER)


def test_given_key_log_when_probe_key_computed_then_only_order_is_free() -> (
    None
):
    def build_key(*key_ids: str) -> str:
        return ProbeInputs(
            trace_id=INPUTS.trace_id,
            wireshark=INPUTS.tools.wireshark,
            key_ids=key_ids,
            rules_rev="1" * 12,
            engine_rev=1,
        ).compute_key()

    assert build_key("k-1", "k-2") == build_key("k-2", "k-1")
    assert build_key("k-1") != build_key()


def test_given_manifest_when_probe_inputs_built_then_only_key_logs_stay() -> (
    None
):
    inputs = ProbeInputs.from_decode_inputs(INPUTS, "1" * 12)

    # The example of the SAD has a KAMF, k-0012, and a key log, k-0013.
    assert inputs.key_ids == ("k-0013",)
    assert inputs.wireshark == INPUTS.tools.wireshark


@pytest.mark.parametrize("change", [{"rules_rev": "2" * 12}, {"engine_rev": 2}])
def test_given_other_rules_or_code_when_probe_key_computed_then_other_key(
    change: dict[str, object],
) -> None:
    inputs = ProbeInputs.from_decode_inputs(INPUTS, "1" * 12)

    changed = inputs.model_copy(update=change)

    assert changed.compute_key() != inputs.compute_key()


@pytest.mark.parametrize(
    "change",
    [
        {"adapter_rev": "0" * 12},
        {"topology_rev": "0" * 12},
        {"keys": tuple(reversed(INPUTS.keys))},
    ],
)
def test_given_change_after_s3_when_decipher_key_computed_then_same_key(
    change: dict[str, object],
) -> None:
    changed = INPUTS.model_copy(update=change)

    assert (
        DecipherInputs.from_decode_inputs(changed).compute_key()
        == DecipherInputs.from_decode_inputs(INPUTS).compute_key()
    )


@pytest.mark.parametrize(
    "change",
    [
        {"trace_id": f"sha256:{'0' * 64}"},
        {"keys": (*INPUTS.keys, KEY)},
        {"tools": INPUTS.tools.model_copy(update={"engine_rev": 99})},
    ],
)
def test_given_change_of_s3_when_decipher_key_computed_then_other_key(
    change: dict[str, object],
) -> None:
    changed = INPUTS.model_copy(update=change)

    assert (
        DecipherInputs.from_decode_inputs(changed).compute_key()
        != DecipherInputs.from_decode_inputs(INPUTS).compute_key()
    )
