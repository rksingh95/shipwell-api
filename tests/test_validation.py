import unittest

from shipwell.models import ApiError
from shipwell.validation import validate_new_shipment, validate_status
from tests.helpers import new_body


class ValidationTests(unittest.TestCase):
    def test_valid_body_is_cleaned(self):
        clean = validate_new_shipment(new_body(destination="  Dockside  ", weight_kg=3))
        self.assertEqual(clean, {"destination": "Dockside", "weight_kg": 3.0, "eta": None})

    def test_body_must_be_an_object(self):
        with self.assertRaises(ApiError) as ctx:
            validate_new_shipment([1, 2])
        self.assertEqual(ctx.exception.status, 400)

    def test_destination_required(self):
        for bad in ("", "   ", None, 5):
            with self.assertRaises(ApiError):
                validate_new_shipment(new_body(destination=bad))

    def test_weight_must_be_a_number(self):
        for bad in ("2", None, True):
            with self.assertRaises(ApiError):
                validate_new_shipment(new_body(weight_kg=bad))

    def test_weight_must_be_positive_and_not_huge(self):
        for bad in (0, -4, 1000.5):
            with self.assertRaises(ApiError, msg="weight %r was accepted" % bad):
                validate_new_shipment(new_body(weight_kg=bad))

    def test_status_must_be_known(self):
        self.assertEqual(validate_status("packed"), "packed")
        with self.assertRaises(ApiError):
            validate_status("lost")


if __name__ == "__main__":
    unittest.main()
