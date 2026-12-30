"""The AVP dictionary of pycrate: name, code, vendor and value type."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from pycrate_diameter.Diameter3GPP import TGPPAVPInfos_dict
from pycrate_diameter.DiameterIETF import FMT_LUT_IETF, AVPCodes_dict

_VENDOR_3GPP: Final = 10415
# The codes below this one are those of RADIUS.
_FIRST_CODE: Final = 256


@dataclass(frozen=True, slots=True)
class ReferenceAVP:
    """One AVP. An AVP of the IETF has no vendor."""

    code: int
    vendor_id: int | None
    value_type: str | None


def load_reference() -> Mapping[str, ReferenceAVP]:
    """Return the AVPs by their name in lower case.

    Two AVPs can have one name. The one of the IETF is before the one of
    3GPP, and the one of Diameter is before the one of RADIUS.
    """
    result: dict[str, ReferenceAVP] = {}
    for code, (name, kind) in TGPPAVPInfos_dict.items():
        avp = ReferenceAVP(code, _VENDOR_3GPP, kind.__name__)
        result.setdefault(name.lower(), avp)
    own: dict[str, ReferenceAVP] = {}
    for code in sorted(AVPCodes_dict, key=lambda item: item < _FIRST_CODE):
        kind = FMT_LUT_IETF.get(code)
        avp = ReferenceAVP(code, None, kind.__name__ if kind else None)
        own.setdefault(str(AVPCodes_dict[code]).lower(), avp)
    return result | own
