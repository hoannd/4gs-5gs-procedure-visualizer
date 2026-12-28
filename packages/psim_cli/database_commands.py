"""Commands `psim database`: bring the database up to date."""

import typer

from psim_adapters.pipeline_factory import read_database_url
from psim_adapters.postgres.database import migrate_database

app = typer.Typer(help="Manage the database.", no_args_is_help=True)


# With one command only, Typer would leave out its name.
@app.callback()
def _keep_command_name() -> None:
    pass


@app.command()
def migrate() -> None:
    """Run the migrations that the database does not have yet."""
    migrate_database(read_database_url())
    typer.echo("the database is up to date", err=True)
