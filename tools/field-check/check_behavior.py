#!/usr/bin/env python3
"""Repeat the behaviour checks of SAD-PSIM-001, chapters C.3 and C.4.

Each check decodes a small synthetic trace and compares the result with the
statement in the SAD. The numbers in the report are the SAD sections.
"""

import argparse
import json
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import sample_packets as sample
from wireshark_image import (
    WORK_DIR,
    FieldCheckError,
    Finding,
    WiresharkImage,
    write_report,
)

TOOL_NAME: Final = "check_behavior.py"

AGGREGATOR: Final = "\x1f"
PROFILE_DIR: Final = "config"
EPS_NULL_DECIPHER: Final = "nas-eps.null_decipher"
FGS_NULL_DECIPHER: Final = "nas-5gs.null_decipher"

# Payloads that start like a NAS message, but are not one: the first two
# bytes are those of an Attach accept, the others are random.
_LOOKS_LIKE_NAS: Final = bytes.fromhex("0742") + sample.CIPHERED_BYTES


def build_traces() -> dict[str, bytes]:
    """Return the content of each synthetic trace, by file name."""
    plain_eps = sample.EPS_ATTACH_REJECT
    request = sample.REGISTRATION_REQUEST
    ciphered = sample.CIPHERED_BYTES
    eps_payloads = {
        "eps_ciphered_plain": sample.protect_eps_nas(2, plain_eps),
        "eps_ciphered_random": sample.protect_eps_nas(2, ciphered),
        "eps_ciphered_like_nas": sample.protect_eps_nas(2, _LOOKS_LIKE_NAS),
        "eps_relabelled": sample.protect_eps_nas(1, plain_eps),
    }
    fgs_payloads = {
        "container_plain": sample.protect_5gs_nas(
            1, sample.build_security_mode_complete(request)
        ),
        "container_random": sample.protect_5gs_nas(
            1, sample.build_security_mode_complete(ciphered)
        ),
        "fgs_ciphered_plain": sample.protect_5gs_nas(2, request),
        "fgs_relabelled": sample.protect_5gs_nas(1, request),
    }
    frames = {
        name: [
            sample.build_sctp_frame(
                sample.S1AP_PORT, [sample.build_s1ap_downlink(nas)]
            )
        ]
        for name, nas in eps_payloads.items()
    }
    frames |= {
        name: [
            sample.build_sctp_frame(
                sample.NGAP_PORT, [sample.build_ngap_downlink(nas)]
            )
        ]
        for name, nas in fgs_payloads.items()
    }
    plain_message = sample.build_s1ap_downlink(plain_eps)
    ciphered_message = sample.build_s1ap_downlink(
        eps_payloads["eps_ciphered_random"]
    )
    frames["two_plain_chunks"] = [
        sample.build_sctp_frame(sample.S1AP_PORT, [plain_message] * 2)
    ]
    frames["plain_and_ciphered_chunk"] = [
        sample.build_sctp_frame(
            sample.S1AP_PORT, [plain_message, ciphered_message]
        )
    ]
    frames["fragments"] = sample.build_fragmented_frames(
        sample.S1AP_PORT, plain_message
    )
    return {
        f"{name}.pcap": sample.build_pcap(content)
        for name, content in frames.items()
    }


@dataclass(frozen=True, slots=True)
class Prober:
    """Runs the programs on the synthetic traces."""

    image: WiresharkImage
    files: Path

    def read_fields(
        self,
        trace: str,
        fields: list[str],
        *options: str,
        preferences: Mapping[str, str] | None = None,
        config_dir: str | None = None,
    ) -> list[list[str]]:
        """Return the values of the fields, one list for each frame."""
        output = self.image.read(
            [
                "tshark",
                "-n",
                f"-r{WORK_DIR}/{trace}.pcap",
                "-Tfields",
                "-Eoccurrence=a",
                f"-Eaggregator={AGGREGATOR}",
                *(f"-e{field}" for field in fields),
                *(f"-o{k}:{v}" for k, v in (preferences or {}).items()),
                *options,
            ],
            files=self.files,
            config_dir=config_dir,
        )
        return [line.split("\t") for line in output.splitlines()]

    def read_frame(self, trace: str, number: int, *options: str) -> str:
        """Return the answer of sharkd for one frame, as JSON text.

        Without options, sharkd needs "-" to read its standard input.
        """
        requests = (
            ("load", {"file": f"{WORK_DIR}/{trace}.pcap"}),
            ("frame", {"frame": number, "proto": True, "bytes": True}),
        )
        output = self.image.read(
            ["sharkd", *(options or ("-",))],
            files=self.files,
            config_dir=f"{WORK_DIR}/{PROFILE_DIR}",
            stdin="".join(
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": i,
                        "method": name,
                        "params": params,
                    }
                )
                + "\n"
                for i, (name, params) in enumerate(requests, start=1)
            ).encode(),
        )
        return output.splitlines()[-1]


def check_null_decipher(prober: Prober) -> list[Finding]:
    """Section C.3.2: Wireshark guesses when null_decipher is on."""
    field = "nas-eps.nas_msg_emm_type"
    cases = (
        ("eps_ciphered_plain", "FALSE", ""),
        ("eps_ciphered_random", "TRUE", ""),
        ("eps_ciphered_like_nas", "TRUE", "0x42"),
        ("eps_relabelled", "FALSE", "0x44"),
    )
    return [
        Finding(
            f"C.3.2 {trace}, null_decipher {value}, message type",
            repr(want),
            repr(
                prober.read_fields(
                    trace, [field], preferences={EPS_NULL_DECIPHER: value}
                )[0][0]
            ),
        )
        for trace, value, want in cases
    ]


def check_container(prober: Prober) -> list[Finding]:
    """Table C3-6: the NAS message container of 5GS.

    The pinned version reads a container only when null_decipher is on. Then it
    also reads each message that is still ciphered (ADR-PSIM-002).
    """
    field = "nas-5gs.mm.message_type"
    cases = (
        ("container_plain", "FALSE", ["0x5e"]),
        ("container_plain", "TRUE", ["0x5e", "0x41"]),
        ("fgs_ciphered_plain", "FALSE", [""]),
        ("fgs_ciphered_plain", "TRUE", ["0x41"]),
        ("fgs_relabelled", "FALSE", ["0x41"]),
        ("fgs_relabelled", "TRUE", ["0x41"]),
    )
    findings = [
        Finding(
            f"Table C3-6 {trace}, null_decipher {value}, message types",
            repr(want),
            repr(
                prober.read_fields(
                    trace, [field], preferences={FGS_NULL_DECIPHER: value}
                )[0][0].split(AGGREGATOR)
            ),
        )
        for trace, value, want in cases
    ]
    # Random bytes are no message, so each `proto` more is a wrong subtree.
    for value, want in (("FALSE", "1"), ("TRUE", "2")):
        (protocols,) = prober.read_fields(
            "container_random",
            ["nas-5gs"],
            preferences={FGS_NULL_DECIPHER: value},
        )[0]
        findings.append(
            Finding(
                f"Table C3-6 container_random, null_decipher {value}, "
                "NAS-5GS trees",
                want,
                str(len(protocols.split(AGGREGATOR))),
            )
        )
    return findings


def check_two_chunks(prober: Prober) -> list[Finding]:
    """Sections C.4.3 and C.4.5: one frame with two DATA chunks."""
    nas_type = "nas-eps.nas_msg_emm_type"
    protocols, types = prober.read_fields(
        "two_plain_chunks", ["frame.protocols", nas_type]
    )[0]
    codes, single_type = prober.read_fields(
        "plain_and_ciphered_chunk",
        ["s1ap.procedureCode", nas_type],
        preferences={EPS_NULL_DECIPHER: "FALSE"},
    )[0]
    output = prober.image.read(
        ["tshark", "-n", f"-r{WORK_DIR}/two_plain_chunks.pcap", "-Tpdml"],
        files=prober.files,
    )
    # The input is our own trace, so the XML is safe to read.
    protos = ET.fromstring(output).findall(".//proto[@name='s1ap']")  # noqa: S314
    positions = [int(proto.attrib["pos"]) for proto in protos]
    return [
        Finding(
            "C.4.3 frame.protocols of two chunks",
            "eth:ethertype:ip:sctp:s1ap:nas-eps:s1ap:nas-eps",
            protocols,
        ),
        Finding(
            "C.4.3 aggregator U+001F",
            repr(AGGREGATOR.join(["0x44"] * 2)),
            repr(types),
        ),
        Finding(
            "C.4.5 one value is lost: codes, NAS types",
            "2, 1",
            f"{len(codes.split(AGGREGATOR))}, "
            f"{len(single_type.split(AGGREGATOR))}",
        ),
        Finding(
            "C.4.5 PDML has one proto for each PDU, at two positions",
            "2",
            str(len(set(positions))),
        ),
    ]


def check_two_passes(prober: Prober) -> list[Finding]:
    """Section C.4.3: only the second pass knows a later frame."""
    field = ["sctp.reassembled_in"]
    one_pass = prober.read_fields("fragments", field)
    two_passes = prober.read_fields("fragments", field, "-2")
    trace = (prober.files / "fragments.pcap").read_bytes()
    on_pipe = prober.image.run(["tshark", "-2", "-r-"], stdin=trace)
    return [
        Finding("C.4.3 reassembled_in, one pass", "''", repr(one_pass[0][0])),
        Finding("C.4.3 reassembled_in, -2", "'2'", repr(two_passes[0][0])),
        Finding(
            "C.10.3 tshark refuses -2 on a pipe",
            "True",
            str(on_pipe.returncode != 0),
        ),
    ]


def check_profile(prober: Prober) -> list[Finding]:
    """Section C.4.1: tshark and sharkd read the profile psim."""
    trace = "eps_ciphered_plain"
    config_dir = f"{WORK_DIR}/{PROFILE_DIR}"
    field = ["nas-eps.nas_msg_emm_type"]
    marker = '"nas-eps.nas_msg_emm_type"'
    return [
        Finding(
            "C.4.1 tshark: message type without and with -C psim",
            "['0x44', '']",
            str(
                [
                    prober.read_fields(
                        trace, field, *options, config_dir=config_dir
                    )[0][0]
                    for options in ((), ("-Cpsim",))
                ]
            ),
        ),
        Finding(
            "C.4.1 sharkd: message type without and with -C psim",
            "[True, False]",
            str(
                [
                    marker in prober.read_frame(trace, 1, *options)
                    for options in ((), ("-C", "psim"))
                ]
            ),
        ),
    ]


def check_sharkd_answer(prober: Prober) -> list[Finding]:
    """Table C4-3: the keys in the answer of sharkd."""
    answer = json.loads(prober.read_frame("fragments", 2))["result"]
    node_keys: set[str] = set()
    nodes = list(answer["tree"])
    while nodes:
        node = nodes.pop()
        node_keys |= node.keys()
        nodes += node.get("n", [])
    return [
        Finding(
            f"Table C4-3 key {key!r} of {place}",
            "present",
            "present" if key in keys else "absent",
        )
        for place, keys, names in (
            ("the answer", answer.keys(), ("tree", "bytes", "ds", "fol")),
            ("a node", node_keys, ("l", "h", "t", "f", "fn", "n", "g")),
        )
        for key in names
    ]


def check_options(prober: Prober) -> list[Finding]:
    """Sections C.3 and C.4: options that the design uses."""
    trace = f"{WORK_DIR}/two_plain_chunks.pcap"
    tshark = ["tshark", "-n", f"-r{trace}"]
    key = "00" * 16
    commands = {
        "C.4.6 tshark --disable-protocol": [
            *tshark,
            "--disable-protocol",
            "udp",
        ],
        "C.3.6 editcap --discard-all-secrets": [
            "editcap",
            "--discard-all-secrets",
            trace,
            "-",
        ],
        "C.3.8 ikev2_decryption_table": [
            *tshark,
            "-o",
            # Bytes have no quotes, names have them.
            "uat:ikev2_decryption_table:0102030405060708,1112131415161718,"
            f"{key},{key},"
            '"AES-CBC-128 [RFC3602]",,,"NONE [RFC4306]"',
        ],
        "C.3.8 esp_sa": [
            *tshark,
            "-o",
            'uat:esp_sa:"IPv4","192.0.2.1","192.0.2.2","0x00000001","NULL",'
            '"","NULL","","32-bit"',
        ],
    }
    findings = []
    for subject, command in commands.items():
        result = prober.image.run(command, files=prober.files)
        message = result.stderr.decode(errors="replace").strip()
        got = "accepted" if result.returncode == 0 else message
        findings.append(Finding(subject, "accepted", got))
    return findings


CHECKS: Final[tuple[Callable[[Prober], list[Finding]], ...]] = (
    check_null_decipher,
    check_container,
    check_two_chunks,
    check_two_passes,
    check_profile,
    check_sharkd_answer,
    check_options,
)


def write_files(directory: Path) -> None:
    """Write the traces and a configuration with the profile psim."""
    for name, content in build_traces().items():
        (directory / name).write_bytes(content)
    profile = directory / PROFILE_DIR / "profiles" / "psim"
    profile.mkdir(parents=True)
    (profile / "preferences").write_text(
        f"{EPS_NULL_DECIPHER}: FALSE\n", encoding="utf-8"
    )
    # The image runs as another user, who must read the directory.
    directory.chmod(0o755)


def run(argv: list[str]) -> int:
    """Print all findings, return 0 when all agree and 1 when not."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--image", required=True)
    options = parser.parse_args(argv)
    try:
        with tempfile.TemporaryDirectory() as directory:
            files = Path(directory)
            write_files(files)
            prober = Prober(WiresharkImage(options.image), files)
            findings = [f for check in CHECKS for f in check(prober)]
    except FieldCheckError as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    return write_report(TOOL_NAME, findings)


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
