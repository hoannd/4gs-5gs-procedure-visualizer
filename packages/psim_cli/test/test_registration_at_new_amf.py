"""Tell 5g/11a from 5g/1d with the real signatures, without a trace.

The new AMF decides whether to authenticate the UE (TS 23.502, clause
4.2.2.2.2, step 8). The AMF of the lab always does it, so no lab trace shows
the other case (ADR-PSIM-091).
"""

from pathlib import Path
from typing import Final

import pytest

from psim_adapters.input_files import read_signatures
from psim_core.detection.signature_matcher import find_candidates
from psim_core.detection.ue_history import UEHistory
from psim_core.detection.variant_scores import score_variants
from psim_core.model import MessageRecord
from psim_core.test.signalling_samples import build_message

CONTENT: Final = Path(__file__).resolve().parents[3] / "content"
CONTEXT_TRANSFER: Final = "sbi.Namf_Communication_UEContextTransfer"


def _build_registration(*, asks_old_amf: bool) -> list[MessageRecord]:
    """Build a registration with a 5G-GUTI and without authentication."""
    messages = [
        build_message(1, "ngap.InitialUEMessage", interface="N2"),
        build_message(
            1,
            "nas-5gs.RegistrationRequest",
            interface="N1",
            sub=1,
            parent_sub=0,
            attrs={"reg_type": "initial", "id_type": "5g_guti"},
        ),
        build_message(4, "sbi.Nudm_UECM_Registration", at=0.3, interface="SBI"),
        build_message(5, "nas-5gs.RegistrationAccept", at=0.4, interface="N1"),
        build_message(
            6, "nas-5gs.RegistrationComplete", at=0.5, interface="N1"
        ),
    ]
    if asks_old_amf:
        messages += [
            build_message(2, CONTEXT_TRANSFER, at=0.1, interface="SBI"),
            build_message(
                3,
                f"{CONTEXT_TRANSFER}.response",
                at=0.2,
                interface="SBI",
                cause_class="accept",
            ),
        ]
    return messages


@pytest.mark.parametrize(
    ("asks_old_amf", "variant"), [(True, "5g/11a"), (False, "5g/1d")]
)
def test_given_no_authentication_when_detected_then_old_amf_tells_variant(
    variant: str, *, asks_old_amf: bool
) -> None:
    messages = _build_registration(asks_old_amf=asks_old_amf)
    history = UEHistory(messages, messages[0].ts, messages[0].ts)
    signatures = read_signatures(CONTENT).list_simple()

    (candidate,) = find_candidates(signatures, history)
    (best, score), (_, second), *_ = score_variants(
        candidate, {"N1", "N2", "SBI"}, history
    )

    assert best.variant == variant
    assert score == 1.0 > second
