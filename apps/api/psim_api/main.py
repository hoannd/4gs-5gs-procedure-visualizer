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

from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.duckdb_timelines_adapter import DuckDBTimelinesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_adapters.json_logging import configure_logging
from psim_adapters.oidc_identities_adapter import (
    ClosedIdentitiesAdapter,
    OIDCIdentitiesAdapter,
    OIDCSettings,
)
from psim_adapters.pipeline_factory import (
    build_access_guard,
    get_variable,
    read_database_url,
    read_four_eyes,
)
from psim_adapters.postgres.database import build_engine
from psim_adapters.postgres.postgres_audit_events_adapter import (
    PostgresAuditEventsAdapter,
)
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.procrastinate_jobs_adapter import open_jobs_adapter
from psim_adapters.system_time_adapter import SystemTimeAdapter
from psim_api.application import build_application
from psim_api.services import Services
from psim_core.access.ports.for_validating_identities import (
    ForValidatingIdentities,
)
from psim_core.model.artifact_paths import UPLOADS_DIRECTORY
from psim_core.model.errors import InputDataError, PsimError
from psim_core.policy.repeated_requests import RepeatedRequests
from psim_core.policy.request_rates import (
    JOB_LIMIT,
    REQUEST_LIMIT,
    RequestRates,
)

PROGRAM: Final = "psim-api"
_DEFAULT_LIMIT_GB: Final = "50"
_DEFAULT_AUDIENCE: Final = "psim-api"
_DEFAULT_ROLES_CLAIM: Final = "psim_roles"


@contextmanager
def open_services() -> Iterator[Services]:
    """Connect to the database, and close the connections at the end.

    Raises:
        InputDataError: A setting is missing or not valid.
    """
    data_dir = Path(get_variable("PSIM_DATA_DIR"))
    limit = _read_upload_limit()
    url = read_database_url()
    identities = _build_identities()
    engine = build_engine(url)
    try:
        events = PostgresAuditEventsAdapter(engine)
        artifacts = FilesystemArtifactsAdapter(data_dir)
        time = SystemTimeAdapter()
        with open_jobs_adapter(url) as jobs:
            yield Services(
                uploads=FilesystemUploadsAdapter(data_dir / UPLOADS_DIRECTORY),
                jobs=jobs,
                entries=PostgresCatalogEntriesAdapter(engine),
                identities=identities,
                events=events,
                guard=build_access_guard(engine),
                time=time,
                artifacts=artifacts,
                index=DuckDBMessagesAdapter(artifacts),
                timelines=DuckDBTimelinesAdapter(artifacts),
                content=FilesystemContentAdapter(data_dir),
                upload_limit=limit,
                rates=RequestRates(time, REQUEST_LIMIT),
                repeats=RepeatedRequests(jobs, RequestRates(time, JOB_LIMIT)),
            )
    finally:
        engine.dispose()


def _read_upload_limit() -> int:
    """Return the largest size of one file in bytes (table G2-3)."""
    text = os.environ.get("PSIM_UPLOAD_MAX_GB") or _DEFAULT_LIMIT_GB
    if not (text.isascii() and text.isdigit() and int(text) > 0):
        raise InputDataError("PSIM_UPLOAD_MAX_GB is not a number above 0")
    return int(text) * 1024**3


def _build_identities() -> ForValidatingIdentities:
    """Return the check of the tokens, from the settings of the installation.

    An installation can start before it has an OIDC server. Nobody can use
    its API then, but people see the published packs.
    """
    issuer = os.environ.get("PSIM_OIDC_ISSUER")
    if not issuer:
        logging.getLogger(__name__).warning(
            "PSIM_OIDC_ISSUER is not set, so the API refuses each user"
        )
        return ClosedIdentitiesAdapter()
    return OIDCIdentitiesAdapter(
        OIDCSettings(
            issuer=issuer,
            audience=os.environ.get("PSIM_OIDC_AUDIENCE") or _DEFAULT_AUDIENCE,
            jwks_url=get_variable("PSIM_OIDC_JWKS_URL"),
            roles_claim=os.environ.get("PSIM_OIDC_ROLES_CLAIM")
            or _DEFAULT_ROLES_CLAIM,
        )
    )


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
        _build_identities()
        read_four_eyes()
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
