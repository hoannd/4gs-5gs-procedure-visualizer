"""Build the use cases with the adapters of a normal installation."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import make_url
from sqlalchemy.exc import ArgumentError

from psim_adapters.filesystem.filesystem_artifacts_adapter import (
    FilesystemArtifactsAdapter,
)
from psim_adapters.filesystem.filesystem_traces_adapter import (
    FilesystemTracesAdapter,
)
from psim_adapters.postgres.database import build_engine
from psim_adapters.postgres.postgres_catalog_entries_adapter import (
    PostgresCatalogEntriesAdapter,
)
from psim_adapters.system_time_adapter import SystemTimeAdapter
from psim_adapters.wireshark.programs import read_wireshark_version
from psim_adapters.wireshark.tshark_probe_frames_adapter import (
    TsharkProbeFramesAdapter,
)
from psim_adapters.wireshark.wireshark_captures_adapter import (
    WiresharkCapturesAdapter,
)
from psim_core.decoding.usecases.decipher_trace_use_case import (
    DecipherTraceUseCase,
)
from psim_core.decoding.usecases.probe_trace_use_case import ProbeTraceUseCase
from psim_core.intake.usecases.ingest_trace_use_case import IngestTraceUseCase
from psim_core.model.decode_manifest import WiresharkVersion
from psim_core.model.errors import InputDataError
from psim_core.model.probe_rules import ProbeRules
from psim_core.pipeline.run_recorder import RunRecorder


def get_variable(name: str) -> str:
    """Return a setting from the environment.

    Raises:
        InputDataError: The variable is missing or empty.
    """
    value = os.environ.get(name)
    if not value:
        raise InputDataError(f"set the environment variable {name}")
    return value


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
    path = os.environ.get("PSIM_DATABASE_PASSWORD_FILE")
    if path:
        try:
            password = Path(path).read_text(encoding="utf-8").strip()
        except OSError as err:
            raise InputDataError(
                f"cannot read PSIM_DATABASE_PASSWORD_FILE: {err.strerror}"
            ) from None
        url = url.set(password=password)
    return url.render_as_string(hide_password=False)


@contextmanager
def open_ingest_use_case(
    data_dir: Path, rules: ProbeRules
) -> Iterator[IngestTraceUseCase]:
    """Give the use case of S1, and close the database at the end.

    Raises:
        InputDataError: A setting is missing.
    """
    engine = build_engine(read_database_url())
    try:
        yield IngestTraceUseCase(
            captures=WiresharkCapturesAdapter(),
            traces=FilesystemTracesAdapter(data_dir / "vault"),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=FilesystemArtifactsAdapter(data_dir),
            user_plane=rules.user_plane,
        )
    finally:
        engine.dispose()


def build_probe_use_case(
    data_dir: Path, rules: ProbeRules
) -> ProbeTraceUseCase:
    """Return the use case of S2. It needs no database.

    Raises:
        InputDataError: A setting is missing.
        ToolError: tshark is not installed.
    """
    # tshark tells its version, but not the source package it comes from.
    source_sha256 = get_variable("PSIM_WIRESHARK_SHA256")
    return ProbeTraceUseCase(
        decoder=TsharkProbeFramesAdapter(),
        traces=FilesystemTracesAdapter(data_dir / "vault"),
        artifacts=FilesystemArtifactsAdapter(data_dir),
        rules=rules,
        wireshark=WiresharkVersion(
            version=read_wireshark_version(), source_sha256=source_sha256
        ),
    )


@contextmanager
def open_decipher_use_case(data_dir: Path) -> Iterator[DecipherTraceUseCase]:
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
            traces=FilesystemTracesAdapter(data_dir / "vault"),
            entries=PostgresCatalogEntriesAdapter(engine),
            artifacts=artifacts,
            time=time,
            recorder=RunRecorder(artifacts, time, image),
        )
    finally:
        engine.dispose()
