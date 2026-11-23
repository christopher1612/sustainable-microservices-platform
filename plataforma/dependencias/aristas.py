"""Directed application edges from a Jaeger query payload.

A server span does not name its caller. b(e) is the request body plus the
response body of every client span of the edge. The target is the HTTP host
when the span has one; OpenTelemetry gRPC client spans carry no URL, so their
target is the gRPC service named in rpc.service or rpc.method. The sizes are
http.request.size and http.response.size; a span without the HTTP tag of one
side takes rpc.request.size or rpc.response.size (the gRPC payload sizes that
the Online Boutique images write, plataforma/refactor/boutique). A missing size
is not zero: if any span lacks the size of either side, the edge has no bytes. Each edge keeps the
protocols its spans report (rpc.system, or http for HTTP tags) and the
request and response bytes apart.
"""

import ipaddress
from urllib.parse import urlparse

if __package__ and "." in __package__:
    from ..infraestructura import es_infraestructura
else:
    # Subpackage loaded top-level, with plataforma/ on sys.path.
    from infraestructura import es_infraestructura

REQUEST_SIZE = "http.request.size"
RESPONSE_SIZE = "http.response.size"
# Aliases read only when the HTTP tag is absent: payload bytes of a gRPC message.
RPC_REQUEST_SIZE = "rpc.request.size"
RPC_RESPONSE_SIZE = "rpc.response.size"


def edges_from_jaeger(payload):
    return aristas_y_descartes(payload)[0]


def aristas_y_descartes(payload):
    """The edges, and the spans the reading left out counted by reason.

    Reasons: no_cliente (not a client span), sin_servicio (no caller service),
    destino_no_resuelto, infraestructura (a store, broker or collector at either
    end), auto_llamada and duplicados (a span already read).
    """
    counts = {}
    seen = set()
    descartes = {}
    for trace in _traces(payload):
        processes = trace.get("processes") or {}
        for span in trace.get("spans") or []:
            edge, motivo = _client_edge(span, processes)
            if edge is None:
                descartes[motivo] = descartes.get(motivo, 0) + 1
                continue
            # A trace repeated in the payload is one set of calls, not two.
            span_id = span.get("spanID")
            if span_id:
                identity = (span.get("traceID") or trace.get("traceID"), span_id)
                if identity in seen:
                    descartes["duplicados"] = descartes.get("duplicados", 0) + 1
                    continue
                seen.add(identity)
            key = (edge["source"], edge["target"])
            current = counts.setdefault(key, {"calls": 0, "sized": 0, "request": 0, "response": 0, "protocols": set()})
            current["calls"] += 1
            if edge["protocol"]:
                current["protocols"].add(edge["protocol"])
            if edge["sizes"] is not None:
                current["sized"] += 1
                current["request"] += edge["sizes"][0]
                current["response"] += edge["sizes"][1]
    edges = [_edge_row(source, target, value) for (source, target), value in sorted(counts.items())]
    return edges, {motivo: descartes[motivo] for motivo in sorted(descartes)}


def _traces(payload):
    """The trace list of a Jaeger query answer. Any other document is invalid data, not zero edges."""
    if isinstance(payload, dict) and payload.get("errors"):
        raise ValueError(f"la consulta de Jaeger devolvió errores: {payload['errors']}")
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        hint = ""
        if isinstance(payload, dict) and "resourceSpans" in payload:
            hint = " El documento parece OTLP/JSON, que este lector no lee."
        raise ValueError(
            "formato no reconocido: se espera la respuesta de la API de consulta de Jaeger, "
            f"un objeto con la lista de trazas en «data».{hint}"
        )
    traces = payload["data"]
    if not all(isinstance(trace, dict) for trace in traces):
        raise ValueError("formato no reconocido: cada elemento de «data» debe ser una traza (un objeto)")
    return traces


def _edge_row(source, target, value):
    complete = value["sized"] == value["calls"]
    request = value["request"] if complete else None
    response = value["response"] if complete else None
    return {
        "source": source,
        "target": target,
        "calls": value["calls"],
        "bytes": request + response if complete else None,
        "bytes_peticion": request,
        "bytes_respuesta": response,
        "spans_con_tamano": value["sized"],
        "protocolos": sorted(value["protocols"]),
    }


def _client_edge(span, processes):
    """(edge, None) for a client span between two application services, or (None, reason)."""
    tags = {tag.get("key"): tag.get("value") for tag in span.get("tags") or []}
    if tags.get("span.kind") != "client":
        return None, "no_cliente"
    source = _service_name(processes.get(span.get("processID")) or {})
    target = _target(tags)
    if not source:
        return None, "sin_servicio"
    if not target:
        return None, "destino_no_resuelto"
    if es_infraestructura(source) or es_infraestructura(target):
        return None, "infraestructura"
    if source == target:
        return None, "auto_llamada"
    return {"source": source, "target": target, "sizes": span_sizes(tags), "protocol": _protocol(tags)}, None


def _protocol(tags):
    """The protocol the span reports: rpc.system (or rpc.system.name), or http for HTTP tags."""
    system = tags.get("rpc.system") or tags.get("rpc.system.name")
    if system:
        return str(system)
    if any(isinstance(key, str) and key.startswith("http.") for key in tags):
        return "http"
    return None


def _service_name(process):
    return process.get("serviceName")


def _target(tags):
    destino = destino_de_etiquetas(tags)
    return destino[0] if destino else None


def destino_de_etiquetas(tags):
    """(service, how) for the destination of a client span, or None if no strategy resolves it.

    how is anfitrion (http.host, http.url or peer.hostname), rpc (rpc.service or
    rpc.method) or peer (peer.service), the strategies of 01 §1.1 in this reader's order.
    """
    # In these Zipkin client spans, peer.service repeats the caller.
    # The destination host is http.host or the host of http.url.
    for key in ("http.host", "http.url", "peer.hostname"):
        value = tags.get(key)
        if not value:
            continue
        name = servicio_de_anfitrion(urlparse(value if "://" in value else f"//{value}").hostname)
        if name:
            return name, "anfitrion"
    service = _grpc_service(tags)
    if service:
        return service, "rpc"
    peer = tags.get("peer.service")
    if peer:
        return peer.split(":")[0], "peer"
    return None


def servicio_de_anfitrion(host):
    """Service name of a host: its first DNS label. A literal IP or localhost names no service."""
    if not host or host.lower() == "localhost":
        return None
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return host.split(".")[0]
    return None


def _grpc_service(tags):
    """hipstershop.CartService (rpc.service, or rpc.method before "/") becomes cartservice."""
    qualified = tags.get("rpc.service")
    if not qualified:
        method = (tags.get("rpc.method") or "").lstrip("/")
        if "/" not in method:
            return None
        qualified = method.split("/")[0]
    return qualified.split(".")[-1].lower() or None


def span_sizes(tags):
    """Return (request, response) bytes, or None unless both sides have a size.

    Each side reads its HTTP tag and, if that is absent, its gRPC alias.
    """
    request = _size(tags, REQUEST_SIZE)
    if request is None:
        request = _size(tags, RPC_REQUEST_SIZE)
    response = _size(tags, RESPONSE_SIZE)
    if response is None:
        response = _size(tags, RPC_RESPONSE_SIZE)
    if request is None or response is None:
        return None
    return request, response


def _size(tags, key):
    value = tags.get(key)
    if value in (None, ""):
        return None
    if isinstance(value, bool) or (isinstance(value, float) and not value.is_integer()):
        raise ValueError(f"{key}={value!r} no es un número entero de bytes")
    try:
        size = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{key}={value!r} no es un número entero de bytes") from None
    if size < 0:
        raise ValueError(f"{key}={value!r} es negativo")
    return size


def tasas_silencio(meseta_edges, silencio_edges, duracion_meseta_s=60, duracion_silencio_s=60):
    """Build per-edge silence rates from the same Jaeger source as E."""
    meseta = {(row["source"], row["target"]): row["calls"] for row in meseta_edges}
    silencio = {(row["source"], row["target"]): row["calls"] for row in silencio_edges}
    rows = []
    for source, target in sorted(set(meseta) | set(silencio)):
        rows.append(
            {
                "source": source,
                "target": target,
                "llamadas_meseta": meseta.get((source, target), 0),
                "llamadas_silencio": silencio.get((source, target), 0),
                "duracion_meseta_s": duracion_meseta_s,
                "duracion_silencio_s": duracion_silencio_s,
            }
        )
    return rows
