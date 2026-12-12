"""Plain data types shared across the service."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

STATUSES = ("created", "packed", "in_transit", "delivered", "cancelled")

# A shipment may only move forward along these edges.
TRANSITIONS = {
    "created": {"packed", "cancelled"},
    "packed": {"in_transit", "cancelled"},
    "in_transit": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}


@dataclass
class Shipment:
    id: int
    reference: str
    destination: str
    weight_kg: float
    eta: Optional[datetime] = None  # always timezone-aware UTC when set
    status: str = "created"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "reference": self.reference,
            "destination": self.destination,
            "weight_kg": self.weight_kg,
            "eta": self.eta.isoformat() if self.eta else None,
            "status": self.status,
        }


@dataclass
class Event:
    shipment_id: int
    kind: str
    note: str = ""


@dataclass
class Job:
    id: int
    kind: str
    payload: dict = field(default_factory=dict)
    status: str = "pending"  # pending, running, done, failed
    error: Optional[str] = None


class ApiError(Exception):
    """Raised by the service layer; the API turns it into an HTTP response."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message
