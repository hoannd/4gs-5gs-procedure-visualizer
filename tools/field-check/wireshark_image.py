"""Run the programs of Wireshark that are in a Docker image."""

import shutil
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

PROGRAM_TIMEOUT_SECONDS: Final = 120

# The directory of the image where the files of the host appear.
WORK_DIR: Final = "/work"


class FieldCheckError(Exception):
    """The check cannot run."""


@dataclass(frozen=True, slots=True)
class Finding:
    """The result of one comparison."""

    subject: str
    want: str
    got: str
    # A difference that a person must see, but that breaks nothing.
    is_only_warning: bool = False

    @property
    def is_ok(self) -> bool:
        """Tell if the image does what the documents say."""
        return self.want == self.got

    @property
    def is_failure(self) -> bool:
        """Tell if the difference stops the check."""
        return not self.is_ok and not self.is_only_warning

    def __str__(self) -> str:
        """Return one line of the report."""
        if self.is_ok:
            return f"ok    {self.subject}: {self.got}"
        mark = "WARN" if self.is_only_warning else "FAIL"
        return f"{mark}  {self.subject}: want {self.want}, got {self.got}"


def write_report(
    tool: str, findings: Sequence[Finding], *, is_short: bool = False
) -> int:
    """Print the findings, return 1 when one is a failure and 0 when not.

    A short report has only the differences.
    """
    for finding in findings:
        if not (is_short and finding.is_ok):
            sys.stdout.write(f"{finding}\n")
    failures = sum(finding.is_failure for finding in findings)
    warnings = sum(not finding.is_ok for finding in findings) - failures
    sys.stdout.write(
        f"{tool}: {len(findings)} checked, {failures} failed, "
        f"{warnings} with a warning\n"
    )
    return 1 if failures else 0


@dataclass(frozen=True, slots=True)
class WiresharkImage:
    """A Docker image with tshark and sharkd."""

    name: str

    def run(
        self,
        command: list[str],
        *,
        files: Path | None = None,
        config_dir: str | None = None,
        stdin: bytes = b"",
    ) -> subprocess.CompletedProcess[bytes]:
        """Run a program of the image and return its result.

        A failure of the program is not an error here, because some checks
        look for one.

        Args:
            command: Program and arguments.
            files: Directory of the host, read-only at WORK_DIR.
            config_dir: Value of WIRESHARK_CONFIG_DIR in the image.
            stdin: Bytes for the standard input.

        Raises:
            FieldCheckError: Docker is missing, or the program did not end.
        """
        docker = shutil.which("docker")
        if docker is None:
            raise FieldCheckError("'docker' is not installed")
        # No network and no writable file system, as in production.
        options = ["--rm", "--interactive", "--network=none", "--read-only"]
        if files is not None:
            options.append(f"--volume={files}:{WORK_DIR}:ro")
        if config_dir is not None:
            options.append(f"--env=WIRESHARK_CONFIG_DIR={config_dir}")
        try:
            return subprocess.run(  # noqa: S603 - fixed programs, no shell
                [docker, "run", *options, self.name, *command],
                capture_output=True,
                check=False,
                input=stdin,
                timeout=PROGRAM_TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired as err:
            raise FieldCheckError(f"{command[0]!r} did not end") from err

    def read(
        self,
        command: list[str],
        *,
        files: Path | None = None,
        config_dir: str | None = None,
        stdin: bytes = b"",
    ) -> str:
        """Run a program that must succeed and return its standard output.

        Raises:
            FieldCheckError: The program failed or did not end.
        """
        result = self.run(
            command, files=files, config_dir=config_dir, stdin=stdin
        )
        if result.returncode != 0:
            message = result.stderr.decode(errors="replace").strip()
            raise FieldCheckError(f"{' '.join(command)!r} failed: {message}")
        # A dissector can name a value with bytes that are not UTF-8.
        return result.stdout.decode(errors="replace")
