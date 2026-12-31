"""The person behind a command that the audit log records."""

import getpass
from typing import Annotated

import typer

from psim_core.model.audit import Caller
from psim_core.model.jobs import Identity
from psim_core.model.vocabulary import ActorMethod, Role


def build_caller(
    person: str, *roles: Role, raw_permission: bool = False
) -> Caller:
    """Return a person who works on the server, in the roles of the command.

    Who can run `psim` can also write to the database. So the role is no
    protection here: it tells the audit log as whom the person acted.
    """
    name = person.strip()
    if not name:
        raise typer.BadParameter("name the person", param_hint="--by")
    return Caller(
        identity=Identity(
            subject=name,
            name=name,
            roles=frozenset(roles),
            raw_permission=raw_permission,
        ),
        method=ActorMethod.CLI,
    )


PersonOption = Annotated[
    str,
    typer.Option(
        "--by",
        default_factory=getpass.getuser,
        show_default="the user of the machine",
        help="Person who does this. The audit log and the pack have the name.",
    ),
]
