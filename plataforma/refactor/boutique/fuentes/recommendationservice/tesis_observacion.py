# tesis_observacion.py (thesis, campaign B1): payload sizes on the client spans of
# recommendationservice. opentelemetry-instrumentation-grpc 0.60b1 records no message
# size; its client interceptor calls request_hook(span, request) before the call and
# response_hook(span, response) before ending the span. The attributes are the ones
# the Go wrapper writes (tesis_observacion.go):
#
#   rpc.request.size, rpc.response.size   ByteSize() of the message: the serialized,
#                                         uncompressed length (the service does not compress)
#   rpc.request.hash, rpc.response.hash   first 16 hex digits of the SHA-256 of the
#                                         deterministic serialization
#
# With tracing off the span is not recording and the hooks return at once.

import hashlib


def _huella(mensaje):
    try:
        return hashlib.sha256(mensaje.SerializeToString(deterministic=True)).hexdigest()[:16]
    except Exception:  # not a protobuf message
        return None


def tesis_peticion(span, peticion):
    if span is None or not span.is_recording():
        return
    span.set_attribute("rpc.request.size", peticion.ByteSize())
    h = _huella(peticion)
    if h:
        span.set_attribute("rpc.request.hash", h)


def tesis_respuesta(span, respuesta):
    if span is None or not span.is_recording() or respuesta is None:
        return
    span.set_attribute("rpc.response.size", respuesta.ByteSize())
    h = _huella(respuesta)
    if h:
        span.set_attribute("rpc.response.hash", h)
