# tesis_recomendacion.py (thesis, campaigns B5 and B6): the catalogue read of
# recommendationservice, switched by a flag, and its control point.
#
# Upstream ListRecommendations asks productcatalogservice for the whole catalogue
# (ListProducts: every product with name, description, picture, price and categories) and
# uses only the ids. With the flag solo_ids it asks for the ids alone
# (ProductCatalogService.ListProductIds of the thesis productcatalogservice, the same ids in
# the same order), so the rest of ListRecommendations runs on the same list and gives the
# same answer for the same random state.
#
#   solo_ids             false (default): ListProducts, as upstream. true: ListProductIds.
#   catalogo_en_proceso  false (default). true (B6, rule R1 library variant on the catalogue):
#                        the ids are read in process from products.json, the upstream file of
#                        productcatalogservice copied into the image at build time, in its
#                        order (the order of ListProducts); no call. It takes precedence over
#                        solo_ids.
#
#   GET  /admin/estado   -> {"solo_ids": false, "catalogo_en_proceso": false}
#   POST /admin/brazo    {"solo_ids": true} -> the state in force after the change
#   GET  /admin/llamadas -> {"total": N, "por_servicio": {"productcatalogservice": n},
#                            "por_metodo": {"hipstershop.ProductCatalogService/ListProducts": n, ...},
#                            "por_rpc": {"ListProducts": n, "ListProductIds": n}}
#                           catalogue calls ended since the process started (they are all
#                           the client RPCs of the service); por_rpc has keys without dots,
#                           for the counters of the campaign plans.
#
# The control point listens on TESIS_ADMIN_PORT (8081 by default) in a daemon thread; the
# gRPC server keeps its port. Start values: TESIS_SOLO_IDS=1, TESIS_CATALOGO_EN_PROCESO=1. A
# change applies to the next request; an unknown flag or a bad value is rejected with 400 and
# changes nothing.
#
# The service has no generated stub for ListProductIds (its demo_pb2 is the upstream one
# and the image has no protoc): the answer type is built at start from a descriptor with
# the same field number and type as the thesis proto (message ProductIds {repeated string
# ids = 1;}), which gives the same wire format, and the method is called with
# channel.unary_unary on the service's own channel, so the OpenTelemetry client
# interceptor and the size hooks (tesis_observacion.py) see it like any other call.

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from google.protobuf import descriptor_pb2, descriptor_pool, message_factory

import demo_pb2

SERVICIO = "hipstershop.ProductCatalogService"
_lock = threading.Lock()
_estado = {"solo_ids": os.environ.get("TESIS_SOLO_IDS") == "1",
           "catalogo_en_proceso": os.environ.get("TESIS_CATALOGO_EN_PROCESO") == "1"}
_ids_locales = None
CATALOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "products.json")
_llamadas = {}
_list_product_ids = None


def _tipo_product_ids():
    fdp = descriptor_pb2.FileDescriptorProto(name="tesis_ids.proto", package="tesis", syntax="proto3")
    m = fdp.message_type.add(name="ProductIds")
    m.field.add(name="ids", number=1, type=descriptor_pb2.FieldDescriptorProto.TYPE_STRING,
                label=descriptor_pb2.FieldDescriptorProto.LABEL_REPEATED)
    pool = descriptor_pool.DescriptorPool()
    pool.Add(fdp)
    return message_factory.GetMessageClass(pool.FindMessageTypeByName("tesis.ProductIds"))


ProductIds = _tipo_product_ids()


def _contar(metodo):
    with _lock:
        _llamadas[metodo] = _llamadas.get(metodo, 0) + 1


def solo_ids():
    return _estado["solo_ids"]


def configurar(channel):
    """The ListProductIds callable on the catalogue channel (called once at start)."""
    global _list_product_ids
    _list_product_ids = channel.unary_unary(
        f"/{SERVICIO}/ListProductIds",
        request_serializer=demo_pb2.Empty.SerializeToString,
        response_deserializer=ProductIds.FromString)


def ids_locales():
    """The ids of products.json, in order (read once)."""
    global _ids_locales
    if _ids_locales is None:
        with open(CATALOGO, encoding="utf-8") as f:
            _ids_locales = [p["id"] for p in json.load(f)["products"]]
    return list(_ids_locales)


def ids_catalogo(stub):
    """The catalogue ids, in catalogue order: by ListProducts (upstream), ListProductIds or in process."""
    if _estado["catalogo_en_proceso"]:
        return ids_locales()
    if solo_ids():
        try:
            return list(_list_product_ids(demo_pb2.Empty()).ids)
        finally:
            _contar(f"{SERVICIO}/ListProductIds")
    try:
        cat_response = stub.ListProducts(demo_pb2.Empty())
        return [x.id for x in cat_response.products]
    finally:
        _contar(f"{SERVICIO}/ListProducts")


def aplicar(cambios):
    """Validates every change and then applies all of them; (code, state or error)."""
    if not isinstance(cambios, dict):
        return 400, {"error": "a JSON object is expected", "estado": dict(_estado)}
    for clave, valor in cambios.items():
        if clave not in _estado:
            return 400, {"error": f"unknown flag: {clave}", "estado": dict(_estado)}
        if not isinstance(valor, bool):
            return 400, {"error": f"flag {clave} must be true or false", "estado": dict(_estado)}
    with _lock:
        _estado.update(cambios)
        return 200, dict(_estado)


def llamadas():
    with _lock:
        metodos = dict(_llamadas)
    servicios, rpc = {}, {"ListProducts": 0, "ListProductIds": 0}  # las dos, aunque valgan 0
    for m, n in metodos.items():
        s = m.split("/", 1)[0].rsplit(".", 1)[-1].lower()
        servicios[s] = servicios.get(s, 0) + n
        corto = m.rsplit("/", 1)[-1]
        rpc[corto] = rpc.get(corto, 0) + n
    return {"total": sum(metodos.values()), "por_servicio": servicios, "por_metodo": metodos, "por_rpc": rpc}


class _Admin(BaseHTTPRequestHandler):
    def _responder(self, codigo, cuerpo):
        datos = json.dumps(cuerpo).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        if self.path == "/admin/estado":
            self._responder(200, dict(_estado))
        elif self.path == "/admin/llamadas":
            self._responder(200, llamadas())
        elif self.path == "/admin/brazo":
            self._responder(405, {"error": "POST only", "estado": dict(_estado)})
        else:
            self._responder(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/admin/brazo":
            self._responder(404, {"error": "not found"})
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            cambios = json.loads(self.rfile.read(n) or b"null")
        except (ValueError, json.JSONDecodeError) as e:
            self._responder(400, {"error": str(e), "estado": dict(_estado)})
            return
        self._responder(*aplicar(cambios))

    def log_message(self, *args):  # no access log
        pass


def servir_admin(puerto=None):
    """Starts the control point in a daemon thread; returns the server."""
    puerto = int(puerto if puerto is not None else os.environ.get("TESIS_ADMIN_PORT", "8081"))
    srv = ThreadingHTTPServer(("", puerto), _Admin)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
