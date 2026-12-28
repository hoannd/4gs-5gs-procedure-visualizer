"""Log of a container: one JSON object in each line (SAD B.4.5)."""

import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path
from traceback import extract_tb
from typing import Final

# Fields that a call gives with `extra=`.
_EXTRA_FIELDS: Final = ("context", "stage", "trace_id", "job_id")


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
        fields["message"] = record.getMessage()
        if record.exc_info and record.exc_info[0] is not None:
            kind, _, trace = record.exc_info
            fields["exception"] = kind.__name__
            fields["code"] = [
                f"{Path(frame.filename).name}:{frame.lineno}"
                for frame in extract_tb(trace)
            ]
        return json.dumps(fields, ensure_ascii=False)


def configure_logging(level: int = logging.INFO) -> None:
    """Send all log records of the process to stdout as JSON."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    logging.basicConfig(level=level, handlers=[handler], force=True)
