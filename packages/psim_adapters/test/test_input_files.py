from pathlib import Path

import pytest

from psim_adapters.input_files import read_link_rules, read_signatures
from psim_core.model.errors import InputDataError

CONTENT = Path(__file__).resolve().parents[3] / "content"
RULE = """\
- rule: number
  kind: shared_value
  left: {adapter: radio, id: number}
  right: {adapter: core, id: number}
  match: [value]
  strength: strong
"""


def test_given_real_content_when_read_then_stages_accept_it() -> None:
    rules, signatures = read_link_rules(CONTENT), read_signatures(CONTENT)

    rules.check()
    families = {item.family for item in signatures.list_simple()}
    assert families == {
        "4g/attach",
        "4g/detach",
        "4g/handover-s1",
        "4g/s1-release",
        "4g/service-request",
        "4g/tau",
        "5g/an-release",
        "5g/deregistration",
        "5g/handover-n2",
        "5g/pdu-session-establishment",
        "5g/registration",
        "5g/registration-update",
        "5g/service-request",
    }


def test_given_other_comment_when_read_then_other_revision(
    tmp_path: Path,
) -> None:
    file = tmp_path / "adapters" / "correlation" / "identity.yaml"
    file.parent.mkdir(parents=True)
    file.write_text(RULE)
    first = read_link_rules(tmp_path)
    file.write_text(f"# note\n{RULE}")

    second = read_link_rules(tmp_path)

    assert first.files == second.files
    assert first.link_rules_rev != second.link_rules_rev


def test_given_no_file_or_wrong_file_when_read_then_error_without_text(
    tmp_path: Path,
) -> None:
    with pytest.raises(InputDataError, match="no YAML files"):
        read_signatures(tmp_path)
    file = tmp_path / "adapters" / "correlation" / "identity.yaml"
    file.parent.mkdir(parents=True)
    file.write_text(RULE.replace("shared_value", "secret-value"))

    with pytest.raises(InputDataError) as caught:
        read_link_rules(tmp_path)

    assert "secret-value" not in str(caught.value)
    assert "identity.yaml" in str(caught.value)
