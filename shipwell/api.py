"""Routing layer: (method, path, query, body) in, (status, json) out.

Kept separate from the HTTP server so it can be tested without sockets.
"""

import re
from typing import Callable, Dict, List, Optional, Tuple

from .models import ApiError
from .pagination import parse_page_args
from .service import ShipmentService

Response = Tuple[int, dict]


class Api:
    def __init__(self, service: Optional[ShipmentService] = None):
        self.service = service or ShipmentService()
        self._routes: List[Tuple[str, "re.Pattern", Callable]] = []
        self._add("GET", r"/health", self._health)
        self._add("GET", r"/shipments", self._list)
        self._add("POST", r"/shipments", self._create)
        self._add("GET", r"/shipments/with-events", self._list_with_events)
        self._add("GET", r"/shipments/(\d+)", self._get)
        self._add("PUT", r"/shipments/(\d+)/status", self._set_status)
        self._add("GET", r"/shipments/(\d+)/history", self._history)
        self._add("GET", r"/stats", self._stats)

    def _add(self, method: str, pattern: str, handler: Callable) -> None:
        self._routes.append((method, re.compile("^" + pattern + "$"), handler))

    def handle(self, method: str, path: str, query: Optional[Dict[str, str]] = None, body=None) -> Response:
        query = query or {}
        path_known = False
        for route_method, pattern, handler in self._routes:
            match = pattern.match(path)
            if not match:
                continue
            path_known = True
            if route_method != method:
                continue
            try:
                return handler(match.groups(), query, body)
            except ApiError as err:
                return err.status, {"error": err.message}
        if path_known:
            return 405, {"error": "method not allowed"}
        return 404, {"error": "no such route"}

    # --- handlers -----------------------------------------------------
    def _health(self, args, query, body) -> Response:
        return 200, {"ok": True}

    def _list(self, args, query, body) -> Response:
        page, per_page = parse_page_args(query)
        return 200, self.service.list(page, per_page, query.get("status"))

    def _list_with_events(self, args, query, body) -> Response:
        page, per_page = parse_page_args(query)
        return 200, self.service.list_with_event_counts(page, per_page)

    def _create(self, args, query, body) -> Response:
        shipment = self.service.create(body)
        return 201, shipment.to_dict()

    def _get(self, args, query, body) -> Response:
        return 200, self.service.get(int(args[0])).to_dict()

    def _set_status(self, args, query, body) -> Response:
        if not isinstance(body, dict):
            raise ApiError(400, "body must be a JSON object")
        shipment = self.service.update_status(int(args[0]), body.get("status"))
        return 200, shipment.to_dict()

    def _history(self, args, query, body) -> Response:
        return 200, {"events": self.service.history(int(args[0]))}

    def _stats(self, args, query, body) -> Response:
        return 200, self.service.stats()
