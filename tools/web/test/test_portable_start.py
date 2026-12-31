"""Run the program that opens a portable copy, as its user does."""

import re
import shutil
import subprocess
import sys
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Final

PROGRAM: Final = (
    Path(__file__).parents[3] / "apps" / "web" / "portable" / "start.py"
)


@contextmanager
def _start(directory: Path, port: int) -> Iterator[str]:
    """Give the address that the program writes."""
    program = directory / "start.py"
    shutil.copy(PROGRAM, program)
    with subprocess.Popen(  # noqa: S603
        [sys.executable, program, "--no-browser", f"--port={port}"],
        stdout=subprocess.PIPE,
        text=True,
    ) as process:
        try:
            assert process.stdout
            line = process.stdout.readline()
            match = re.fullmatch(r"PSIM: (http://127\.0\.0\.1:\d+/)\n", line)
            assert match, line
            yield match[1]
        finally:
            process.terminate()


def test_given_copy_when_started_then_files_have_their_type(
    tmp_path: Path,
) -> None:
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("<!doctype html>")
    (site / "a.js").write_text("1")

    with _start(tmp_path, 0) as url:
        with urllib.request.urlopen(f"{url}a.js") as answer:  # noqa: S310
            assert answer.headers["Content-Type"] == "text/javascript"
            assert answer.headers["Cache-Control"] == "no-cache"
        port = int(url.rstrip("/").rpartition(":")[2])
        # A second copy takes a free port.
        with _start(tmp_path, port) as other:
            assert other != url


def test_given_no_site_when_started_then_told_to_unpack(tmp_path: Path) -> None:
    program = tmp_path / "start.py"
    shutil.copy(PROGRAM, program)

    result = subprocess.run(  # noqa: S603
        [sys.executable, program, "--no-browser"],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )

    assert result.returncode == 1
    assert "Unpack the whole ZIP file" in result.stderr
