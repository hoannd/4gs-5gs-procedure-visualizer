from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import Engine

from psim_adapters.postgres.postgres_reviewer_adapter import (
    PostgresReviewerAdapter,
)
from psim_core.model.review import ReviewPerson
from psim_core.test.catalog_samples import CREATED_AT

pytestmark = pytest.mark.integration


def test_given_many_accounts_when_claimed_at_once_then_one_gets_it(
    engine: Engine,
) -> None:
    reviewer = PostgresReviewerAdapter(engine)
    assert reviewer.retrieve() is None
    people = [ReviewPerson(subject=f"person{number}") for number in range(8)]

    with ThreadPoolExecutor() as pool:
        answers = list(
            pool.map(lambda item: reviewer.claim(item, CREATED_AT), people)
        )

    assert answers.count(True) == 1
    assert reviewer.retrieve() == people[answers.index(True)]


def test_given_account_when_stored_then_it_replaces_the_known_one(
    engine: Engine,
) -> None:
    reviewer = PostgresReviewerAdapter(engine)
    for name in ("lan", None):
        person = ReviewPerson(subject=f"subject of {name}", name=name)
        reviewer.store(person, CREATED_AT)
        assert reviewer.retrieve() == person
