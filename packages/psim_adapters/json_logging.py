"""Log of a container: one JSON object in each line (SAD B.4.5)."""

import json
import logging
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from traceback import extract_tb
from typing import Final

# Fields that a call gives with `extra=`.
_EXTRA_FIELDS: Final = ("context", "stage", "trace_id", "job_id")
# An IMSI, an IMEI or a phone number with its country has so many digits. No
# message of PSIM needs such a number, but one of a library can have it.
_LONG_NUMBER: Final = re.compile(r"(?<![0-9A-Za-z])[0-9]{11,}(?![0-9A-Za-z])")
_HIDDEN_NUMBER: Final = "<number>"


class JSONFormatter(logging.Formatter):
    """Write the fixed fields, and never the text of an exception.

    The text of an exception from a library can hold subscriber data. Its
    class and the lines of the code are enough to find the fault.
    """

    def format(self, record: logging.LogRecord) -> str:
        """Return one line of JSON."""
        fields: dict[str, object] = {
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
        }
        for name in _EXTRA_FIELDS:
            value = getattr(record, name, None)
            if value is not None:
                fields[name] = value
        fields["message"] = _LONG_NUMBER.sub(
            _HIDDEN_NUMBER, _hide_arguments(record)
        )
        if record.exc_info and record.exc_info[0] is not None:
            kind, _, trace = record.exc_info
            fields["exception"] = kind.__name__
            fields["code"] = [
                f"{Path(frame.filename).name}:{frame.lineno}"
                for frame in extract_tb(trace)
            ]
        return json.dumps(fields, ensure_ascii=False)


def _hide_arguments(record: logging.LogRecord) -> str:
    """Return the message without the arguments of a job.

    Procrastinate writes them into its messages. They have the user and the
    nodes of the network, which must not be in a log (table C9-5).
    """
    message = record.getMessage()
    job = getattr(record, "job", None)
    if not isinstance(job, dict) or not job.get("call_string"):
        return message
    name = f"{job.get('task_name')}[{job.get('id')}]"
    return message.replace(job["call_string"], name)


def configure_logging(level: int = logging.INFO) -> None:
    """Send all log records of the process to stdout as JSON."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    logging.basicConfig(level=level, handlers=[handler], force=True)
