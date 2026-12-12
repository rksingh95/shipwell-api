import unittest
from datetime import datetime, timezone

from shipwell.models import ApiError
from tests.helpers import make_service, new_body


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = make_service()

    def test_create_assigns_reference_and_event(self):
        shipment = self.service.create(new_body())
        self.assertEqual(shipment.reference, "SW-00001")
        self.assertEqual([e["kind"] for e in self.service.history(shipment.id)], ["created"])

    def test_missing_shipment_is_404(self):
        with self.assertRaises(ApiError) as ctx:
            self.service.get(99)
        self.assertEqual(ctx.exception.status, 404)

    def test_status_walks_forward_only(self):
        sid = self.service.create(new_body()).id
        self.service.update_status(sid, "packed")
        self.service.update_status(sid, "in_transit")
        with self.assertRaises(ApiError) as ctx:
            self.service.update_status(sid, "created")
        self.assertEqual(ctx.exception.status, 409)

    def test_delivery_enqueues_a_notification(self):
        sid = self.service.create(new_body()).id
        for status in ("packed", "in_transit", "delivered"):
            self.service.update_status(sid, status)
        job = self.service.queue.claim()
        self.assertEqual((job.kind, job.payload), ("notify", {"shipment_id": sid}))

    def test_list_filters_by_status(self):
        a = self.service.create(new_body()).id
        self.service.create(new_body())
        self.service.update_status(a, "packed")
        listing = self.service.list(1, 10, status="packed")
        self.assertEqual(listing["total"], 1)

    def test_event_counts_use_constant_queries(self):
        for _ in range(20):
            self.service.create(new_body())
        before = self.service.store.query_count
        listing = self.service.list_with_event_counts(1, 20)
        used = self.service.store.query_count - before
        self.assertEqual(len(listing["items"]), 20)
        self.assertLessEqual(used, 2, "used %d store calls for 20 shipments" % used)

    def test_event_counts_are_right(self):
        sid = self.service.create(new_body()).id
        self.service.update_status(sid, "packed")
        self.assertEqual(self.service.list_with_event_counts(1, 10)["items"][0]["event_count"], 2)

    def test_stats_are_cached_between_calls(self):
        self.service.create(new_body())
        self.service.stats()
        self.service.stats()
        self.assertEqual(self.service.cache.hits, 1)

    def test_stats_refresh_after_status_change(self):
        sid = self.service.create(new_body()).id
        self.assertEqual(self.service.stats()["by_status"], {"created": 1})
        self.service.update_status(sid, "packed")
        self.assertEqual(self.service.stats()["by_status"], {"packed": 1})

    def test_stats_refresh_after_create(self):
        self.service.create(new_body())
        self.assertEqual(self.service.stats()["total"], 1)
        self.service.create(new_body(weight_kg=1))
        self.assertEqual(self.service.stats()["total"], 2)

    def test_overdue_uses_the_service_clock(self):
        self.service.create(new_body(eta="2026-01-10T00:00:00Z"))
        self.service.create(new_body(eta="2026-02-10T00:00:00Z"))
        self.assertEqual(self.service.stats()["overdue"], 1)


if __name__ == "__main__":
    unittest.main()
