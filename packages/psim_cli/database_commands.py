"""Commands `psim database`: bring the database up to date."""

import typer

from psim_adapters.pipeline_factory import (
    read_database_url,
    read_program_accounts,
)
from psim_adapters.postgres.accounts import set_up_accounts
from psim_adapters.postgres.database import migrate_database

app = typer.Typer(help="Manage the database.", no_args_is_help=True)


# With one command only, Typer would leave out its name.
@app.callback()
def _keep_command_name() -> None:
    pass


@app.command()
def migrate() -> None:
    """Run the migrations that the database does not have yet.

    With PSIM_DATABASE_API_PASSWORD_FILE and PSIM_DATABASE_WORKER_PASSWORD_FILE
    it also makes the accounts of the two programs, and gives them their
    rights and passwords.
    """
    url, accounts = read_database_url(), read_program_accounts()
    migrate_database(url)
    if accounts:
        set_up_accounts(url, *accounts)
    typer.echo("the database is up to date", err=True)
