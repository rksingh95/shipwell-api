"""Business logic. No HTTP in here."""

from datetime import datetime, timezone
from typing import Callable, List, Optional

from .cache import TTLCache
from .jobs import JobQueue
from .models import TRANSITIONS, ApiError, Shipment
from .pagination import paginate
from .store import Store
from .timeutil import is_overdue, parse_eta
from .validation import validate_new_shipment, validate_status


class ShipmentService:
    def __init__(
        self,
        store: Optional[Store] = None,
        cache: Optional[TTLCache] = None,
        queue: Optional[JobQueue] = None,
        now: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    ):
        self.store = store or Store()
        self.cache = cache or TTLCache()
        self.queue = queue or JobQueue()
        self.now = now

    # --- commands -----------------------------------------------------
    def create(self, body: dict) -> Shipment:
        clean = validate_new_shipment(body)
        eta = parse_eta(clean["eta"])
        shipment = self.store.add_shipment(clean["destination"], clean["weight_kg"], eta)
        self.store.add_event(shipment.id, "created")
        self.cache.invalidate("stats")
        return shipment

    def get(self, shipment_id: int) -> Shipment:
        shipment = self.store.get_shipment(shipment_id)
        if shipment is None:
            raise ApiError(404, "shipment %d not found" % shipment_id)
        return shipment

    def update_status(self, shipment_id: int, new_status) -> Shipment:
        validate_status(new_status)
        shipment = self.get(shipment_id)
        if new_status not in TRANSITIONS[shipment.status]:
            raise ApiError(409, "cannot go from %s to %s" % (shipment.status, new_status))
        shipment.status = new_status
        self.store.add_event(shipment.id, "status:" + new_status)
        self.cache.invalidate("stats")
        if new_status == "delivered":
            self.queue.enqueue("notify", {"shipment_id": shipment.id})
        return shipment

    # --- queries ------------------------------------------------------
    def list(self, page: int, per_page: int, status: Optional[str] = None) -> dict:
        shipments = self.store.all_shipments()
        if status:
            validate_status(status)
            shipments = [s for s in shipments if s.status == status]
        result = paginate(shipments, page, per_page)
        result["items"] = [s.to_dict() for s in result["items"]]
        return result

    def list_with_event_counts(self, page: int, per_page: int) -> dict:
        result = paginate(self.store.all_shipments(), page, per_page)
        counts = self.store.event_counts()
        rows = []
        for shipment in result["items"]:
            row = shipment.to_dict()
            row["event_count"] = counts.get(shipment.id, 0)
            rows.append(row)
        result["items"] = rows
        return result

    def stats(self) -> dict:
        cached = self.cache.get("stats")
        if cached is not None:
            return cached
        shipments = self.store.all_shipments()
        by_status = {}
        for s in shipments:
            by_status[s.status] = by_status.get(s.status, 0) + 1
        now = self.now()
        data = {
            "total": len(shipments),
            "by_status": by_status,
            "overdue": sum(1 for s in shipments if is_overdue(s.eta, s.status, now)),
            "total_weight_kg": round(sum(s.weight_kg for s in shipments), 3),
        }
        self.cache.set("stats", data)
        return data

    def history(self, shipment_id: int) -> List[dict]:
        self.get(shipment_id)
        return [{"kind": e.kind, "note": e.note} for e in self.store.events_for(shipment_id)]
