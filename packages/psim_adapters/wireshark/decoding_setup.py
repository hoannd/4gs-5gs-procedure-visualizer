"""What the Index pass and the Detail pass get for one Decode Manifest."""

from collections.abc import Mapping
from dataclasses import dataclass

from psim_adapters.wireshark.profile import WiresharkProfile
from psim_adapters.wireshark.programs import (
    KEY_LOG_FILE,
    PROFILE_NAME,
    open_program,
    read_wireshark_version,
)
from psim_core.decoding.decoding_rules import DecodingRules
from psim_core.model.decode_manifest import DecodeManifest
from psim_core.model.errors import ConflictError, InputDataError
from psim_core.model.key_log import join_key_logs
from psim_core.model.vocabulary import KeyKind
from psim_core.ports.for_storing_keys import ForStoringKeys

_FIELD_KIND = "F"
_NAME_COLUMN = 2


@dataclass(frozen=True, slots=True)
class DecodingSetup:
    """The content of this program, with the installed Wireshark."""

    rules: DecodingRules
    profile: WiresharkProfile
    # Without a store, a manifest with a key log is refused.
    keys: ForStoringKeys | None = None

    def build_profile(self, manifest: DecodeManifest) -> dict[str, bytes]:
        """Return the files of the profile for one manifest.

        The manifest names the versions that make the result. With another
        version, the result would be in the place of the wrong inputs.

        Raises:
            ConflictError: The manifest was made with another version of
                Wireshark, of the adapters or of the profile.
            InputDataError: The manifest has a key, and there is no store.
            NotFoundError: The store does not have a key of the manifest.
        """
        inputs = manifest.inputs
        installed = read_wireshark_version()
        if inputs.tools.wireshark.version != installed:
            raise ConflictError(
                "the Decode Manifest is for Wireshark "
                f"{inputs.tools.wireshark.version}, and {installed} is here"
            )
        if inputs.adapter_rev != self.rules.adapter_rev:
            raise ConflictError(
                "the Decode Manifest has other adapters "
                f"({inputs.adapter_rev}) than the content of this program "
                f"({self.rules.adapter_rev})"
            )
        files = self.profile.build_files(inputs.profile)
        key_ids = sorted(
            key.key_id for key in inputs.keys if key.kind is KeyKind.TLS_KEYLOG
        )
        if key_ids:
            if self.keys is None:
                raise InputDataError("this program has no key store")
            files[KEY_LOG_FILE] = join_key_logs(
                tuple(self.keys.retrieve(key_id) for key_id in key_ids)
            )
        return files

    def check(self) -> None:
        """Compare the content with the installed Wireshark (figure C4-1).

        Raises:
            InputDataError: Wireshark does not know a field, or it does not
                take the value of a preference.
        """
        with open_program(["tshark", "-G", "fields"]) as lines:
            known = {
                columns[_NAME_COLUMN]
                for line in lines
                if (columns := line.split("\t"))[0] == _FIELD_KIND
            }
        wanted = {
            name
            for names in self.rules.list_fields().values()
            for name in names
        }
        wanted.update(self.rules.frame_lists.list_fields())
        for protocol in self.rules.dissection.protocols:
            wanted.update(protocol.list_fields())
        if missing := sorted(wanted - known):
            raise InputDataError(
                f"Wireshark does not have the fields {', '.join(missing)}"
            )
        self._check_preferences(self.profile.files)

    def _check_preferences(self, files: Mapping[str, bytes]) -> None:
        command = ("tshark", "-C", PROFILE_NAME, "-G", "currentprefs")
        with open_program(command, profile=files) as lines:
            # A line with # shows a value that is the default.
            pairs = [line.lstrip("#").partition(": ") for line in lines]
        current = {name: value.strip().casefold() for name, _, value in pairs}
        wrong = [
            name
            for name, value in self.profile.list_preferences().items()
            if current.get(name) != value.casefold()
        ]
        if wrong:
            raise InputDataError(
                f"Wireshark does not take the preferences {', '.join(wrong)}"
            )
