"""Build the use cases with the adapters of a normal installation."""

import os
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from functools import cache
from pathlib import Path
from typing import Final, NamedTuple

from sqlalchemy import Engine, make_url
from sqlalchemy.exc import ArgumentError

from psim_adapters.duckdb_instances_adapter import DuckDBInstancesAdapter
from psim_adapters.duckdb_messages_adapter import DuckDBMessagesAdapter
from psim_adapters.duckdb_timelines_adapter import DuckDBTimelinesAdapter
from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_backups_adapter import (
    FilesystemBackupsAdapter,
)
from psim_adapters.filesystem.filesystem_content_adapter import (
    FilesystemContentAdapter,
)
from psim_adapters.filesystem.filesystem_keys_adapter import (
    FilesystemKeysAdapter,
)
from psim_adapters.filesystem.filesystem_pseudonym_secrets_adapter import (
    FilesystemPseudonymSecretsAdapter,
)
from psim_adapters.filesystem.filesystem_spec_entries_adapter import (
    FilesystemSpecEntriesAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.filesystem.temporary_area import TemporaryArea
from psim_adapters.filesystem.zip_portable_copies_adapter import (
    ZipPortableCopiesAdapter,
)
from psim_adapters.input_files import (
    read_adapter_files,
    read_decoding_rules,
    read_input_file,
    read_link_rules,
    read_signatures,
)
from psim_adapters.machine_memory import read_memory_bytes
from psim_adapters.postgres.accounts import (
    API_ACCOUNT,
    WORKER_ACCOUNT,
    Account,
)
from psim_adapters.postgres.database import build_engine
from psim_adapters.postgres.postgres_audit_events_adapter import (
    PostgresAuditEventsAdapter,
)
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.postgres.postgres_reviewer_adapter import (
    PostgresReviewerAdapter,
)
from psim_adapters.procrastinate_jobs_adapter import open_jobs_adapter
from psim_adapters.system_time_adapter import SystemTimeAdapter
from psim_adapters.wireshark.decoding_setup import DecodingSetup
from psim_adapters.wireshark.part_decoding import DecodingProcesses
from psim_adapters.wireshark.pcapng_derived_traces_adapter import (
    PcapngDerivedTracesAdapter,
)
from psim_adapters.wireshark.profile import WiresharkProfile
from psim_adapters.wireshark.programs import read_wireshark_version
from psim_adapters.wireshark.sharkd_message_details_adapter import (
    SharkdMessageDetailsAdapter,
)
from psim_adapters.wireshark.trace_cut import TraceCutter
from psim_adapters.wireshark.tshark_message_records_adapter import (
    TsharkMessageRecordsAdapter,
)
from psim_adapters.wireshark.tshark_probe_frames_adapter import (
    TsharkProbeFramesAdapter,
)
from psim_adapters.wireshark.wireshark_captures_adapter import (
    WiresharkCapturesAdapter,
)
from psim_core.access.usecases.back_up_data_use_case import (
    BackUpDataUseCase,
)
from psim_core.access.usecases.change_reviewer_use_case import (
    ChangeReviewerUseCase,
)
from psim_core.access.usecases.check_backup_age_use_case import (
    CheckBackupAgeUseCase,
)
from psim_core.access.usecases.check_restored_data_use_case import (
    CheckRestoredDataUseCase,
    RestoredStores,
)
from psim_core.access.usecases.restore_files_use_case import (
    RestoreFilesUseCase,
)
from psim_core.access.usecases.verify_audit_log_use_case import (
    VerifyAuditLogUseCase,
)
from psim_core.binding.usecases.bind_instance_use_case import (
    BindInstanceUseCase,
)
from psim_core.correlation.usecases.correlate_messages_use_case import (
    CorrelateMessagesUseCase,
)
from psim_core.correlation.usecases.retrieve_node_timelines_use_case import (
    RetrieveNodeTimelinesUseCase,
)
from psim_core.decoding.spec_matcher import SpecMatcher
from psim_core.decoding.usecases.build_decode_inputs_use_case import (
    BuildDecodeInputsUseCase,
    ManifestSetup,
)
from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.decoding.usecases.run_detail_pass_use_case import (
    RunDetailPassUseCase,
)
from psim_core.decoding.usecases.run_index_pass_use_case import (
    RunIndexPassUseCase,
)
from psim_core.detection.usecases.create_instance_use_case import (
    CreateInstanceUseCase,
)
from psim_core.detection.usecases.detect_procedures_use_case import (
    DetectProceduresUseCase,
)
from psim_core.detection.usecases.rank_instances_use_case import (
    RankInstancesUseCase,
)
from psim_core.intake.usecases.ingest_trace_use_case import IngestTraceUseCase
from psim_core.intake.usecases.store_key_log_use_case import (
    StoreKeyLogUseCase,
)
from psim_core.model.decode_manifest import WiresharkVersion
from psim_core.model.errors import InputDataError
from psim_core.model.identifiers import compute_files_rev
from psim_core.model.node_type_rules import NodeTypeRules
from psim_core.model.privacy_rules import PRIVACY_RULES_FILE, PrivacyRules
from psim_core.model.probe_rules import ProbeRules
from psim_core.model.review import ReviewPerson
from psim_core.pipeline.run_recorder import RunRecorder
from psim_core.policy.access_guard import AccessGuard
from psim_core.policy.reviewer_rule import ReviewerRule
from psim_core.ports.for_storing_catalog_entries import (
    ForStoringCatalogEntries,
)
from psim_core.publication.pack_privacy import PackPrivacy
from psim_core.publication.usecases.activate_content_use_case import (
    ActivateContentUseCase,
)
from psim_core.publication.usecases.approve_pack_use_case import (
    ApprovePackUseCase,
)
from psim_core.publication.usecases.export_packs_use_case import (
    ExportPacksUseCase,
)
from psim_core.publication.usecases.publish_pack_use_case import (
    PublishPackUseCase,
)
from psim_core.publication.usecases.purge_trace_use_case import (
    PurgePorts,
    PurgeTraceUseCase,
)
from psim_core.publication.usecases.read_review_use_case import (
    ReadReviewUseCase,
)
from psim_core.publication.usecases.renew_pseudonym_secret_use_case import (
    RenewPseudonymSecretUseCase,
)
from psim_core.publication.usecases.restore_publication_use_case import (
    RestorePublicationUseCase,
)
from psim_core.publication.usecases.return_review_use_case import (
    ReturnReviewUseCase,
)
from psim_core.publication.usecases.set_default_pack_use_case import (
    SetDefaultPackUseCase,
)
from psim_core.publication.usecases.submit_review_use_case import (
    SubmitReviewUseCase,
)
from psim_core.publication.usecases.withdraw_pack_use_case import (
    WithdrawPackUseCase,
)

KEYS_DIRECTORY: Final = "keys"
# No backup may have this one (ADR-PSIM-054).
PSEUDONYMS_DIRECTORY: Final = f"{KEYS_DIRECTORY}/pseudonyms"
_TEMPORARY_DIRECTORY: Final = "temporary"
# The programs of Wireshark take about 2.3 GB for a million frames, and a
# job that reads a larger trace whole borrows from the others.
_PROCESS_BYTES: Final = 4 << 30


def get_variable(name: str) -> str:
    """Return a setting from the environment.

    Raises:
        InputDataError: The variable is missing or empty.
    """
    value = os.environ.get(name)
    if not value:
        raise InputDataError(f"set the environment variable {name}")
    return value


def read_concurrency() -> int:
    """Return the number of parallel jobs and processes (table G2-3).

    Without a setting, two processors stay free, and each process has 4 GiB.

    Raises:
        InputDataError: The variable is not a number above 0.
    """
    text = os.environ.get("PSIM_WORKER_CONCURRENCY")
    if not text:
        processors = (os.cpu_count() or 1) - 2
        return max(1, min(processors, read_memory_bytes() // _PROCESS_BYTES))
    if not (text.isascii() and text.isdigit() and int(text) > 0):
        raise InputDataError("PSIM_WORKER_CONCURRENCY is not a number above 0")
    return int(text)


def read_four_eyes() -> bool:
    """Tell whether two people must work on each pack (table G2-3).

    Raises:
        InputDataError: The setting is neither `on` nor `off`. Another word
            must not open the approval in silence.
    """
    text = os.environ.get("PSIM_FOUR_EYES") or "off"
    if text not in {"on", "off"}:
        raise InputDataError("PSIM_FOUR_EYES is not `on` or `off`")
    return text == "on"


def build_access_guard(engine: Engine) -> AccessGuard:
    """Return the policy with the audit log and the rule for the reviewer.

    Raises:
        InputDataError: PSIM_FOUR_EYES is not valid.
    """
    return AccessGuard(
        PostgresAuditEventsAdapter(engine),
        SystemTimeAdapter(),
        ReviewerRule(PostgresReviewerAdapter(engine), read_four_eyes()),
    )


def get_temporary_area(data_dir: Path) -> TemporaryArea:
    """Return the place for large temporary files, on the data disk."""
    return TemporaryArea(data_dir / _TEMPORARY_DIRECTORY)


@cache
def _share_processes(count: int, data_dir: Path) -> DecodingProcesses:
    # The jobs of one worker share the limit.
    return DecodingProcesses(count, get_temporary_area(data_dir))


def read_database_url() -> str:
    """Return the URL of the database, with the password of the secret file.

    Raises:
        InputDataError: The URL is missing or not valid, or the file of the
            password cannot be read.
    """
    text = get_variable("PSIM_DATABASE_URL")
    try:
        url = make_url(text)
    except ArgumentError:
        # The text can hold a password.
        raise InputDataError("PSIM_DATABASE_URL is not a URL") from None
    if os.environ.get("PSIM_DATABASE_PASSWORD_FILE"):
        url = url.set(password=_read_secret("PSIM_DATABASE_PASSWORD_FILE"))
    return url.render_as_string(hide_password=False)


def _read_secret(name: str) -> str:
    """Return the text of the file that a setting names."""
    try:
        text = Path(get_variable(name)).read_text(encoding="utf-8").strip()
    except OSError as err:
        raise InputDataError(f"cannot read {name}: {err.strerror}") from None
    if not text:
        raise InputDataError(f"the file of {name} is empty")
    return text


def read_program_accounts() -> tuple[Account, Account] | None:
    """Return the accounts of the API and of the worker, from their files.

    An installation has both. A database for a test has none, and the owner
    does everything there.

    Raises:
        InputDataError: Only one file is named, or a file cannot be read.
    """
    names = {
        API_ACCOUNT: "PSIM_DATABASE_API_PASSWORD_FILE",
        WORKER_ACCOUNT: "PSIM_DATABASE_WORKER_PASSWORD_FILE",
    }
    if not any(os.environ.get(name) for name in names.values()):
        return None
    api, worker = (
        Account(account, _read_secret(name)) for account, name in names.items()
    )
    return api, worker


@contextmanager
def open_ingest_use_case(
    data_dir: Path, content_dir: Path, rules: ProbeRules
) -> Iterator[IngestTraceUseCase]:
    """Give the use case of S1, and close the database at the end.

    Raises:
        InputDataError: A setting is missing, or an adapter has a fault.
    """
    decoding_rules = read_decoding_rules(content_dir)
    engine = build_engine(read_database_url())
    try:
        yield IngestTraceUseCase(
            captures=WiresharkCapturesAdapter(get_temporary_area(data_dir)),
            traces=FilesystemTracesAdapter(data_dir / "vault"),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=FilesystemArtifactsAdapter(data_dir),
            user_plane=rules.user_plane,
            message_fields=decoding_rules.list_udp_numbers(),
        )
    finally:
        engine.dispose()


@contextmanager
def open_key_log_use_case(data_dir: Path) -> Iterator[StoreKeyLogUseCase]:
    """Give the use case that takes a key log, and close the database.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield StoreKeyLogUseCase(
            keys=FilesystemKeysAdapter(data_dir / KEYS_DIRECTORY),
            entries=PostgresCatalogEntriesAdapter(engine),
            guard=build_access_guard(engine),
        )
    finally:
        engine.dispose()


def build_probe_use_case(
    data_dir: Path, rules: ProbeRules, node_rules: NodeTypeRules
) -> ProbeTraceUseCase:
    """Return the use case of S2. It needs no database.

    Raises:
        InputDataError: A setting is missing.
        ToolError: tshark is not installed.
    """
    return ProbeTraceUseCase(
        decoder=TsharkProbeFramesAdapter(
            _share_processes(read_concurrency(), data_dir)
        ),
        traces=FilesystemTracesAdapter(data_dir / "vault"),
        artifacts=FilesystemArtifactsAdapter(data_dir),
        keys=FilesystemKeysAdapter(data_dir / KEYS_DIRECTORY),
        rules=rules,
        node_rules=node_rules,
        wireshark=_read_wireshark(),
    )


def _read_wireshark() -> WiresharkVersion:
    # tshark tells its version, but not the source package it comes from.
    source_sha256 = get_variable("PSIM_WIRESHARK_SHA256")
    return WiresharkVersion(
        version=read_wireshark_version(), source_sha256=source_sha256
    )


@contextmanager
def open_decode_inputs_use_case(
    data_dir: Path,
    content_dir: Path,
    rules: ProbeRules,
    decode_as: Sequence[str],
) -> Iterator[BuildDecodeInputsUseCase]:
    """Give the use case that fills the inputs of S3.

    Args:
        data_dir: Directory with the Probe report.
        content_dir: Directory of the adapters and the Wireshark profile.
        rules: The Probe rules, with the name of the user plane filter.
        decode_as: Ports of this trace, in the form of `tshark -d`.

    Raises:
        InputDataError: A setting, a file or a rule is missing or wrong.
        ToolError: tshark is not installed.
    """
    profile = WiresharkProfile.load(content_dir)
    setup = ManifestSetup(
        wireshark=_read_wireshark(),
        profile=profile.describe(decode_as),
        free_port_rules=profile.list_free_port_rules(),
        user_plane_filter=rules.user_plane.name,
        adapter_rev=compute_files_rev(read_adapter_files(content_dir)),
    )
    engine = build_engine(read_database_url())
    try:
        yield BuildDecodeInputsUseCase(
            PostgresCatalogEntriesAdapter(engine),
            FilesystemArtifactsAdapter(data_dir),
            rules,
            setup,
        )
    finally:
        engine.dispose()


@contextmanager
def open_decipher_use_case(
    data_dir: Path, rules: ProbeRules
) -> Iterator[DecipherTraceUseCase]:
    """Give the use case of S3, and close the database at the end.

    The URL of the database can hold a password, so it is not an option of
    the command: other users of the machine can see the options.

    Raises:
        InputDataError: A setting is missing.
    """
    image = get_variable("PSIM_IMAGE")
    engine = build_engine(read_database_url())
    try:
        artifacts = FilesystemArtifactsAdapter(data_dir)
        time = SystemTimeAdapter()
        yield DecipherTraceUseCase(
            decoder=TsharkProbeFramesAdapter(
                _share_processes(read_concurrency(), data_dir)
            ),
            writer=PcapngDerivedTracesAdapter(get_temporary_area(data_dir)),
            traces=FilesystemTracesAdapter(data_dir / "vault"),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=artifacts,
            time=time,
            recorder=RunRecorder(artifacts, time, image),
            rules=rules,
        )
    finally:
        engine.dispose()


def read_decoding_setup(
    content_dir: Path, data_dir: Path | None = None
) -> DecodingSetup:
    """Return what S4 and S8 take from the content.

    Args:
        content_dir: Directory of the adapters and the Wireshark profile.
        data_dir: Directory with the keys, to open the traces that need one.

    Raises:
        InputDataError: A file is missing or breaks its contract.
    """
    return DecodingSetup(
        read_decoding_rules(content_dir),
        WiresharkProfile.load(content_dir),
        None
        if data_dir is None
        else FilesystemKeysAdapter(data_dir / KEYS_DIRECTORY),
    )


@contextmanager
def open_index_use_case(
    data_dir: Path, content_dir: Path
) -> Iterator[RunIndexPassUseCase]:
    """Give the use case of S4, and close the database at the end.

    Raises:
        InputDataError: A setting or a file is missing or wrong.
    """
    image = get_variable("PSIM_IMAGE")
    setup = read_decoding_setup(content_dir, data_dir)
    engine = build_engine(read_database_url())
    try:
        artifacts = FilesystemArtifactsAdapter(data_dir)
        yield RunIndexPassUseCase(
            decoder=TsharkMessageRecordsAdapter(
                setup,
                FilesystemTracesAdapter(data_dir / "vault"),
                artifacts,
                _share_processes(read_concurrency(), data_dir),
            ),
            index=DuckDBMessagesAdapter(artifacts),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=artifacts,
            recorder=RunRecorder(artifacts, SystemTimeAdapter(), image),
        )
    finally:
        engine.dispose()


@contextmanager
def open_detail_use_case(
    data_dir: Path, content_dir: Path
) -> Iterator[RunDetailPassUseCase]:
    """Give the use case of S8, and close the database at the end.

    Raises:
        InputDataError: A setting or a file is missing or wrong.
    """
    setup = read_decoding_setup(content_dir, data_dir)
    engine = build_engine(read_database_url())
    try:
        artifacts = FilesystemArtifactsAdapter(data_dir)
        entries = PostgresCatalogEntriesAdapter(engine)
        yield RunDetailPassUseCase(
            decoder=SharkdMessageDetailsAdapter(
                setup,
                FilesystemTracesAdapter(data_dir / "vault"),
                DuckDBMessagesAdapter(artifacts),
                entries,
                artifacts,
                TraceCutter(get_temporary_area(data_dir)),
            ),
            entries=entries,
            artifacts=artifacts,
            matcher=SpecMatcher(FilesystemSpecEntriesAdapter(content_dir)),
        )
    finally:
        engine.dispose()


@contextmanager
def open_correlate_use_case(
    data_dir: Path, content_dir: Path
) -> Iterator[CorrelateMessagesUseCase]:
    """Give the use case of S5, and close the database at the end.

    Raises:
        InputDataError: A setting or a file is missing or wrong.
    """
    image = get_variable("PSIM_IMAGE")
    rules = read_link_rules(content_dir)
    engine = build_engine(read_database_url())
    try:
        artifacts = FilesystemArtifactsAdapter(data_dir)
        yield CorrelateMessagesUseCase(
            index=DuckDBMessagesAdapter(artifacts),
            timelines=DuckDBTimelinesAdapter(artifacts),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=artifacts,
            recorder=RunRecorder(artifacts, SystemTimeAdapter(), image),
            rules=rules,
        )
    finally:
        engine.dispose()


@contextmanager
def open_node_timelines_use_case(
    data_dir: Path,
) -> Iterator[RetrieveNodeTimelinesUseCase]:
    """Give the use case that reads the nodes, and close the database.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        artifacts = FilesystemArtifactsAdapter(data_dir)
        yield RetrieveNodeTimelinesUseCase(
            index=DuckDBMessagesAdapter(artifacts),
            timelines=DuckDBTimelinesAdapter(artifacts),
            entries=PostgresCatalogEntriesAdapter(engine),
        )
    finally:
        engine.dispose()


@contextmanager
def open_detect_use_case(
    data_dir: Path, content_dir: Path
) -> Iterator[DetectProceduresUseCase]:
    """Give the use case of S6, and close the database at the end.

    Raises:
        InputDataError: A setting or a file is missing or wrong.
    """
    image = get_variable("PSIM_IMAGE")
    signatures = read_signatures(content_dir)
    engine = build_engine(read_database_url())
    try:
        artifacts = FilesystemArtifactsAdapter(data_dir)
        yield DetectProceduresUseCase(
            index=DuckDBMessagesAdapter(artifacts),
            timelines=DuckDBTimelinesAdapter(artifacts),
            instances=DuckDBInstancesAdapter(artifacts),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=artifacts,
            recorder=RunRecorder(artifacts, SystemTimeAdapter(), image),
            signatures=signatures,
        )
    finally:
        engine.dispose()


@contextmanager
def open_rank_use_case(data_dir: Path) -> Iterator[RankInstancesUseCase]:
    """Give the use case that orders the instances of S6.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield RankInstancesUseCase(
            index=DuckDBMessagesAdapter(FilesystemArtifactsAdapter(data_dir)),
            content=FilesystemContentAdapter(data_dir),
            entries=PostgresCatalogEntriesAdapter(engine),
        )
    finally:
        engine.dispose()


@contextmanager
def open_create_instance_use_case(
    data_dir: Path,
) -> Iterator[CreateInstanceUseCase]:
    """Give the use case that adds an instance by hand.

    Raises:
        InputDataError: A setting is missing.
    """
    with _open_review_ports(data_dir) as ports:
        yield CreateInstanceUseCase(
            index=DuckDBMessagesAdapter(ports.artifacts),
            timelines=DuckDBTimelinesAdapter(ports.artifacts),
            content=ports.content,
            entries=ports.entries,
            artifacts=ports.artifacts,
            guard=ports.guard,
        )


@contextmanager
def open_bind_use_case(data_dir: Path) -> Iterator[BindInstanceUseCase]:
    """Give the use case of S7, and close the database at the end.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        artifacts = FilesystemArtifactsAdapter(data_dir)
        yield BindInstanceUseCase(
            index=DuckDBMessagesAdapter(artifacts),
            timelines=DuckDBTimelinesAdapter(artifacts),
            content=FilesystemContentAdapter(data_dir),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=artifacts,
            time=SystemTimeAdapter(),
        )
    finally:
        engine.dispose()


class _ReviewPorts(NamedTuple):
    """The adapters that the steps of a review share."""

    content: FilesystemContentAdapter
    entries: PostgresCatalogEntriesAdapter
    artifacts: FilesystemArtifactsAdapter
    guard: AccessGuard


@contextmanager
def _open_review_ports(data_dir: Path) -> Iterator[_ReviewPorts]:
    engine = build_engine(read_database_url())
    try:
        yield _ReviewPorts(
            content=FilesystemContentAdapter(data_dir),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=FilesystemArtifactsAdapter(data_dir),
            guard=build_access_guard(engine),
        )
    finally:
        engine.dispose()


def _build_pack_privacy(
    entries: ForStoringCatalogEntries, data_dir: Path, rules: PrivacyRules
) -> PackPrivacy:
    return PackPrivacy(
        entries,
        FilesystemPseudonymSecretsAdapter(data_dir / PSEUDONYMS_DIRECTORY),
        rules,
    )


@contextmanager
def open_submit_use_case(data_dir: Path) -> Iterator[SubmitReviewUseCase]:
    """Give the use case that sends bindings to the reviewer.

    Raises:
        InputDataError: A setting is missing.
    """
    with _open_review_ports(data_dir) as ports:
        yield SubmitReviewUseCase(
            content=ports.content,
            entries=ports.entries,
            artifacts=ports.artifacts,
            guard=ports.guard,
            time=SystemTimeAdapter(),
        )


@contextmanager
def open_read_review_use_case(data_dir: Path) -> Iterator[ReadReviewUseCase]:
    """Give the use case that shows a review.

    Raises:
        InputDataError: A setting is missing.
    """
    with _open_review_ports(data_dir) as ports:
        yield ReadReviewUseCase(
            content=ports.content,
            entries=ports.entries,
            artifacts=ports.artifacts,
            guard=ports.guard,
        )


@contextmanager
def open_return_use_case(data_dir: Path) -> Iterator[ReturnReviewUseCase]:
    """Give the use case that sends bindings back.

    Raises:
        InputDataError: A setting is missing.
    """
    with _open_review_ports(data_dir) as ports:
        yield ReturnReviewUseCase(
            entries=ports.entries,
            artifacts=ports.artifacts,
            guard=ports.guard,
            time=SystemTimeAdapter(),
        )


@contextmanager
def open_approve_use_case(
    data_dir: Path, content_dir: Path
) -> Iterator[ApprovePackUseCase]:
    """Give the use case that closes a pack.

    Raises:
        InputDataError: A setting or a file is missing or wrong.
    """
    rules = read_input_file(content_dir / PRIVACY_RULES_FILE, PrivacyRules)
    with _open_review_ports(data_dir) as ports:
        yield ApprovePackUseCase(
            content=ports.content,
            entries=ports.entries,
            artifacts=ports.artifacts,
            guard=ports.guard,
            time=SystemTimeAdapter(),
            privacy=_build_pack_privacy(ports.entries, data_dir, rules),
        )


@contextmanager
def open_publish_use_case(
    data_dir: Path, content_dir: Path
) -> Iterator[PublishPackUseCase]:
    """Give the use case of S9.

    Raises:
        InputDataError: A setting or a file is missing or wrong.
    """
    rules = read_input_file(content_dir / PRIVACY_RULES_FILE, PrivacyRules)
    with _open_review_ports(data_dir) as ports:
        yield PublishPackUseCase(
            content=ports.content,
            entries=ports.entries,
            artifacts=ports.artifacts,
            guard=ports.guard,
            privacy=_build_pack_privacy(ports.entries, data_dir, rules),
        )


@contextmanager
def open_renew_secret_use_case(
    data_dir: Path,
) -> Iterator[RenewPseudonymSecretUseCase]:
    """Give the use case that replaces a lost secret of the pseudonyms.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield RenewPseudonymSecretUseCase(
            secrets=FilesystemPseudonymSecretsAdapter(
                data_dir / PSEUDONYMS_DIRECTORY
            ),
            entries=PostgresCatalogEntriesAdapter(engine),
            guard=build_access_guard(engine),
        )
    finally:
        engine.dispose()


@contextmanager
def open_withdraw_use_case(data_dir: Path) -> Iterator[WithdrawPackUseCase]:
    """Give the use case that withdraws a pack, and close the database.

    Raises:
        InputDataError: A setting is missing.
    """
    with _open_review_ports(data_dir) as ports:
        yield WithdrawPackUseCase(ports.entries, ports.artifacts, ports.guard)


@contextmanager
def open_set_default_use_case(
    data_dir: Path,
) -> Iterator[SetDefaultPackUseCase]:
    """Give the use case that chooses the first pack of a variant.

    Raises:
        InputDataError: A setting is missing.
    """
    with _open_review_ports(data_dir) as ports:
        yield SetDefaultPackUseCase(ports.artifacts, ports.guard)


@contextmanager
def open_export_use_case(
    data_dir: Path, app_dir: Path, target: Path
) -> Iterator[ExportPacksUseCase]:
    """Give the use case that writes the portable copy.

    Raises:
        InputDataError: A setting is missing.
    """
    with _open_review_ports(data_dir) as ports:
        yield ExportPacksUseCase(
            ports.content,
            ports.artifacts,
            ZipPortableCopiesAdapter(app_dir, target),
            ports.guard,
        )


@contextmanager
def open_activate_use_case(
    data_dir: Path,
) -> Iterator[ActivateContentUseCase]:
    """Give the use case that shows another build of the content.

    Raises:
        InputDataError: A setting is missing.
    """
    with _open_review_ports(data_dir) as ports:
        yield ActivateContentUseCase(
            ports.content, ports.artifacts, ports.guard
        )


@contextmanager
def open_change_reviewer_use_case() -> Iterator[ChangeReviewerUseCase]:
    """Give the use case that names another reviewer.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield ChangeReviewerUseCase(
            PostgresReviewerAdapter(engine),
            build_access_guard(engine),
            SystemTimeAdapter(),
        )
    finally:
        engine.dispose()


def read_reviewer() -> ReviewPerson | None:
    """Return the account of the reviewer for a command that shows it.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        return PostgresReviewerAdapter(engine).retrieve()
    finally:
        engine.dispose()


@contextmanager
def open_purge_use_case(data_dir: Path) -> Iterator[PurgeTraceUseCase]:
    """Give the use case that deletes a trace, and close the database.

    Raises:
        InputDataError: A setting is missing.
    """
    url = read_database_url()
    engine = build_engine(url)
    try:
        with open_jobs_adapter(url) as jobs:
            yield PurgeTraceUseCase(
                PurgePorts(
                    traces=FilesystemTracesAdapter(data_dir / "vault"),
                    keys=FilesystemKeysAdapter(data_dir / KEYS_DIRECTORY),
                    secrets=FilesystemPseudonymSecretsAdapter(
                        data_dir / PSEUDONYMS_DIRECTORY
                    ),
                    artifacts=FilesystemArtifactsAdapter(data_dir),
                    entries=PostgresCatalogEntriesAdapter(engine),
                    jobs=jobs,
                ),
                build_access_guard(engine),
            )
    finally:
        engine.dispose()


@contextmanager
def open_catalog() -> Iterator[ForStoringCatalogEntries]:
    """Give the catalog to a command that only shows it.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield PostgresCatalogEntriesAdapter(engine)
    finally:
        engine.dispose()


@contextmanager
def open_verify_audit_use_case() -> Iterator[VerifyAuditLogUseCase]:
    """Give the use case that checks the audit log.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield VerifyAuditLogUseCase(PostgresAuditEventsAdapter(engine))
    finally:
        engine.dispose()


@contextmanager
def open_backup_use_case(
    data_dir: Path, target: Path
) -> Iterator[BackUpDataUseCase]:
    """Give the use case that closes a backup, and close the database.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield BackUpDataUseCase(
            FilesystemBackupsAdapter(data_dir, target),
            PostgresAuditEventsAdapter(engine),
            build_access_guard(engine),
            SystemTimeAdapter(),
        )
    finally:
        engine.dispose()


@contextmanager
def open_backup_age_use_case() -> Iterator[CheckBackupAgeUseCase]:
    """Give the use case that looks for the last backup.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield CheckBackupAgeUseCase(
            PostgresAuditEventsAdapter(engine), SystemTimeAdapter()
        )
    finally:
        engine.dispose()


def build_restore_files_use_case(
    data_dir: Path, source: Path
) -> RestoreFilesUseCase:
    """Return the first part of a restoration. It needs no database."""
    return RestoreFilesUseCase(FilesystemBackupsAdapter(data_dir, source))


@contextmanager
def open_check_restored_use_case(
    data_dir: Path, source: Path
) -> Iterator[CheckRestoredDataUseCase]:
    """Give the use case that checks a restored server.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield CheckRestoredDataUseCase(
            RestoredStores(
                backups=FilesystemBackupsAdapter(data_dir, source),
                events=PostgresAuditEventsAdapter(engine),
                entries=PostgresCatalogEntriesAdapter(engine),
                traces=FilesystemTracesAdapter(data_dir / "vault"),
                artifacts=FilesystemArtifactsAdapter(data_dir),
            ),
            build_access_guard(engine),
        )
    finally:
        engine.dispose()


@contextmanager
def open_restore_publication_use_case(
    data_dir: Path,
) -> Iterator[RestorePublicationUseCase]:
    """Give the use case that shows the packs of a backup again.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield RestorePublicationUseCase(
            PostgresCatalogEntriesAdapter(engine),
            FilesystemArtifactsAdapter(data_dir),
        )
    finally:
        engine.dispose()
