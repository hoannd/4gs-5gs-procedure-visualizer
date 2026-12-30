"""Pages of a list, with a cursor (table B7-1)."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from psim_core.model.errors import InputDataError


@dataclass(frozen=True, slots=True)
class PageRequest:
    """The part of a list that a client wants."""

    limit: int
    # `next_cursor` of the page before. None asks for the first page.
    cursor: str | None = None


@dataclass(frozen=True, slots=True)
class Page[T]:
    """Some items of a list, and how to get the ones after them."""

    items: Sequence[T]
    # None for the last page.
    next_cursor: str | None


def cut_page[T](
    items: Sequence[T], get_id: Callable[[T], str], request: PageRequest
) -> Page[T]:
    """Return one page. The cursor is the ID of the last item before it.

    Raises:
        InputDataError: The list has no item with the ID of the cursor.
    """
    start = 0
    if request.cursor is not None:
        ids = [get_id(item) for item in items]
        if request.cursor not in ids:
            raise InputDataError(
                "the cursor does not fit this list, start with the first page"
            )
        start = ids.index(request.cursor) + 1
    end = start + request.limit
    page = items[start:end]
    return Page(page, get_id(page[-1]) if end < len(items) else None)
