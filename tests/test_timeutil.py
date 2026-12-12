import unittest
from datetime import datetime, timezone

from shipwell.models import ApiError
from shipwell.timeutil import is_overdue, parse_eta

NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


class TimeTests(unittest.TestCase):
    def test_none_stays_none(self):
        self.assertIsNone(parse_eta(None))

    def test_naive_timestamp_is_treated_as_utc(self):
        self.assertEqual(parse_eta("2026-01-20T10:00:00"), datetime(2026, 1, 20, 10, 0, tzinfo=timezone.utc))

    def test_offset_timestamp_is_converted_to_utc(self):
        parsed = parse_eta("2026-01-20T18:30:00+01:00")
        self.assertEqual(parsed, datetime(2026, 1, 20, 17, 30, tzinfo=timezone.utc))
        self.assertEqual(parsed.utcoffset().total_seconds(), 0)

    def test_garbage_is_a_422(self):
        with self.assertRaises(ApiError) as ctx:
            parse_eta("next tuesday")
        self.assertEqual(ctx.exception.status, 422)

    def test_overdue_rules(self):
        past = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.assertTrue(is_overdue(past, "in_transit", NOW))
        self.assertFalse(is_overdue(past, "delivered", NOW))
        self.assertFalse(is_overdue(None, "created", NOW))


if __name__ == "__main__":
    unittest.main()
