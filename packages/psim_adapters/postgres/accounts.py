"""Accounts of the programs in PostgreSQL (SAD G.1.2, G.1.5).

Only the owner of the database runs migrations and backups. The API and the
worker have accounts of their own, and neither can change the audit log.
"""

from dataclasses import dataclass, field
from typing import Final

from psycopg import Connection, connect, sql
from psycopg.errors import Error

from psim_adapters.postgres.tables import (
    audit_event,
    binding_review,
    detection_run,
    procedure_instance,
    reviewer_account,
    trace_topology,
)
from psim_core.model.errors import TemporaryError

API_ACCOUNT: Final = "psim_api"
WORKER_ACCOUNT: Final = "psim_worker"

# What the endpoints write themselves. A job does all other changes, as the
# worker. A column stands for a lock: PostgreSQL gives `FOR UPDATE` only to an
# account that may change a column, and no code changes these.
_API_RIGHTS: Final = {
    audit_event.name: "INSERT",
    reviewer_account.name: "INSERT",
    trace_topology.name: "INSERT, UPDATE",
    binding_review.name: "INSERT, UPDATE",
    procedure_instance.name: "INSERT, UPDATE (instance_id)",
    detection_run.name: "UPDATE (detection_rev)",
    # To queue a job, and to cancel one.
    "procrastinate_jobs": "INSERT, UPDATE (status, abort_requested)",
    "procrastinate_events": "INSERT",
}
# The worker changes all other tables.
_READ_ONLY: Final = ("alembic_version",)


@dataclass(frozen=True, slots=True)
class Account:
    """An account and its password."""

    name: str
    password: str = field(repr=False)


def set_up_accounts(url: str, api: Account, worker: Account) -> None:
    """Make the two accounts, and give them their rights and passwords.

    Run it after each migration: a new table has no rights yet, and neither
    has a database that comes from a backup.

    Args:
        url: The database, with the account of its owner.
        api: Account of the API.
        worker: Account of the worker and of the commands `psim`.

    Raises:
        TemporaryError: The database does not answer, or refused a statement.
    """
    try:
        with connect(url) as connection:
            for account in (api, worker):
                _set_up_login(connection, account)
            _give_api_rights(connection, api.name)
            _give_worker_rights(connection, worker.name)
    except Error as err:
        # The text of the driver can hold a statement.
        raise TemporaryError(
            f"cannot set up the accounts, SQLSTATE {err.sqlstate}"
        ) from None


def _set_up_login(connection: Connection, account: Account) -> None:
    name = sql.Identifier(account.name)
    known = connection.execute(
        "SELECT FROM pg_roles WHERE rolname = %s", [account.name]
    ).fetchone()
    if known is None:
        connection.execute(sql.SQL("CREATE ROLE {}").format(name))
    # The server gets a hash only, so no log of it can have the password.
    secret = connection.pgconn.encrypt_password(
        account.password.encode(), account.name.encode(), b"scram-sha-256"
    ).decode()
    connection.execute(
        sql.SQL(
            "ALTER ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
            "NOREPLICATION NOBYPASSRLS PASSWORD {}"
        ).format(name, sql.Literal(secret))
    )
    # An older version could have given more.
    for kind in ("TABLES", "SEQUENCES"):
        connection.execute(
            sql.SQL("REVOKE ALL ON ALL {} IN SCHEMA public FROM {}").format(
                sql.SQL(kind), name
            )
        )
    connection.execute(
        sql.SQL("GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO {}").format(
            name
        )
    )


def _give_api_rights(connection: Connection, account: str) -> None:
    name = sql.Identifier(account)
    connection.execute(
        sql.SQL("GRANT SELECT ON ALL TABLES IN SCHEMA public TO {}").format(
            name
        )
    )
    for table, rights in _API_RIGHTS.items():
        connection.execute(
            sql.SQL("GRANT {} ON {} TO {}").format(
                sql.SQL(rights), sql.Identifier(table), name
            )
        )


def _give_worker_rights(connection: Connection, account: str) -> None:
    name = sql.Identifier(account)
    connection.execute(
        sql.SQL(
            "GRANT SELECT, INSERT, UPDATE, DELETE "
            "ON ALL TABLES IN SCHEMA public TO {}"
        ).format(name)
    )
    connection.execute(
        sql.SQL("REVOKE UPDATE, DELETE ON {} FROM {}").format(
            sql.Identifier(audit_event.name), name
        )
    )
    for table in _READ_ONLY:
        connection.execute(
            sql.SQL("REVOKE INSERT, UPDATE, DELETE ON {} FROM {}").format(
                sql.Identifier(table), name
            )
        )
