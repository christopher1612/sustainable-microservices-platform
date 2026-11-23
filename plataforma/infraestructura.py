"""Infrastructure services, which are not application edges.

This is the only exclusion list of the platform. The trace reader, the
front-end log reader and the engine read it from here: data stores (suffix
-db), the message broker and its queue consumer, and the trace collectors,
including the exporter calls to them (an OpenTelemetry exporter traces its own
TraceService/Export calls). An edge with one of them at either end does not
enter E, and R3 does not fire on it.
"""

NOMBRES = frozenset({"rabbitmq", "queue", "queue-master", "zipkin", "jaeger", "traceservice"})
SUFIJOS = ("-db",)


def es_infraestructura(nombre):
    lowered = (nombre or "").lower()
    return lowered in NOMBRES or lowered.endswith(SUFIJOS)
