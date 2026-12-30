"""Commands `psim key`: keys and secrets of a trace."""

import getpass
import re
from pathlib import Path
from typing import Annotated, Final

import typer

from psim_adapters.pipeline_factory import (
    open_key_log_use_case,
    open_renew_secret_use_case,
)
from psim_cli.stage_commands import DataDirectory
from psim_core.model.errors import InputDataError
from psim_core.model.jobs import Requester
from psim_core.model.vocabulary import ActorMethod

app = typer.Typer(help="Keys and secrets of traces.", no_args_is_help=True)

_KEY_ID: Final = re.compile(r"k-[0-9]+", re.ASCII)


def _check_key_id(text: str) -> str:
    if _KEY_ID.fullmatch(text) is None:
        raise typer.BadParameter("write the ID as k-<number>, such as k-1")
    return text


@app.command("add-tls")
def add_tls(
    data_dir: DataDirectory,
    trace_id: Annotated[str, typer.Argument(help="Answer of `psim ingest`.")],
    key_log: Annotated[
        Path,
        typer.Argument(help="File in the format of SSLKEYLOGFILE."),
    ],
    key_id: Annotated[
        str,
        typer.Option(
            callback=_check_key_id,
            help="New ID, such as k-1. The Decode Manifest has it, so the "
            "same ID on two machines gives the same result.",
        ),
    ],
    added_by: Annotated[
        str,
        typer.Option(
            default_factory=getpass.getuser,
            show_default="the user of the machine",
            help="Person who gives the key.",
        ),
    ],
) -> None:
    """Store the TLS key log of a lab trace, and print its ID.

    Give the ID to `psim probe --key` and `psim decipher --key`.
    """
    try:
        value = key_log.read_bytes()
    except OSError as err:
        raise InputDataError(f"cannot read {key_log}: {err.strerror}") from err
    requester = Requester(subject=added_by, method=ActorMethod.CLI)
    with open_key_log_use_case(data_dir) as use_case:
        count = use_case.execute(trace_id, key_id, value, requester)
    typer.echo(key_id)
    typer.echo(f"secrets of {count} TLS connections", err=True)


@app.command("renew-pseudonyms")
def renew_pseudonyms(
    data_dir: DataDirectory,
    trace_id: Annotated[str, typer.Argument(help="Answer of `psim ingest`.")],
    reason: Annotated[
        str, typer.Option(help="Why the secret is lost, for the audit log.")
    ],
    renewed_by: Annotated[
        str,
        typer.Option(
            default_factory=getpass.getuser,
            show_default="the user of the machine",
            help="Person who asks for the new secret.",
        ),
    ],
) -> None:
    """Make a new secret for the false values of a trace that lost its own.

    The new packs of the trace will not have the false values of its older
    packs. A trace that has its secret keeps it.
    """
    if not reason.strip():
        raise typer.BadParameter("write a reason", param_hint="--reason")
    requester = Requester(subject=renewed_by, method=ActorMethod.CLI)
    with open_renew_secret_use_case(data_dir) as use_case:
        use_case.execute(trace_id, reason, requester)
    typer.echo(trace_id)
