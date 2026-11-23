"""Time windows over one Jaeger payload, and raw client-span rows.

A span belongs to the window that contains its own start time. Windows are
half-open, [start, end). A span outside every window enters none of them.

Raw rows keep every client span with all of its tags, so B(e), p(e), r(e)
and the silence rates can be recomputed later with the same reader,
without the cluster.
"""


def partir_por_tramos(payload, tramos):
    """Return {window: payload} holding only the spans that start in it."""
    return {
        nombre: _filtrar(payload, lambda span, a=inicio, b=fin: a <= (span.get("startTime") or 0) < b)
        for nombre, (inicio, fin) in tramos.items()
    }


def filas_cliente(payload, tramos, **contexto):
    filas = []
    for trace in payload.get("data") or []:
        processes = trace.get("processes") or {}
        for span in trace.get("spans") or []:
            tags = {tag.get("key"): tag.get("value") for tag in span.get("tags") or []}
            if tags.get("span.kind") != "client":
                continue
            process = processes.get(span.get("processID")) or {}
            inicio = span.get("startTime") or 0
            filas.append(
                {
                    **contexto,
                    "tramo": _tramo(inicio, tramos),
                    "trace": span.get("traceID") or trace.get("traceID"),
                    "span": span.get("spanID"),
                    "inicio_us": inicio,
                    "duracion_us": span.get("duration"),
                    "servicio": process.get("serviceName"),
                    "operacion": span.get("operationName"),
                    "tags": tags,
                }
            )
    filas.sort(key=lambda fila: (fila["inicio_us"], fila["span"] or ""))
    return filas


def payload_de_filas(filas):
    """Rebuild a Jaeger-shaped payload that edges_from_jaeger reads."""
    processes = {}
    spans = []
    for fila in filas:
        servicio = fila["servicio"]
        pid = processes.setdefault(servicio, f"p{len(processes) + 1}")
        spans.append(
            {
                "traceID": fila["trace"],
                "spanID": fila["span"],
                "processID": pid,
                "startTime": fila["inicio_us"],
                "duration": fila.get("duracion_us"),
                "operationName": fila.get("operacion"),
                "tags": [{"key": key, "value": value} for key, value in fila["tags"].items()],
            }
        )
    return {
        "data": [
            {
                "traceID": "filas",
                "processes": {pid: {"serviceName": servicio} for servicio, pid in processes.items()},
                "spans": spans,
            }
        ]
    }


def _filtrar(payload, keep):
    data = []
    for trace in payload.get("data") or []:
        spans = [span for span in trace.get("spans") or [] if keep(span)]
        if spans:
            data.append({**trace, "spans": spans})
    return {"data": data}


def _tramo(inicio, tramos):
    for nombre, (a, b) in tramos.items():
        if a <= inicio < b:
            return nombre
    return None
