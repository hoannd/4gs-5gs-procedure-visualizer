"""Command `psim instance add`, for a procedure that S6 did not find."""

from typing import Annotated

import typer

from psim_adapters.pipeline_factory import open_create_instance_use_case
from psim_cli.caller_options import PersonOption, build_caller
from psim_cli.stage_commands import DataDirectory
from psim_core.detection.usecases.create_instance_use_case import NewInstance
from psim_core.model.vocabulary import Role

app = typer.Typer(
    help="Add an instance that `psim detect` did not find.",
    no_args_is_help=True,
)


@app.callback()
def _group() -> None:
    # Typer makes a group only with a callback, when there is one command.
    pass


@app.command()
def add(  # noqa: PLR0913 - one for each option
    *,
    data_dir: DataDirectory,
    ue_id: Annotated[str, typer.Argument(help="UE of the instance.")],
    variant: Annotated[str, typer.Option(help="Variant, such as 4g/3a.")],
    start: Annotated[
        int, typer.Option(min=0, help="First time, in ns since the epoch.")
    ],
    end: Annotated[
        int, typer.Option(min=0, help="Last time, in ns since the epoch.")
    ],
    outcome: Annotated[
        str | None,
        typer.Option(help="Outcome. Without it, a normal run."),
    ] = None,
    content_rev: Annotated[
        str | None,
        typer.Option(
            help="Build with the variant. Without it, the build that the "
            "viewers see now."
        ),
    ] = None,
    person: PersonOption,
) -> None:
    """Add an instance by hand, and print its ID for `psim bind`."""
    new = NewInstance(
        ue_id=ue_id,
        variant_key=variant,
        t_start=start,
        t_end=end,
        **({} if outcome is None else {"outcome": outcome}),
    )
    caller = build_caller(person, Role.TRACE_CUSTODIAN)
    with open_create_instance_use_case(data_dir) as use_case:
        typer.echo(use_case.execute(new, content_rev, caller).instance_id)
