from pathlib import Path

import pytest

from psim_adapters.input_files import read_adapter_files
from psim_adapters.wireshark.profile import WiresharkProfile
from psim_core.model.errors import ConflictError, InputDataError

CONTENT = Path(__file__).resolve().parents[3] / "content"
RULE = "tcp.port==8080,http2"


def test_given_profile_when_described_then_values_of_table_c4_2() -> None:
    block = WiresharkProfile.load(CONTENT).describe([RULE, RULE])

    # ADR-PSIM-002: only 5GS reads on after a ciphered header.
    assert block.preferences["nas-eps.null_decipher"] == "FALSE"
    assert block.preferences["nas-5gs.null_decipher"] == "TRUE"
    assert block.preferences["gtp.dissect_tpdu_as"] == "None"
    assert len(block.preferences) == 17
    assert block.decode_as == (RULE,)


def test_given_other_file_when_described_then_other_hash() -> None:
    profile = WiresharkProfile.load(CONTENT)
    changed = WiresharkProfile({**profile.files, "disabled_protos": b"quic\n"})

    assert changed.describe().hash != profile.describe().hash
    with pytest.raises(ConflictError):
        changed.build_files(profile.describe())


@pytest.mark.parametrize(
    "rule", ["8080,http2", "tcp.port==x,http2", f"{RULE}\ndecode", ""]
)
def test_given_wrong_rule_when_described_then_refused(rule: str) -> None:
    with pytest.raises(InputDataError, match="Decode As"):
        WiresharkProfile.load(CONTENT).describe([rule])


def test_given_no_profile_when_loaded_then_refused(tmp_path: Path) -> None:
    with pytest.raises(InputDataError, match="preferences"):
        WiresharkProfile.load(tmp_path)


def test_given_adapters_when_read_then_only_files_of_adapter_rev(
    tmp_path: Path,
) -> None:
    names = ["s1.yaml", "sbi/paths.yaml", "privacy.yaml", "correlation/a.yaml"]
    names.append("frame-lists.yaml")
    for name in names:
        path = tmp_path / "adapters" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"a: 1\n")

    assert set(read_adapter_files(tmp_path)) == {"s1.yaml", "sbi/paths.yaml"}
    with pytest.raises(InputDataError, match="no adapter files"):
        read_adapter_files(tmp_path / "adapters")


def test_given_port_of_profile_when_freed_then_later_entry_wins() -> None:
    profile = WiresharkProfile.load(CONTENT)

    assert profile.list_free_port_rules() == {7777: "tcp.port==7777,(none)"}
    assert profile.describe(["tcp.port==7777,(none)"]).decode_as == (
        "tcp.port==7777,(none)",
    )
