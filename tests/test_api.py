import unittest

from tests.helpers import make_api, new_body


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.api = make_api()

    def test_health(self):
        self.assertEqual(self.api.handle("GET", "/health"), (200, {"ok": True}))

    def test_create_returns_201_and_the_shipment(self):
        status, body = self.api.handle("POST", "/shipments", body=new_body())
        self.assertEqual(status, 201)
        self.assertEqual(body["reference"], "SW-00001")

    def test_get_after_create(self):
        _, created = self.api.handle("POST", "/shipments", body=new_body())
        status, body = self.api.handle("GET", "/shipments/%d" % created["id"])
        self.assertEqual((status, body["destination"]), (200, "Hamburg depot"))

    def test_unknown_shipment_is_404(self):
        self.assertEqual(self.api.handle("GET", "/shipments/7")[0], 404)

    def test_unknown_route_is_404_and_wrong_method_is_405(self):
        self.assertEqual(self.api.handle("GET", "/nope")[0], 404)
        self.assertEqual(self.api.handle("DELETE", "/shipments")[0], 405)

    def test_invalid_body_is_422(self):
        self.assertEqual(self.api.handle("POST", "/shipments", body={"weight_kg": 1})[0], 422)

    def test_list_reports_totals(self):
        for _ in range(5):
            self.api.handle("POST", "/shipments", body=new_body())
        status, body = self.api.handle("GET", "/shipments", {"per_page": "2"})
        self.assertEqual((status, body["total"], body["pages"]), (200, 5, 3))

    def test_bad_page_args_are_400(self):
        self.assertEqual(self.api.handle("GET", "/shipments", {"page": "0"})[0], 400)

    def test_status_update_and_conflict(self):
        _, created = self.api.handle("POST", "/shipments", body=new_body())
        path = "/shipments/%d/status" % created["id"]
        self.assertEqual(self.api.handle("PUT", path, body={"status": "packed"})[0], 200)
        self.assertEqual(self.api.handle("PUT", path, body={"status": "delivered"})[0], 409)
        self.assertEqual(self.api.handle("PUT", path, body={"status": "bogus"})[0], 422)
        self.assertEqual(self.api.handle("PUT", path, body="packed")[0], 400)

    def test_history_and_stats(self):
        _, created = self.api.handle("POST", "/shipments", body=new_body())
        _, hist = self.api.handle("GET", "/shipments/%d/history" % created["id"])
        self.assertEqual(hist["events"][0]["kind"], "created")
        self.assertEqual(self.api.handle("GET", "/stats")[1]["total"], 1)

    def test_with_events_route_is_not_swallowed_by_id_route(self):
        self.api.handle("POST", "/shipments", body=new_body())
        status, body = self.api.handle("GET", "/shipments/with-events")
        self.assertEqual((status, body["items"][0]["event_count"]), (200, 1))


if __name__ == "__main__":
    unittest.main()
