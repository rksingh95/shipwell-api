"""One smoke test over a real socket on localhost."""

import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from shipwell.api import Api
from shipwell.server import make_handler


class ServerSmokeTest(unittest.TestCase):
    def test_post_then_get_over_http(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Api()))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = "http://127.0.0.1:%d" % server.server_address[1]
            req = urllib.request.Request(
                base + "/shipments",
                data=json.dumps({"destination": "North Pier", "weight_kg": 1.5}).encode(),
                method="POST",
            )
            with urllib.request.urlopen(req) as resp:
                created = json.load(resp)
            with urllib.request.urlopen("%s/shipments/%d" % (base, created["id"])) as resp:
                fetched = json.load(resp)
            self.assertEqual(fetched["reference"], created["reference"])
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
