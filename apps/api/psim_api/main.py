"""Entry point of the program `psim-api`."""

import argparse
import logging
import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Final

import uvicorn

from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_adapters.json_logging import configure_logging
from psim_adapters.pipeline_factory import get_variable, read_database_url
from psim_adapters.postgres.database import build_engine
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.procrastinate_jobs_adapter import open_jobs_adapter
from psim_api.application import build_application
from psim_api.services import Services
from psim_core.model.artifact_paths import UPLOADS_DIRECTORY
from psim_core.model.errors import InputDataError, PsimError

PROGRAM: Final = "psim-api"
_DEFAULT_LIMIT_GB: Final = "50"


@contextmanager
def open_services() -> Iterator[Services]:
    """Connect to the database, and close the connections at the end.

    Raises:
        InputDataError: A setting is missing or not valid.
    """
    data_dir = Path(get_variable("PSIM_DATA_DIR"))
    limit = _read_upload_limit()
    url = read_database_url()
    engine = build_engine(url)
    try:
        with open_jobs_adapter(url) as jobs:
            yield Services(
                uploads=FilesystemUploadsAdapter(data_dir / UPLOADS_DIRECTORY),
                jobs=jobs,
                entries=PostgresCatalogEntriesAdapter(engine),
                upload_limit=limit,
            )
    finally:
        engine.dispose()


def _read_upload_limit() -> int:
    """Return the largest size of one file in bytes (table G2-3)."""
    text = os.environ.get("PSIM_UPLOAD_MAX_GB") or _DEFAULT_LIMIT_GB
    if not (text.isascii() and text.isdigit() and int(text) > 0):
        raise InputDataError("PSIM_UPLOAD_MAX_GB is not a number above 0")
    return int(text) * 1024**3


def run(argv: list[str]) -> int:
    """Serve the API until a signal stops it. Return the exit code."""
    parser = argparse.ArgumentParser(
        prog=PROGRAM, description=__doc__, allow_abbrev=False
    )
    parser.add_argument("--host", default="127.0.0.1", help="own address")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    configure_logging()
    try:
        # Read the settings here: a server hides the error of a wrong one.
        _read_upload_limit()
        read_database_url()
        get_variable("PSIM_DATA_DIR")
    except PsimError as err:
        logging.getLogger(__name__).critical("%s stops: %s", PROGRAM, err)
        return 1
    uvicorn.run(
        build_application(open_services),
        host=args.host,
        port=args.port,
        log_config=None,
        # The proxy writes the access log.
        access_log=False,
        server_header=False,
    )
    return 0


def main() -> None:
    """Run the program with the arguments of the command line."""
    sys.exit(run(sys.argv[1:]))
