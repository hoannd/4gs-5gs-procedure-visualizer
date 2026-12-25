import pytest

from psim_core.test.catalog_entries_contract import CatalogEntriesContract
from psim_core.test.fake_catalog_entries_adapter import (
    FakeCatalogEntriesAdapter,
)


class TestFakeCatalogEntriesAdapter(CatalogEntriesContract):
    @pytest.fixture
    def entries(self) -> FakeCatalogEntriesAdapter:
        return FakeCatalogEntriesAdapter()
