"""In-memory storage. Every public method counts as one 'query'."""

import threading
from typing import Dict, List, Optional

from .models import Event, Shipment


class Store:
    def __init__(self):
        self._lock = threading.Lock()
        self._shipments: Dict[int, Shipment] = {}
        self._events: List[Event] = []
        self._next_id = 1
        self.query_count = 0

    def add_shipment(self, destination: str, weight_kg: float, eta) -> Shipment:
        with self._lock:
            self.query_count += 1
            sid = self._next_id
            self._next_id += 1
            shipment = Shipment(
                id=sid,
                reference="SW-%05d" % sid,
                destination=destination,
                weight_kg=weight_kg,
                eta=eta,
            )
            self._shipments[sid] = shipment
            return shipment

    def get_shipment(self, shipment_id: int) -> Optional[Shipment]:
        self.query_count += 1
        return self._shipments.get(shipment_id)

    def all_shipments(self) -> List[Shipment]:
        self.query_count += 1
        return sorted(self._shipments.values(), key=lambda s: s.id)

    def add_event(self, shipment_id: int, kind: str, note: str = "") -> Event:
        with self._lock:
            self.query_count += 1
            event = Event(shipment_id, kind, note)
            self._events.append(event)
            return event

    def events_for(self, shipment_id: int) -> List[Event]:
        self.query_count += 1
        return [e for e in self._events if e.shipment_id == shipment_id]

    def event_counts(self) -> Dict[int, int]:
        """Event count per shipment id, in a single pass."""
        self.query_count += 1
        counts: Dict[int, int] = {}
        for event in self._events:
            counts[event.shipment_id] = counts.get(event.shipment_id, 0) + 1
        return counts
