"""Input validation for incoming JSON bodies."""

from .models import ApiError, STATUSES

MAX_WEIGHT_KG = 1000.0
MAX_DESTINATION_LEN = 120


def validate_new_shipment(body: dict) -> dict:
    """Return a cleaned copy of body or raise ApiError(422)."""
    if not isinstance(body, dict):
        raise ApiError(400, "body must be a JSON object")

    destination = body.get("destination")
    if not isinstance(destination, str) or not destination.strip():
        raise ApiError(422, "destination is required")
    if len(destination) > MAX_DESTINATION_LEN:
        raise ApiError(422, "destination is too long")

    weight = body.get("weight_kg")
    if isinstance(weight, bool) or not isinstance(weight, (int, float)):
        raise ApiError(422, "weight_kg must be a number")
    if weight <= 0 or weight > MAX_WEIGHT_KG:
        raise ApiError(422, "weight_kg must be between 0 and %g" % MAX_WEIGHT_KG)

    eta = body.get("eta")
    if eta is not None and not isinstance(eta, str):
        raise ApiError(422, "eta must be an ISO 8601 string")

    return {"destination": destination.strip(), "weight_kg": float(weight), "eta": eta}


def validate_status(value) -> str:
    if value not in STATUSES:
        raise ApiError(422, "unknown status %r" % (value,))
    return value
