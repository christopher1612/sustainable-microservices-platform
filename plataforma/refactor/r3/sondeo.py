"""Minimal Zipkin-instrumented pair for the R3 mechanism check.

ROL=estado   application service. GET /estado returns the current state.
             POST /cambios records one unit of useful work; in MODO=aviso it
             then notifies the subscriber with POST /aviso.
ROL=tablero  consumer of that state.
             MODO=sondeo: GET /estado every PERIODO_S seconds, with or without work.
             MODO=aviso:  no timer; one GET /estado after each POST /aviso.

Every outgoing call is a Zipkin CLIENT span tagged with http.url,
http.request.size and http.response.size; every incoming call is a SERVER
span. Spans go to ZIPKIN_URL in Zipkin v2 JSON. Standard library only.
"""

import json
import os
import queue
import secrets
import signal
import sys
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROL = os.environ.get("ROL", "estado")
MODO = os.environ.get("MODO", "sondeo")
PERIODO_S = float(os.environ.get("PERIODO_S", "1"))
PUERTO = int(os.environ.get("PUERTO", "8080"))
ESTADO_URL = os.environ.get("ESTADO_URL", "http://estado:8080")
SUSCRIPTOR_URL = os.environ.get("SUSCRIPTOR_URL", "http://tablero:8080")
ZIPKIN_URL = os.environ.get("ZIPKIN_URL", "http://zipkin.jaeger.svc.cluster.local:9411/api/v2/spans")

_spans = queue.Queue()
_lock = threading.Lock()
_state = {"version": 0, "ultimo_cambio": None}


def _now_us():
    return int(time.time() * 1_000_000)


def _id():
    return secrets.token_hex(8)


def _record(span):
    _spans.put(span)


def _reporter():
    while True:
        time.sleep(1)
        batch = []
        while not _spans.empty():
            batch.append(_spans.get())
        if not batch:
            continue
        body = json.dumps(batch).encode()
        request = urllib.request.Request(ZIPKIN_URL, data=body, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(request, timeout=5).read()
        except Exception as exc:  # observation must not stop the component
            print(f"zipkin: {exc}", flush=True)


def call(method, url, body=None, parent=None):
    """One traced HTTP call. Returns (status, response bytes)."""
    trace_id = parent["traceId"] if parent else secrets.token_hex(16)
    span_id = _id()
    headers = {
        "X-B3-TraceId": trace_id,
        "X-B3-SpanId": span_id,
        "X-B3-Sampled": "1",
    }
    if parent:
        headers["X-B3-ParentSpanId"] = parent["id"]
    data = None if body is None else json.dumps(body).encode()
    if data is not None:
        headers["Content-Type"] = "application/json"
    start = _now_us()
    status, payload = 0, b""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=headers), timeout=5) as resp:
            status, payload = resp.status, resp.read()
    except Exception as exc:
        print(f"{method} {url}: {exc}", flush=True)
    span = {
        "traceId": trace_id,
        "id": span_id,
        "name": f"{method.lower()} {urllib.parse.urlparse(url).path}",
        "kind": "CLIENT",
        "timestamp": start,
        "duration": max(_now_us() - start, 1),
        "localEndpoint": {"serviceName": ROL},
        "tags": {
            "http.method": method,
            "http.url": url,
            "http.status_code": str(status),
            "http.request.size": str(len(data or b"")),
            "http.response.size": str(len(payload)),
        },
    }
    if parent:
        span["parentId"] = parent["id"]
    _record(span)
    return status, payload


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _server_span(self, start, status):
        trace_id = self.headers.get("X-B3-TraceId") or secrets.token_hex(16)
        span = {
            "traceId": trace_id,
            "id": _id(),
            "name": f"{self.command.lower()} {self.path}",
            "kind": "SERVER",
            "timestamp": start,
            "duration": max(_now_us() - start, 1),
            "localEndpoint": {"serviceName": ROL},
            "tags": {"http.method": self.command, "http.path": self.path, "http.status_code": str(status)},
        }
        parent = self.headers.get("X-B3-SpanId")
        if parent:
            span["parentId"] = parent
        _record(span)
        return span

    def _reply(self, status, body):
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _drain_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(length) if length else b""

    def do_GET(self):
        start = _now_us()
        if ROL == "estado" and self.path == "/estado":
            with _lock:
                body = dict(_state)
            self._reply(200, body)
            self._server_span(start, 200)
        elif self.path == "/salud":
            self._reply(200, {"rol": ROL, "modo": MODO})
        else:
            self._reply(404, {})

    def do_POST(self):
        start = _now_us()
        self._drain_body()
        if ROL == "estado" and self.path == "/cambios":
            with _lock:
                _state["version"] += 1
                _state["ultimo_cambio"] = start
                version = _state["version"]
            self._reply(201, {"version": version})
            span = self._server_span(start, 201)
            if MODO == "aviso":
                threading.Thread(target=call, args=("POST", f"{SUSCRIPTOR_URL}/aviso", {"version": version}, span), daemon=True).start()
        elif ROL == "tablero" and self.path == "/aviso" and MODO == "aviso":
            self._reply(202, {})
            span = self._server_span(start, 202)
            threading.Thread(target=call, args=("GET", f"{ESTADO_URL}/estado", None, span), daemon=True).start()
        else:
            self._reply(404, {})


def _poll():
    while True:
        call("GET", f"{ESTADO_URL}/estado")
        time.sleep(PERIODO_S)


def _stop(signum, frame):
    # As PID 1 the interpreter ignores SIGTERM by default; a terminating poller
    # would keep calling for the whole grace period.
    sys.exit(0)


def main():
    signal.signal(signal.SIGTERM, _stop)
    threading.Thread(target=_reporter, daemon=True).start()
    if ROL == "tablero" and MODO == "sondeo":
        threading.Thread(target=_poll, daemon=True).start()
    print(f"rol={ROL} modo={MODO} periodo={PERIODO_S}", flush=True)
    ThreadingHTTPServer(("", PUERTO), Handler).serve_forever()


if __name__ == "__main__":
    main()
