"""Query of each list that comes in pages (table B7-1)."""

from typing import Final

from pydantic import BaseModel, ConfigDict, Field

from psim_core.model.paging import PageRequest

_PAGE_SIZE: Final = 100
_PAGE_LIMIT: Final = 500


class PageParameters(BaseModel):
    """Which page of a list to return."""

    model_config = ConfigDict(extra="forbid")

    limit: int = Field(default=_PAGE_SIZE, ge=1, le=_PAGE_LIMIT)
    # `next_cursor` of the page before.
    cursor: str | None = None

    def build_page(self) -> PageRequest:
        """Return the page in the form of the use cases."""
        return PageRequest(self.limit, self.cursor)
