#!/usr/bin/env python3
"""Compare the installed versions with the pinned versions.

The pinned versions are in deploy/versions.env. Wireshark is checked inside
the image worker-dev, because the decoding uses only that Wireshark. A build
of the right version can still decode in another way when an optional library
is missing (IMP-PSIM-001, table 11). So the libraries are checked too.
"""

import argparse
import re
import shutil
import subprocess
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

TOOL_NAME: Final = "check_environment.py"

PROGRAM_TIMEOUT_SECONDS: Final = 60

WIRESHARK_PROGRAMS: Final = (
    "tshark",
    "sharkd",
    "dumpcap",
    "editcap",
    "mergecap",
    "capinfos",
)

# Only these two programs decode, so only they need the libraries.
DECODING_PROGRAMS: Final = ("tshark", "sharkd")

# Name for the reader, and name in the output of `tshark --version`.
NEEDED_LIBRARIES: Final[Mapping[str, str]] = {
    "libgcrypt": "Gcrypt",
    "nghttp2": "nghttp2",
    "zlib": "zlib",
    "brotli": "brotli",
    "libxml2": "libxml2",
    "PCRE2": "PCRE2",
}

_VERSION = re.compile(r"\d+(?:\.\d+)+")
_COMPILED_WITH = re.compile(
    r"^Compile-time info:$.*?^ With:$(?P<libraries>.*?)(?:^ Without:$|^$)",
    re.DOTALL | re.MULTILINE,
)
_LIBRARY = re.compile(r"(?<!\S)\+(\S+)")


class DoctorError(Exception):
    """A version cannot be read."""


@dataclass(frozen=True, slots=True)
class Finding:
    """The result of one comparison."""

    subject: str
    want: str
    got: str

    @property
    def is_ok(self) -> bool:
        """Tell if the installed value is the pinned value."""
        return self.want == self.got


def parse_versions(text: str) -> dict[str, str]:
    """Return the values of a file with one NAME=value on each line."""
    versions = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, separator, value = line.partition("=")
        if not separator:
            raise DoctorError(f"no '=' in the line {line!r}")
        versions[name] = value
    return versions


def get_version(output: str) -> str:
    """Return the first version number in the output of a program."""
    first_line = output.partition("\n")[0]
    match = _VERSION.search(first_line)
    if match is None:
        raise DoctorError(f"no version in {first_line!r}")
    return match[0]


def list_libraries(output: str) -> set[str]:
    """Return the libraries that a Wireshark program was compiled with.

    The section "Runtime info" is not used: it does not show libxml2.
    """
    match = _COMPILED_WITH.search(output)
    if match is None:
        raise DoctorError("the program does not list its libraries")
    return set(_LIBRARY.findall(match["libraries"]))


def check_libraries(program: str, output: str) -> list[Finding]:
    """Compare the libraries of a program with the needed libraries."""
    libraries = list_libraries(output)
    return [
        Finding(
            f"{program}: {name}",
            "present",
            "present" if key in libraries else "missing",
        )
        for name, key in NEEDED_LIBRARIES.items()
    ]


def run_program(command: list[str]) -> str:
    """Run a program and return its standard output."""
    program = shutil.which(command[0])
    if program is None:
        raise DoctorError(f"{command[0]!r} is not installed")
    try:
        result = subprocess.run(  # noqa: S603 - fixed programs, no shell
            [program, *command[1:]],
            capture_output=True,
            check=True,
            text=True,
            timeout=PROGRAM_TIMEOUT_SECONDS,
        )
    except subprocess.CalledProcessError as err:
        raise DoctorError(
            f"{' '.join(command)!r} failed: {err.stderr.strip()}"
        ) from err
    except subprocess.TimeoutExpired as err:
        raise DoctorError(f"{' '.join(command)!r} did not end") from err
    return result.stdout


def get_series(version: str) -> str:
    """Return the first two numbers, such as "3.14" of "3.14.6"."""
    return ".".join(version.split(".")[:2])


def check_host(versions: Mapping[str, str]) -> list[Finding]:
    """Compare the programs that run directly on this machine."""
    # uv picks the patch release of Python, so only the series is fixed here.
    python = ".".join(map(str, sys.version_info[:2]))
    return [
        Finding("python", get_series(versions["PYTHON_VERSION"]), python),
        Finding(
            "node",
            versions["NODE_VERSION"],
            get_version(run_program(["node", "--version"])),
        ),
    ]


def check_image(versions: Mapping[str, str], image: str) -> list[Finding]:
    """Compare the programs in the image worker-dev."""
    # No network and no writable file system, as in production.
    in_image = ["docker", "run", "--rm", "--network=none", "--read-only", image]
    findings = [
        Finding(
            "worker-dev: python",
            versions["PYTHON_VERSION"],
            get_version(run_program([*in_image, "python3", "--version"])),
        )
    ]
    for program in WIRESHARK_PROGRAMS:
        output = run_program([*in_image, program, "--version"])
        findings.append(
            Finding(
                f"worker-dev: {program}",
                versions["WIRESHARK_VERSION"],
                get_version(output),
            )
        )
        if program in DECODING_PROGRAMS:
            findings += check_libraries(f"worker-dev: {program}", output)
    return findings


def run(argv: list[str]) -> int:
    """Print all comparisons, return 0 when they agree and 1 when not."""
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--versions", type=Path, required=True)
    parser.add_argument("--image", required=True)
    options = parser.parse_args(argv)
    try:
        versions = parse_versions(options.versions.read_text(encoding="utf-8"))
        run_program(["docker", "info"])
        try:
            run_program(["docker", "image", "inspect", options.image])
        except DoctorError as err:
            raise DoctorError(
                f"no image {options.image!r}, run `make image-worker-dev`"
            ) from err
        findings = [
            *check_host(versions),
            *check_image(versions, options.image),
        ]
    except DoctorError as err:
        sys.stderr.write(f"{TOOL_NAME}: {err}\n")
        return 1
    for finding in findings:
        sys.stdout.write(
            f"{'ok  ' if finding.is_ok else 'FAIL'}  {finding.subject:<32}"
            f"  want {finding.want:<8}  got {finding.got}\n"
        )
    return 0 if all(finding.is_ok for finding in findings) else 1


def main() -> int:
    """Run the tool with the arguments of the command line."""
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
