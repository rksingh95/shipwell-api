from datetime import datetime, timezone

from shipwell.api import Api
from shipwell.service import ShipmentService

FIXED_NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def make_service():
    return ShipmentService(now=lambda: FIXED_NOW)


def make_api():
    return Api(make_service())


def new_body(**overrides):
    body = {"destination": "Harbour depot", "weight_kg": 2.5}
    body.update(overrides)
    return body
