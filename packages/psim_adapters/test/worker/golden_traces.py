"""Lab traces of test/golden, with what a person wrote about them."""

from pathlib import Path
from typing import Any

from ruamel.yaml import YAML

from psim_adapters.filesystem.filesystem_content_sources_adapter import (
    parse_content,
)
from psim_core.model.probe_rules import PROBE_RULES_FILE, ProbeRules

ROOT = Path(__file__).resolve().parents[4]
TRACE_4G = ROOT / "test/golden/lab/4g/3a/lab-4g-3a.pcapng"
TRACE_5G = ROOT / "test/golden/lab/5g/3a/lab-5g-3a.pcapng"
TRACE_TLS = ROOT / "test/golden/long/5g/sbi-tls/lab-5g-sbi-tls.pcapng"
KEY_LOG = TRACE_TLS.parent / "keys/sslkeylog.txt"
RULES = ProbeRules.from_document(
    parse_content((ROOT / "content" / PROBE_RULES_FILE).read_bytes())[0]
)


def load_checklist(trace: Path) -> Any:
    """Return the checklist beside a trace."""
    text = (trace.parent / "checklist.yaml").read_text(encoding="utf-8")
    return YAML(typ="safe").load(text)
