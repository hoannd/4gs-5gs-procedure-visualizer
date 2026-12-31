"""Commands `psim reviewer`: the one account that approves the packs."""

from typing import Annotated

import typer

from psim_adapters.pipeline_factory import (
    open_change_reviewer_use_case,
    read_reviewer,
)
from psim_cli.caller_options import PersonOption, build_caller
from psim_core.model.vocabulary import Role

app = typer.Typer(
    help="Show or change the one account of the reviewer.",
    no_args_is_help=True,
)


@app.command()
def show() -> None:
    """Print the login name of the reviewer."""
    person = read_reviewer()
    if person is None:
        typer.echo(
            "there is no reviewer yet: the first account that decides about "
            "a pack gets the place",
            err=True,
        )
    else:
        typer.echo(person.label)


@app.command()
def change(
    *,
    login: Annotated[
        str,
        typer.Argument(help="Login name of the new reviewer at the IdP."),
    ],
    reason: Annotated[
        str, typer.Option(help="Why it changes, for the audit log.")
    ],
    person: PersonOption,
) -> None:
    """Give the place to another account. The older one loses it.

    The identity provider must give the role `reviewer` to the account too.
    """
    caller = build_caller(person, Role.ADMIN)
    with open_change_reviewer_use_case() as use_case:
        is_changed = use_case.execute(login, reason, caller)
    typer.echo(login)
    if not is_changed:
        typer.echo("this account is the reviewer already", err=True)
