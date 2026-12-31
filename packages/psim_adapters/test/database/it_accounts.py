"""What the accounts of the API and of the worker may do."""

from collections.abc import Iterator
from uuid import uuid4

import procrastinate
import pytest
from sqlalchemy import Engine, make_url, text
from sqlalchemy.exc import ProgrammingError

from psim_adapters.postgres.accounts import Account, set_up_accounts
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
from psim_adapters.procrastinate_jobs_adapter import ProcrastinateJobsAdapter
from psim_core.model.catalog import SavedTopology
from psim_core.model.errors import ConflictError, TemporaryError
from psim_core.model.jobs import JobRequest
from psim_core.model.review import ReviewPerson
from psim_core.model.topology_map import TopologyMap, TopologyNode
from psim_core.model.vocabulary import JobState, Stage
from psim_core.test.audit_samples import NOW, build_entry
from psim_core.test.catalog_entries_contract import (
    MANUAL,
    REVIEW,
    CatalogEntriesContract,
    store_instance,
)
from psim_core.test.catalog_samples import CREATED_AT, TRACE, TRACE_ID

pytestmark = pytest.mark.integration

PROBE = JobRequest(stage=Stage.PROBE, trace_id=TRACE_ID)


@pytest.fixture
def accounts(engine: Engine, database_url: str) -> Iterator[list[Account]]:
    """Make two accounts. A name is for the whole server, so it is new."""
    end = uuid4().hex
    accounts = [
        Account(f"psim_test_{program}_{end}", uuid4().hex)
        for program in ("api", "worker")
    ]
    set_up_accounts(database_url, *accounts)
    yield accounts
    with engine.begin() as connection:
        for account in accounts:
            connection.execute(text(f"DROP OWNED BY {account.name}"))
            connection.execute(text(f"DROP ROLE {account.name}"))


def _open(database_url: str, account: Account) -> Iterator[Engine]:
    url = make_url(database_url).set(
        username=account.name, password=account.password
    )
    engine = build_engine(url.render_as_string(hide_password=False))
    yield engine
    engine.dispose()


@pytest.fixture
def api(database_url: str, accounts: list[Account]) -> Iterator[Engine]:
    yield from _open(database_url, accounts[0])


@pytest.fixture
def worker(database_url: str, accounts: list[Account]) -> Iterator[Engine]:
    yield from _open(database_url, accounts[1])


def _build_plain_url(engine: Engine) -> str:
    """Return the URL without the driver of SQLAlchemy."""
    url = engine.url.set(drivername="postgresql")
    return url.render_as_string(hide_password=False)


def _check_refused(engine: Engine, statement: str) -> None:
    with (
        pytest.raises(ProgrammingError, match=r"permission denied|must be"),
        engine.begin() as connection,
    ):
        connection.execute(text(statement))


@pytest.mark.parametrize("program", ["api", "worker"])
@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE audit_event SET actor = 'nobody'",
        "DELETE FROM audit_event",
        "TRUNCATE audit_event",
        "ALTER TABLE audit_event DISABLE TRIGGER audit_event_append_only",
        "DROP TABLE audit_event",
        "UPDATE alembic_version SET version_num = '0'",
        "CREATE TABLE extra (id int)",
        "CREATE ROLE extra",
    ],
)
def test_given_account_when_audit_log_changed_then_refused(
    request: pytest.FixtureRequest, program: str, statement: str
) -> None:
    engine: Engine = request.getfixturevalue(program)
    events = PostgresAuditEventsAdapter(engine)
    # Each program adds events, and the chain needs the last one.
    stored = [events.store(build_entry()) for _ in range(2)]

    _check_refused(engine, statement)

    assert list(events.retrieve_all()) == stored


class TestCatalogOfTheWorker(CatalogEntriesContract):
    """The worker does everything in the catalog."""

    @pytest.fixture
    def entries(self, worker: Engine) -> PostgresCatalogEntriesAdapter:
        return PostgresCatalogEntriesAdapter(worker)


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE trace SET status = 'ready'",
        "DELETE FROM trace",
        "DELETE FROM procedure_instance",
        "UPDATE procedure_instance SET detection_rev = 'x'",
        "UPDATE evidence_pack SET status = 'published'",
        "UPDATE reviewer_account SET subject = 'x'",
        "UPDATE procrastinate_jobs SET args = '{}'",
        "DELETE FROM procrastinate_jobs",
    ],
)
def test_given_api_when_results_changed_then_refused(
    api: Engine, statement: str
) -> None:
    _check_refused(api, statement)


def test_given_api_when_trace_added_then_refused(api: Engine) -> None:
    with pytest.raises(ConflictError, match="SQLSTATE 42501"):
        PostgresCatalogEntriesAdapter(api).store_trace(TRACE)


def test_given_api_when_person_edits_then_data_of_the_endpoints_stays(
    api: Engine, worker: Engine
) -> None:
    store_instance(PostgresCatalogEntriesAdapter(worker))
    entries = PostgresCatalogEntriesAdapter(api)
    node = TopologyNode(name="Gate", type="gate", addresses=("192.0.2.1",))
    topology = SavedTopology(
        topology=TopologyMap(schema_version=1, trace=TRACE_ID, nodes=(node,)),
        saved_by="custodian01",
        saved_at=CREATED_AT,
    )
    again = REVIEW.model_copy(update={"submitted_at": NOW})

    for _ in range(2):
        entries.store_topology(topology)
    entries.store_manual_instance(MANUAL)
    entries.store_review(REVIEW, None)
    entries.store_review(again, REVIEW)

    assert entries.retrieve_topology(TRACE_ID) == topology
    assert entries.retrieve_instance(MANUAL.instance_id) == MANUAL
    assert entries.retrieve_review(REVIEW.instance_id, "c0ffee1") == again


def test_given_api_when_reviewer_claims_then_only_once(api: Engine) -> None:
    reviewer = PostgresReviewerAdapter(api)

    assert reviewer.claim(ReviewPerson(subject="lan"), CREATED_AT)
    assert not reviewer.claim(ReviewPerson(subject="minh"), CREATED_AT)


def test_given_api_when_job_queued_then_it_can_be_cancelled(
    api: Engine,
) -> None:
    url = _build_plain_url(api)
    connector = procrastinate.SyncPsycopgConnector(conninfo=url)
    with procrastinate.App(connector=connector).open() as app:
        jobs = ProcrastinateJobsAdapter(app)
        job_id = jobs.enqueue(PROBE)
        assert jobs.retrieve(job_id).request == PROBE
        assert not jobs.has_worker()
        assert jobs.cancel(job_id)
        assert jobs.retrieve(job_id).state is JobState.CANCELLED


def test_given_accounts_when_set_up_again_then_new_password_and_same_rights(
    database_url: str, accounts: list[Account], engine: Engine
) -> None:
    api, worker = accounts
    with engine.begin() as connection:
        # An older version, or a person, could give too much.
        connection.execute(text(f"GRANT ALL ON audit_event TO {api.name}"))
    changed = Account(api.name, uuid4().hex)

    set_up_accounts(database_url, changed, worker)

    for opened in _open(database_url, changed):
        PostgresAuditEventsAdapter(opened).store(build_entry())
        _check_refused(opened, "DELETE FROM audit_event")


def test_given_account_without_rights_when_set_up_then_no_statement_in_error(
    api: Engine,
) -> None:
    account = Account("psim_test_never", "secret-value")

    with pytest.raises(TemporaryError, match="SQLSTATE 42501") as caught:
        set_up_accounts(_build_plain_url(api), account, account)

    assert "secret-value" not in str(caught.value)
