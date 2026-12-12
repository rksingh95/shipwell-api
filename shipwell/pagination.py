"""Page-number pagination."""

from math import ceil
from typing import List, Sequence

from .models import ApiError

DEFAULT_PER_PAGE = 10
MAX_PER_PAGE = 100


def parse_page_args(query: dict):
    """Read page and per_page from a query dict of strings."""
    try:
        page = int(query.get("page", 1))
        per_page = int(query.get("per_page", DEFAULT_PER_PAGE))
    except (TypeError, ValueError):
        raise ApiError(400, "page and per_page must be integers")
    if page < 1 or per_page < 1 or per_page > MAX_PER_PAGE:
        raise ApiError(400, "page must be >= 1 and per_page between 1 and %d" % MAX_PER_PAGE)
    return page, per_page


def paginate(items: Sequence, page: int, per_page: int) -> dict:
    total = len(items)
    pages = max(1, ceil(total / per_page))
    start = (page - 1) * per_page
    end = start + per_page
    window: List = list(items[start:end])
    return {
        "items": window,
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
        "has_next": page < pages,
    }
