"""The R3 component emits real Zipkin client spans with both size tags."""

import importlib.util
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SONDEO = Path(__file__).resolve().parents[1] / "refactor" / "r3" / "sondeo.py"


def _load():
    spec = importlib.util.spec_from_file_location("sondeo", SONDEO)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _Fixed(BaseHTTPRequestHandler):
    body = b'{"version": 3}'

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Length", str(len(self.body)))
        self.end_headers()
        self.wfile.write(self.body)

    do_POST = do_GET


def _serve(test, handler):
    """Start a server on a free port; stop it and close its socket when the test ends."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    test.addCleanup(server.server_close)
    test.addCleanup(server.shutdown)
    return server


def _drain(module):
    spans = []
    while not module._spans.empty():
        spans.append(module._spans.get())
    return spans


class SondeoTests(unittest.TestCase):
    def setUp(self):
        self.sondeo = _load()
        self.sondeo.ROL = "tablero"
        self.server = _serve(self, _Fixed)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def test_client_span_carries_url_and_both_sizes(self):
        status, payload = self.sondeo.call("POST", f"{self.url}/aviso", {"version": 1})
        span = _drain(self.sondeo)[0]
        self.assertEqual(status, 200)
        self.assertEqual(span["kind"], "CLIENT")
        self.assertEqual(span["localEndpoint"]["serviceName"], "tablero")
        self.assertEqual(span["tags"]["http.url"], f"{self.url}/aviso")
        self.assertEqual(span["tags"]["http.request.size"], str(len(b'{"version": 1}')))
        self.assertEqual(span["tags"]["http.response.size"], str(len(payload)))

    def test_child_span_keeps_the_trace_of_its_parent(self):
        parent = {"traceId": "a" * 32, "id": "b" * 16}
        self.sondeo.call("GET", f"{self.url}/estado", parent=parent)
        span = _drain(self.sondeo)[0]
        self.assertEqual(span["traceId"], "a" * 32)
        self.assertEqual(span["parentId"], "b" * 16)

    def test_estado_notifies_the_subscriber_only_in_aviso_mode(self):
        received = []

        class _Subscriber(_Fixed):
            def do_POST(self):
                received.append(self.path)
                _Fixed.do_POST(self)

        subscriber = _serve(self, _Subscriber)
        self.sondeo.ROL = "estado"
        self.sondeo.SUSCRIPTOR_URL = f"http://127.0.0.1:{subscriber.server_address[1]}"
        estado = _serve(self, self.sondeo.Handler)
        base = f"http://127.0.0.1:{estado.server_address[1]}"

        self.sondeo.MODO = "sondeo"
        self.sondeo.call("POST", f"{base}/cambios", {})
        time.sleep(0.3)
        self.assertEqual(received, [])

        self.sondeo.MODO = "aviso"
        self.sondeo.call("POST", f"{base}/cambios", {})
        time.sleep(0.3)
        self.assertEqual(received, ["/aviso"])


if __name__ == "__main__":
    unittest.main()
