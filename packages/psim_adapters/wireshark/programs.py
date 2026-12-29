"""Run a program of Wireshark in a fixed environment (SAD C.4.1).

The programs are only in the image of the worker. Nothing goes through a
shell, and no setting of the user who runs PSIM has an effect.
"""

import os
import re
import subprocess
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile
from typing import Final

from psim_core.model.errors import ToolError

PROFILE_NAME: Final = "psim"
# A file of the profile with the secrets of TLS connections (C.3.6). Its name
# is for PSIM only: a preference tells Wireshark where the file is.
KEY_LOG_FILE: Final = "sslkeylog.txt"
_PREFERENCES_FILE: Final = "preferences"

_VERSION: Final = re.compile(r"\(Wireshark\) ([0-9]+\.[0-9]+\.[0-9]+)")


class ProgramError(ToolError):
    """A program ended with an error code."""


@contextmanager
def prepare_environment(
    profile: Mapping[str, bytes] | None = None,
) -> Iterator[dict[str, str]]:
    """Give the environment of a program, with settings of its own.

    Only the user of this process can read the directory of the settings,
    and it goes away with the program. In production it is in the memory
    (`/tmp` is a tmpfs), so a key log is never on a disk outside the store.

    Args:
        profile: Files of the profile `psim`. The program needs the option
            `-C psim` to read them.
    """
    with TemporaryDirectory(prefix="psim-wireshark-") as settings:
        directory = Path(settings, "profiles", PROFILE_NAME)
        directory.mkdir(parents=True)
        for name, content in (profile or {}).items():
            (directory / name).write_bytes(content)
        if profile and KEY_LOG_FILE in profile:
            with (directory / _PREFERENCES_FILE).open("ab") as preferences:
                path = directory / KEY_LOG_FILE
                preferences.write(f"\ntls.keylog_file: {path}\n".encode())
        yield {
            "PATH": os.environ.get("PATH", os.defpath),
            "LD_LIBRARY_PATH": os.environ.get("LD_LIBRARY_PATH", ""),
            "LC_ALL": "C",
            "TZ": "UTC",
            "HOME": settings,
            "WIRESHARK_CONFIG_DIR": settings,
        }


@contextmanager
def open_program(
    command: Sequence[str],
    *,
    directory: Path | None = None,
    profile: Mapping[str, bytes] | None = None,
) -> Iterator[Iterator[str]]:
    """Run a program and give the lines that it writes.

    Args:
        command: Name of the program and its arguments.
        directory: Working directory of the program.
        profile: Files of the profile `psim`, for the option `-C psim`.

    Raises:
        ProgramError: The program ended with an error code.
        ToolError: The program is not installed.
    """
    # stderr goes to a file: a full pipe would stop the program for ever.
    with (
        prepare_environment(profile) as environment,
        TemporaryFile() as errors,
    ):
        try:
            process = subprocess.Popen(  # noqa: S603 - fixed programs, no shell
                command,
                cwd=directory,
                env=environment,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=errors,
                # A dissector can show bytes that are not UTF-8.
                encoding="utf-8",
                errors="replace",
            )
        except FileNotFoundError as err:
            raise ToolError(
                f"{command[0]} is not installed, "
                "run this stage in the image of the worker"
            ) from err
        with process:
            try:
                yield iter(process.stdout or ())
            except BaseException:
                process.kill()
                raise
        if process.returncode != 0:
            errors.seek(0)
            text = errors.read().decode(errors="replace")
            message = "; ".join(line.strip() for line in text.splitlines())
            raise ProgramError(
                f"{command[0]} failed: "
                f"{message or f'exit code {process.returncode}'}"
            )


def run_program(
    command: Sequence[str], *, directory: Path | None = None
) -> str:
    """Run a program to its end and return what it writes.

    Raises:
        ProgramError: The program ended with an error code.
        ToolError: The program is not installed.
    """
    with open_program(command, directory=directory) as lines:
        return "".join(lines)


def read_wireshark_version() -> str:
    """Return the version of the installed tshark, such as `4.6.11`.

    Raises:
        ToolError: tshark is not installed, or its answer is not clear.
    """
    output = run_program(["tshark", "--version"])
    match = _VERSION.search(output)
    if match is None:
        raise ToolError("tshark does not tell its version")
    return match[1]
