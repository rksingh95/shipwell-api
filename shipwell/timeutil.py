"""Time helpers. Everything stored by the service is UTC."""

from datetime import datetime, timezone
from typing import Optional

from .models import ApiError


def parse_eta(text: Optional[str]) -> Optional[datetime]:
    """Parse an ISO 8601 timestamp and normalise it to UTC.

    Timestamps without an offset are treated as UTC.
    """
    if text is None:
        return None
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        raise ApiError(422, "eta is not a valid ISO 8601 timestamp")
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def is_overdue(eta: Optional[datetime], status: str, now: datetime) -> bool:
    if eta is None or status in ("delivered", "cancelled"):
        return False
    return eta < now
