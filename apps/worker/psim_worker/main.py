"""Entry point of the program `psim-worker`."""

import argparse
import logging
import sys
from functools import partial
from pathlib import Path
from typing import Final

from psim_adapters.filesystem.filesystem_uploads_adapter import (
    FilesystemUploadsAdapter,
)
from psim_adapters.input_files import (
    read_input_file,
    read_link_rules,
    read_signatures,
)
from psim_adapters.json_logging import configure_logging
from psim_adapters.pipeline_factory import (
    build_access_guard,
    build_probe_use_case,
    get_temporary_area,
    get_variable,
    open_approve_use_case,
    open_bind_use_case,
    open_correlate_use_case,
    open_decipher_use_case,
    open_decode_inputs_use_case,
    open_detail_use_case,
    open_detect_use_case,
    open_index_use_case,
    open_ingest_use_case,
    open_publish_use_case,
    open_return_use_case,
    open_set_default_use_case,
    open_withdraw_use_case,
    read_concurrency,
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
from psim_core.access.usecases.check_backup_age_use_case import (
    CheckBackupAgeUseCase,
)
from psim_core.intake.usecases.record_uploader_use_case import (
    RecordUploaderUseCase,
)
from psim_core.intake.usecases.remove_idle_uploads_use_case import (
    RemoveIdleUploadsUseCase,
)
from psim_core.model.artifact_paths import UPLOADS_DIRECTORY
from psim_core.model.errors import PsimError
from psim_core.model.node_type_rules import (
    NODE_TYPE_RULES_FILE,
    NodeTypeRules,
)
from psim_core.model.privacy_rules import PRIVACY_RULES_FILE, PrivacyRules
from psim_core.model.probe_rules import PROBE_RULES_FILE, ProbeRules
from psim_worker.backup_alarm import warn_about_old_backup
from psim_worker.queue import build_app
from psim_worker.stage_runner import StageFactories, StageRunner
from psim_worker.upload_cleaner import remove_idle_uploads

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
    # S5 and S6 read these files again. A fault must stop the start already.
    read_link_rules(content_dir)
    read_signatures(content_dir)
    # The same for S9.
    read_input_file(content_dir / PRIVACY_RULES_FILE, PrivacyRules)
    # A worker that was killed left its files, and they can be large.
    get_temporary_area(data_dir).remove_abandoned()
    concurrency = read_concurrency()
    logging.getLogger(__name__).info(
        "the worker runs up to %d jobs at the same time", concurrency
    )
    url = read_database_url()
    engine = build_engine(url)
    try:
        entries, time = (
            PostgresCatalogEntriesAdapter(engine),
            SystemTimeAdapter(),
        )
        guard = build_access_guard(engine)
        uploads = FilesystemUploadsAdapter(data_dir / UPLOADS_DIRECTORY)
        with open_jobs_adapter(url) as jobs:
            runner = StageRunner(
                uploads=uploads,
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
                    open_decode_inputs=partial(
                        open_decode_inputs_use_case,
                        data_dir,
                        content_dir,
                        rules,
                    ),
                    open_decipher=partial(
                        open_decipher_use_case, data_dir, rules
                    ),
                    open_index=partial(
                        open_index_use_case, data_dir, content_dir
                    ),
                    open_correlate=partial(
                        open_correlate_use_case, data_dir, content_dir
                    ),
                    open_detect=partial(
                        open_detect_use_case, data_dir, content_dir
                    ),
                    open_bind=partial(open_bind_use_case, data_dir),
                    open_detail=partial(
                        open_detail_use_case, data_dir, content_dir
                    ),
                    open_return=partial(open_return_use_case, data_dir),
                    open_approve=partial(
                        open_approve_use_case, data_dir, content_dir
                    ),
                    open_publish=partial(
                        open_publish_use_case, data_dir, content_dir
                    ),
                    open_withdraw=partial(open_withdraw_use_case, data_dir),
                    open_set_default=partial(
                        open_set_default_use_case, data_dir
                    ),
                ),
            )
            backup_age = CheckBackupAgeUseCase(
                PostgresAuditEventsAdapter(engine), time
            )
            app = build_app(
                url,
                runner.execute,
                runner.abandon,
                partial(warn_about_old_backup, backup_age),
                partial(
                    remove_idle_uploads,
                    RemoveIdleUploadsUseCase(uploads, jobs, time),
                ),
            )
            app.run_worker(concurrency=concurrency)
    finally:
        engine.dispose()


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
