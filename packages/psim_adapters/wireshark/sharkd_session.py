"""Talk to sharkd, the server program of Wireshark (SAD C.4.4)."""

import json
import subprocess
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from threading import Timer
from typing import Any, Final, Self

from psim_adapters.wireshark.programs import PROFILE_NAME, prepare_environment
from psim_core.model.errors import ToolError

# sharkd reads the whole trace to load it, but one frame is quick.
LOAD_SECONDS: Final = 1800.0
REQUEST_SECONDS: Final = 60.0


class SharkdSession:
    """One process of sharkd that has loaded one trace."""

    def __init__(self, process: subprocess.Popen[str]) -> None:
        """Take a process that waits for requests."""
        self._process = process
        self._request_count = 0

    @classmethod
    @contextmanager
    def open(
        cls,
        trace: Path,
        profile: Mapping[str, bytes],
        command: tuple[str, ...] = ("sharkd",),
    ) -> Iterator[Self]:
        """Start sharkd and load the trace.

        Raises:
            ToolError: sharkd is not installed or cannot read the trace.
        """
        with prepare_environment(profile) as environment:
            try:
                process = subprocess.Popen(  # noqa: S603 - no shell
                    [*command, "-C", PROFILE_NAME],
                    env=environment,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    # It writes a line for each request there. The answer
                    # itself has the reason of a failure.
                    stderr=subprocess.DEVNULL,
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
                    session = cls(process)
                    session.request(
                        "load", LOAD_SECONDS, file=str(trace.resolve())
                    )
                    yield session
                finally:
                    process.kill()

    def request(
        self, method: str, seconds: float = REQUEST_SECONDS, **params: Any
    ) -> dict[str, Any]:
        """Send one request and return its result.

        Raises:
            ToolError: sharkd stopped, was too slow, or refused the request.
        """
        self._request_count += 1
        document = {
            "jsonrpc": "2.0",
            "id": self._request_count,
            "method": method,
            "params": params,
        }
        # The end of the process also ends the wait for the answer.
        timer = Timer(seconds, self._process.kill)
        timer.start()
        try:
            line = self._exchange(json.dumps(document))
        finally:
            timer.cancel()
        try:
            answer = json.loads(line)
        except json.JSONDecodeError as err:
            raise ToolError(f"sharkd gave no answer to {method}") from err
        if answer.get("id") != self._request_count or "result" not in answer:
            reason = answer.get("error", {}).get("message", "unknown reason")
            raise ToolError(f"sharkd refused {method}: {reason}")
        result: dict[str, Any] = answer["result"]
        return result

    def _exchange(self, text: str) -> str:
        assert self._process.stdin is not None  # noqa: S101 - a pipe
        assert self._process.stdout is not None  # noqa: S101 - a pipe
        try:
            self._process.stdin.write(f"{text}\n")
            self._process.stdin.flush()
        except BrokenPipeError:
            return ""
        return self._process.stdout.readline()
