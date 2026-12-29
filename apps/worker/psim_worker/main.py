"""Entry point of the program `psim-worker`."""

import argparse
import logging
import os
import sys
from functools import partial
from pathlib import Path
from typing import Final

from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_adapters.input_files import read_input_file
from psim_adapters.json_logging import configure_logging
from psim_adapters.pipeline_factory import (
    build_probe_use_case,
    get_variable,
    open_detail_use_case,
    open_index_use_case,
    open_ingest_use_case,
    read_database_url,
    read_decoding_setup,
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
from psim_core.intake.usecases.record_uploader_use_case import (
    RecordUploaderUseCase,
)
from psim_core.model.artifact_paths import UPLOADS_DIRECTORY
from psim_core.model.errors import InputDataError, PsimError
from psim_core.model.node_type_rules import (
    NODE_TYPE_RULES_FILE,
    NodeTypeRules,
)
from psim_core.model.probe_rules import PROBE_RULES_FILE, ProbeRules
from psim_core.policy.access_guard import AccessGuard
from psim_worker.queue import build_app
from psim_worker.stage_runner import StageFactories, StageRunner

PROGRAM: Final = "psim-worker"


def _run_worker() -> None:
    data_dir = Path(get_variable("PSIM_DATA_DIR"))
    content_dir = Path(get_variable("PSIM_CONTENT_DIR"))
    rules = read_input_file(content_dir / PROBE_RULES_FILE, ProbeRules)
    node_rules = read_input_file(
        content_dir / NODE_TYPE_RULES_FILE, NodeTypeRules
    )
    # Without this check, a wrong field name gives an empty Message Index.
    read_decoding_setup(content_dir).check()
    concurrency = _read_concurrency()
    url = read_database_url()
    engine = build_engine(url)
    try:
        entries, time = (
            PostgresCatalogEntriesAdapter(engine),
            SystemTimeAdapter(),
        )
        guard = AccessGuard(PostgresAuditEventsAdapter(engine), time)
        with open_jobs_adapter(url) as jobs:
            runner = StageRunner(
                uploads=FilesystemUploadsAdapter(data_dir / UPLOADS_DIRECTORY),
                jobs=jobs,
                entries=entries,
                uploaders=RecordUploaderUseCase(entries, guard, time),
                factories=StageFactories(
                    open_ingest=partial(
                        open_ingest_use_case, data_dir, content_dir, rules
                    ),
                    build_probe=partial(
                        build_probe_use_case, data_dir, rules, node_rules
                    ),
                    open_index=partial(
                        open_index_use_case, data_dir, content_dir
                    ),
                    open_detail=partial(
                        open_detail_use_case, data_dir, content_dir
                    ),
                ),
            )
            app = build_app(url, runner.execute, runner.abandon)
            app.run_worker(concurrency=concurrency)
    finally:
        engine.dispose()


def _read_concurrency() -> int:
    """Return the number of parallel jobs (table G2-3)."""
    text = os.environ.get("PSIM_WORKER_CONCURRENCY")
    if not text:
        return max(1, (os.cpu_count() or 1) - 2)
    if not (text.isascii() and text.isdigit() and int(text) > 0):
        raise InputDataError("PSIM_WORKER_CONCURRENCY is not a number above 0")
    return int(text)


def _check_worker() -> int:
    with open_jobs_adapter(read_database_url()) as jobs:
        return 0 if jobs.has_worker() else 1


def run(argv: list[str]) -> int:
    """Run the worker until a signal stops it. Return the exit code."""
    parser = argparse.ArgumentParser(
        prog=PROGRAM, description=__doc__, allow_abbrev=False
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="only tell whether a worker is alive, with exit code 0 or 1",
    )
    check: bool = parser.parse_args(argv).check
    try:
        if check:
            return _check_worker()
        configure_logging()
        _run_worker()
    except PsimError as err:
        logging.getLogger(__name__).critical("%s stops: %s", PROGRAM, err)
        return 1
    return 0


def main() -> None:
    """Run the program with the arguments of the command line."""
    sys.exit(run(sys.argv[1:]))
