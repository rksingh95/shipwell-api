"""Thin http.server wrapper around Api. Run: python3 -m shipwell.server"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlparse

from .api import Api


def make_handler(api: Api):
    class Handler(BaseHTTPRequestHandler):
        def _respond(self, method: str) -> None:
            parsed = urlparse(self.path)
            body = None
            length = int(self.headers.get("Content-Length") or 0)
            if length:
                raw = self.rfile.read(length)
                try:
                    body = json.loads(raw)
                except ValueError:
                    self._send(400, {"error": "invalid JSON"})
                    return
            status, payload = api.handle(method, parsed.path, dict(parse_qsl(parsed.query)), body)
            self._send(status, payload)

        def _send(self, status: int, payload: dict) -> None:
            data = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self._respond("GET")

        def do_POST(self):
            self._respond("POST")

        def do_PUT(self):
            self._respond("PUT")

        def log_message(self, fmt, *args):  # keep test output quiet
            pass

    return Handler


def serve(host: str = "127.0.0.1", port: int = 8080) -> None:
    server = ThreadingHTTPServer((host, port), make_handler(Api()))
    print("shipwell listening on http://%s:%d" % (host, port))
    server.serve_forever()


if __name__ == "__main__":
    serve()
