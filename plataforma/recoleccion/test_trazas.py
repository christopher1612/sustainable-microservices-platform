"""Lectores de trazas: Jaeger (recorte real y sintético), Zipkin v2 y OTLP JSON, normalización y descartes."""

import gzip
import json
import tempfile
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo.observacion import Span
    from ..modelo.tipos import ErrorDeValidacion, desde_json
else:
    from modelo.observacion import Span
    from modelo.tipos import ErrorDeValidacion, desde_json

from .trazas import ContextoNormalizacion, MARCA_TRUNCADO, detectar, leer_archivo, leer_jaeger, leer_otlp, leer_zipkin, normalizar, resoluciones

DATOS = Path(__file__).resolve().parent / "datos"


def _validos(registros):
    """Todos los registros normalizados son Span válidos del modelo."""
    for registro in registros:
        desde_json(Span, registro)
    return registros


def _jaeger(spans, procesos=None, **extra):
    return {"data": [{"traceID": "t1", "spans": spans, "processes": procesos or {"p1": {"serviceName": "a", "tags": []}, "p2": {"serviceName": "b", "tags": [{"key": "hostname", "value": "b-7d9f-x1"}]}}}], **extra}


def _sj(ident, proceso, tipo, inicio, padre=None, etiquetas=None, nombre="op", avisos=None):
    tags = [{"key": "span.kind", "value": tipo}] + [{"key": k, "value": v} for k, v in (etiquetas or {}).items()]
    return {"traceID": "t1", "spanID": ident, "operationName": nombre, "references": [{"refType": "CHILD_OF", "spanID": padre}] if padre else [],
            "startTime": inicio, "duration": 100, "tags": tags, "processID": proceso, "warnings": avisos}


class JaegerTests(unittest.TestCase):
    def test_recorte_real_de_online_boutique(self):
        lectura = leer_archivo(DATOS / "boutique-factibilidad-recorte.json.gz")
        self.assertEqual((lectura.formato, lectura.trazas, lectura.truncada, lectura.limite), ("jaeger", 60, False, None))
        registros = _validos(normalizar(lectura.crudos))
        servidores = {r["servicio"] for r in registros if r["tipo"] == "server"}
        self.assertIn("checkoutservice", servidores)
        # Convenciones posteriores a 1.21 en el servidor de entrada (url.path, http.request.method, http.response.status_code).
        entrada = next(r for r in registros if r["servicio"] == "frontend" and r["tipo"] == "server" and r.get("http"))
        self.assertIsNotNone(entrada["http"]["metodo"])
        self.assertIsNotNone(entrada["http"]["ruta"])
        self.assertIsNotNone(entrada["estado"]["http"])
        # gRPC: destino por el servidor hijo o por rpc.service/rpc.method, nunca sin resolver si hay hijo.
        clientes = [r for r in registros if r["tipo"] == "client" and r.get("rpc")]
        self.assertTrue(clientes)
        self.assertTrue(all(r.get("destino") for r in clientes))
        self.assertIn("hijo_servidor", {r["destino"]["por"] for r in clientes})
        # La instancia sale de host.name del span cuando la trae.
        self.assertTrue(any(r["instancia"] for r in registros))

    def test_truncado_por_limite_y_por_la_marca_del_censo(self):
        datos = _jaeger([_sj("s1", "p1", "server", 1000)])
        self.assertTrue(leer_jaeger(datos, limite=1).truncada)
        self.assertFalse(leer_jaeger(datos, limite=2).truncada)
        self.assertTrue(leer_jaeger(dict(datos, truncado=True)).truncada)

    def test_errores_de_la_consulta_y_formato_no_reconocido(self):
        with self.assertRaises(ErrorDeValidacion) as ctx:
            leer_jaeger({"data": [], "errors": [{"msg": "x"}]})
        self.assertEqual(ctx.exception.categoria, "formato")
        with self.assertRaises(ErrorDeValidacion):
            leer_jaeger([])

    def test_descartes_por_motivo(self):
        spans = [
            _sj("s1", "p1", "server", 1000),
            {**_sj("s2", "p9", "client", 1000)},  # proceso inexistente: sin servicio
            {**_sj("s3", "p1", "client", 1000), "startTime": None},
            {**_sj("", "p1", "client", 1000)},
            {**_sj("s5", "p1", "client", 1000), "duration": None},
        ]
        lectura = leer_jaeger(_jaeger(spans))
        self.assertEqual(dict(lectura.descartes), {"sin_servicio": 1, "sin_tiempo": 1, "sin_identificador": 1, "sin_duracion": 1})
        self.assertEqual(len(lectura.crudos), 1)

    def test_destino_padre_instancia_y_marca_de_truncado(self):
        spans = [
            _sj("s1", "p1", "server", 1000, nombre="GET /x", etiquetas={"http.method": "GET", "http.path": "/x", "http.status_code": "200"}),
            _sj("s2", "p1", "client", 1100, padre="s1", etiquetas={"http.method": "GET", "http.url": "http://b.ns.svc.cluster.local:80/y/1?k=2&a=1", "http.request.size": "0", "http.response.size": "10"}),
            _sj("s3", "p2", "server", 1200, padre="s2", avisos=["span tags truncated to 128"]),
        ]
        registros = {r["span"]: r for r in _validos(normalizar(leer_jaeger(_jaeger(spans)).crudos))}
        self.assertEqual(registros["s2"]["padre"], "s1")
        self.assertEqual(registros["s2"]["destino"], {"servicio": "b", "por": "hijo_servidor"})
        self.assertEqual(registros["s2"]["http"]["url"], "http://b.ns.svc.cluster.local:80/y/1?k=2&a=1")
        self.assertEqual(registros["s3"]["instancia"], "b-7d9f-x1")
        self.assertEqual(registros["s3"]["atributos"][MARCA_TRUNCADO]["origen"], "jaeger")
        self.assertNotIn("tamanos", registros["s2"])  # sin unidad declarada quedan en atributos
        self.assertEqual(registros["s2"]["atributos"]["http.response.size"], "10")

    def test_tamanos_con_unidad_declarada_huella_y_clave(self):
        spans = [
            _sj("s1", "p1", "server", 1000),
            _sj("s2", "p1", "client", 1100, padre="s1", etiquetas={"rpc.system": "grpc", "rpc.method": "pkg.B/Get", "rpc.request.size": 12, "rpc.response.size": 40,
                                                                  "rpc.request.hash": "abc", "rpc.response.hash": "def"}),
        ]
        contexto = ContextoNormalizacion(tamanos={"a": ("carga_util", False)})
        registro = next(r for r in _validos(normalizar(leer_jaeger(_jaeger(spans)).crudos, contexto)) if r["span"] == "s2")
        self.assertEqual(registro["tamanos"], {"peticion": 12, "respuesta": 40, "unidad": "carga_util", "comprimido": False})
        self.assertEqual((registro["clave_lectura"], registro["huella_respuesta"]), ("abc", {"tipo": "hash", "valor": "def"}))
        self.assertEqual(registro["destino"], {"servicio": "b", "por": "rpc"})
        self.assertEqual(registro["rpc"], {"sistema": "grpc", "servicio": None, "metodo": "pkg.B/Get"})

    def test_ip_literal_no_nombra_servicio_y_peer_service_igual_al_emisor_se_ignora(self):
        spans = [
            _sj("s1", "p1", "server", 1000),
            _sj("s2", "p1", "client", 1100, padre="s1", etiquetas={"http.url": "http://10.0.0.5:8080/x", "peer.service": "a"}),
            _sj("s3", "p1", "client", 1200, padre="s1", etiquetas={"http.url": "http://10.0.0.5:8080/x", "peer.service": "b"}),
        ]
        registros = {r["span"]: r for r in normalizar(leer_jaeger(_jaeger(spans)).crudos)}
        self.assertNotIn("destino", registros["s2"])
        self.assertEqual(registros["s3"]["destino"], {"servicio": "b", "por": "peer"})

    def test_deduplicacion_e_identidad_inconsistente(self):
        span = _sj("s1", "p1", "server", 1000)
        datos = {"data": [_jaeger([span])["data"][0], _jaeger([span])["data"][0]]}
        descartes = {}
        from collections import Counter

        contador = Counter()
        registros = normalizar(leer_jaeger(datos).crudos, descartes=contador)
        self.assertEqual((len(registros), contador["duplicados"]), (1, 1))
        otro = {**span, "duration": 999}
        with self.assertRaises(ErrorDeValidacion) as ctx:
            normalizar(leer_jaeger({"data": [_jaeger([span])["data"][0], _jaeger([otro])["data"][0]]}).crudos)
        self.assertEqual(ctx.exception.categoria, "identidad")
        self.assertEqual(descartes, {})

    def test_el_indicador_error_de_trazas_js_es_un_texto(self):
        spans = [_sj("s1", "p1", "server", 1000, etiquetas={"error": "conexión cerrada antes de responder"}), _sj("s2", "p1", "server", 1000, etiquetas={"error": "false"})]
        registros = {r["span"]: r for r in normalizar(leer_jaeger(_jaeger(spans)).crudos)}
        self.assertEqual((registros["s1"]["estado"]["error"], registros["s2"]["estado"]["error"]), (True, False))


class CapturaCompletaTests(unittest.TestCase):
    """Etiquetas que la captura completa añade en trazas.js: huella canónica, compresión y resolución."""

    def _registros(self, contexto, etiquetas_cliente, ruta="/catalogue/3395a43e-2d88-40de-b95f-e00e1502085b"):
        procesos = {"p1": {"serviceName": "front-end", "tags": []}, "p2": {"serviceName": "catalogue", "tags": []}}
        cliente = {"http.method": "GET", "http.url": f"http://catalogue{ruta}", "http.response.size": 286, "trazado.resolucion_us": 1, **etiquetas_cliente}
        datos = _jaeger([_sj("s1", "p1", "server", 1000, etiquetas={"trazado.resolucion_us": 1}), _sj("c1", "p1", "client", 1001, "s1", cliente), _sj("v1", "p2", "server", 1002, "c1")], procesos)
        avisos = []
        registros = _validos(normalizar(leer_jaeger(datos).crudos, contexto, avisos))
        return next(r for r in registros if r["span"] == "c1"), avisos

    def test_huella_canonica_cuando_la_declaracion_la_pide(self):
        etiquetas = {"http.response.hash": "bytes", "http.response.hash.canonico": "canonica"}
        cliente, _ = self._registros(ContextoNormalizacion(), etiquetas)
        self.assertEqual(cliente["huella_respuesta"], {"tipo": "hash", "valor": "bytes"})
        for clave in (("catalogue", None), ("catalogue", "GET /catalogue/{id}")):
            with self.subTest(declaracion=clave):
                cliente, _ = self._registros(ContextoNormalizacion(huellas={clave: "canonica"}), etiquetas)
                self.assertEqual(cliente["huella_respuesta"], {"tipo": "hash", "valor": "canonica", "forma": "canonica"})
        # Declarada para otro punto de acceso: vale la de los bytes.
        cliente, _ = self._registros(ContextoNormalizacion(huellas={("catalogue", "GET /catalogue"): "canonica"}), etiquetas)
        self.assertEqual(cliente["huella_respuesta"]["valor"], "bytes")

    def test_sin_huella_canonica_que_se_pide_queda_sin_huella(self):
        cliente, avisos = self._registros(ContextoNormalizacion(huellas={("catalogue", None): "canonica"}), {"http.response.hash": "bytes"})
        self.assertNotIn("huella_respuesta", cliente)
        self.assertTrue(any("http.response.hash.canonico" in a for a in avisos))

    def test_codificacion_de_la_respuesta_comprueba_la_compresion(self):
        contexto = ContextoNormalizacion(tamanos={"front-end": ("carga_util", False)})
        cliente, _ = self._registros(contexto, {"http.response.content_encoding": "identity"})
        self.assertFalse(cliente["tamanos"]["comprimido"])
        cliente, avisos = self._registros(contexto, {"http.response.content_encoding": "gzip"})
        self.assertTrue(cliente["tamanos"]["comprimido"])
        self.assertTrue(any("comprimida" in a for a in avisos))

    def test_resolucion_por_servicio_de_la_etiqueta(self):
        contexto = ContextoNormalizacion()
        self._registros(contexto, {})
        self.assertEqual(resoluciones(contexto), {"front-end": 1})
        contexto.resoluciones["front-end"][1000] += 1
        avisos = []
        self.assertEqual(resoluciones(contexto, avisos), {})
        self.assertTrue(avisos)


class ZipkinTests(unittest.TestCase):
    def datos(self):
        return [
            {"traceId": "T1", "id": "a1", "name": "post /orders", "kind": "SERVER", "timestamp": 1_000_000, "duration": 5000,
             "localEndpoint": {"serviceName": "front-end"}, "tags": {"http.method": "POST", "http.path": "/orders", "http.status_code": "201"}},
            {"traceId": "T1", "id": "b2", "parentId": "a1", "name": "get", "kind": "CLIENT", "timestamp": 1_000_100, "duration": 1000,
             "localEndpoint": {"serviceName": "front-end"}, "remoteEndpoint": {"serviceName": "user"}, "tags": {"http.method": "GET", "http.path": "/customers/1"}},
            # B3: el servidor comparte id con el cliente.
            {"traceId": "T1", "id": "b2", "parentId": "a1", "name": "get", "kind": "SERVER", "shared": True, "timestamp": 1_000_200, "duration": 800,
             "localEndpoint": {"serviceName": "user"}, "tags": {}},
            {"traceId": "T1", "id": "c3", "parentId": "a1", "name": "get", "kind": "CLIENT", "timestamp": 1_000_300, "duration": 100,
             "localEndpoint": {"serviceName": "front-end"}, "remoteEndpoint": {"serviceName": "carts"}, "tags": {}},
            {"traceId": "T1", "id": "d4", "name": "sin tiempo", "localEndpoint": {"serviceName": "x"}},
        ]

    def test_lista_de_spans_y_lista_de_trazas(self):
        for datos in (self.datos(), [self.datos()]):
            with self.subTest(forma=type(datos[0]).__name__):
                self.assertEqual(detectar(datos), "zipkin")
                lectura = leer_zipkin(datos, limite=10)
                self.assertEqual((lectura.trazas, dict(lectura.descartes)), (1, {"sin_tiempo": 1}))
                registros = {(r["span"], r["tipo"]): r for r in _validos(normalizar(lectura.crudos))}
                self.assertEqual(registros[("b2", "client")]["destino"], {"servicio": "user", "por": "hijo_servidor"})
                self.assertEqual(registros[("c3", "client")]["destino"], {"servicio": "carts", "por": "peer"})
                self.assertEqual(registros[("a1", "server")]["estado"]["http"], 201)
                self.assertEqual(registros[("b2", "client")]["traza"], "t1")

    def test_truncado_por_limite(self):
        self.assertTrue(leer_zipkin([self.datos()], limite=1).truncada)


class OtlpTests(unittest.TestCase):
    def datos(self):
        def atributo(k, v):
            clave = "intValue" if isinstance(v, int) else "stringValue"
            return {"key": k, "value": {clave: str(v) if clave == "intValue" else v}}

        return {
            "resourceSpans": [
                {
                    "resource": {"attributes": [atributo("service.name", "frontend"), atributo("k8s.pod.name", "frontend-5d8f-abcde")]},
                    "scopeSpans": [
                        {
                            "scope": {"name": "otelhttp"},
                            "spans": [
                                {"traceId": "0AF7651916CD43DD8448EB211C80319C", "spanId": "B7AD6B7169203331", "name": "GET /product/{id}", "kind": 2,
                                 "startTimeUnixNano": "1700000000000000000", "endTimeUnixNano": "1700000000005000000",
                                 "attributes": [atributo("http.request.method", "GET"), atributo("url.path", "/product/OLJCESPC7Z"), atributo("http.route", "/product/{id}"),
                                                atributo("http.response.status_code", 200), atributo("http.response.body.size", 1234)],
                                 "status": {}},
                                {"traceId": "0AF7651916CD43DD8448EB211C80319C", "spanId": "00F067AA0BA902B7", "parentSpanId": "B7AD6B7169203331",
                                 "name": "hipstershop.ProductCatalogService/GetProduct", "kind": "SPAN_KIND_CLIENT",
                                 "startTimeUnixNano": "1700000000001000000", "endTimeUnixNano": "1700000000002000000",
                                 "attributes": [atributo("rpc.system", "grpc"), atributo("rpc.service", "hipstershop.ProductCatalogService"), atributo("rpc.method", "GetProduct"),
                                                atributo("server.address", "productcatalogservice"), atributo("rpc.grpc.status_code", 0)],
                                 "droppedAttributesCount": 3, "links": [{"traceId": "x", "spanId": "AAAA"}], "status": {"code": 2}},
                            ],
                        }
                    ],
                }
            ]
        }

    def test_convenciones_posteriores_a_1_21_y_marcas(self):
        datos = self.datos()
        self.assertEqual(detectar(datos), "otlp")
        lectura = leer_otlp(datos)
        self.assertEqual(lectura.trazas, 1)
        contexto = ContextoNormalizacion(tamanos={"frontend": ("carga_util", False)})
        servidor, cliente = _validos(normalizar(lectura.crudos, contexto))
        self.assertEqual((servidor["tipo"], servidor["instancia"], servidor["duracion_us"]), ("server", "frontend-5d8f-abcde", 5000))
        self.assertEqual(servidor["http"], {"metodo": "GET", "url": None, "ruta": "/product/OLJCESPC7Z", "ruta_plantilla": "/product/{id}"})
        self.assertEqual(servidor["tamanos"]["respuesta"], 1234)
        self.assertEqual(cliente["padre"], "b7ad6b7169203331")
        self.assertEqual(cliente["referencias"], [{"tipo": "CHILD_OF", "span": "b7ad6b7169203331"}, {"tipo": "FOLLOWS_FROM", "span": "aaaa"}])
        self.assertEqual(cliente["destino"], {"servicio": "productcatalogservice", "por": "rpc"})
        self.assertEqual((cliente["estado"]["error"], cliente["estado"]["rpc"]), (True, "0"))
        self.assertEqual(cliente["atributos"][MARCA_TRUNCADO], {"origen": "otlp", "elementos": {"atributos": 3, "eventos": 0, "enlaces": 0}, "limite": None})

    def test_convenciones_anteriores_a_1_21(self):
        datos = self.datos()
        span = datos["resourceSpans"][0]["scopeSpans"][0]["spans"][1]
        span["attributes"] = [{"key": "http.method", "value": {"stringValue": "GET"}}, {"key": "http.url", "value": {"stringValue": "http://cartservice:7070/cart?b=2&a=1"}},
                              {"key": "net.peer.name", "value": {"stringValue": "cartservice"}}, {"key": "http.status_code", "value": {"intValue": "200"}},
                              {"key": "http.request.size", "value": {"intValue": "5"}}]
        _, cliente = normalizar(leer_otlp(datos).crudos)
        self.assertEqual(cliente["http"], {"metodo": "GET", "url": "http://cartservice:7070/cart?b=2&a=1", "ruta": None, "ruta_plantilla": None})
        self.assertEqual((cliente["destino"], cliente["estado"]["http"]), ({"servicio": "cartservice", "por": "anfitrion"}, 200))

    def test_lineas_del_exportador_a_archivo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "trazas.jsonl.gz"
            with gzip.open(ruta, "wt", encoding="utf-8") as archivo:
                archivo.write(json.dumps(self.datos()) + "\n" + json.dumps(self.datos()) + "\n")
            lectura = leer_archivo(ruta)
            self.assertEqual((lectura.formato, len(lectura.crudos)), ("otlp", 4))
            self.assertEqual(len(normalizar(lectura.crudos)), 2)

    def test_formato_no_reconocido(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "x.json"
            ruta.write_text('{"otra": 1}')
            with self.assertRaises(ErrorDeValidacion) as ctx:
                leer_archivo(ruta)
            self.assertEqual((ctx.exception.categoria, Path(ctx.exception.archivo).name), ("formato", "x.json"))


if __name__ == "__main__":
    unittest.main()
