"""Pruebas sin clúster de las comprobaciones de Online Boutique y de los ganchos de Python."""

import importlib.util
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1]))
from refactor.boutique import comprobaciones as cp  # noqa: E402


def _span(sid, servicio, kind, metodo=None, rpc_service=None, req=None, resp=None, h=None):
    tags = [{"key": "span.kind", "value": kind}]
    if metodo:
        tags.append({"key": "rpc.method", "value": metodo})
    if rpc_service:
        tags.append({"key": "rpc.service", "value": rpc_service})
    if req is not None:
        tags += [{"key": "rpc.request.size", "value": str(req)}, {"key": "rpc.response.size", "value": str(resp)}]
    if h:
        tags.append({"key": "rpc.response.hash", "value": h})
    return {"spanID": sid, "processID": servicio, "tags": tags}


TRAZAS = [{
    "processes": {"f": {"serviceName": "frontend"}, "r": {"serviceName": "recommendationservice"}},
    "spans": [
        _span("1", "f", "client", "hipstershop.ProductCatalogService/GetProduct", req=12, resp=150, h="a"),
        _span("2", "f", "client", "hipstershop.ProductCatalogService/GetProduct", req=12, resp=148, h="b"),
        _span("3", "f", "client", "opentelemetry.proto.collector.trace.v1.TraceService/Export"),
        _span("4", "r", "client", "ListProducts", rpc_service="hipstershop.ProductCatalogService", req=0, resp=1365),
        _span("5", "f", "server", "hipstershop.FrontendX/Y"),
    ]}]


class Spans(unittest.TestCase):
    def test_aristas_tamanos_y_duplicados(self):
        spans = cp.spans_cliente(TRAZAS + TRAZAS)  # la misma traza leída dos veces cuenta una
        self.assertEqual(len(spans), 3)
        r = cp.resumen_spans(spans, 1)
        self.assertEqual(r["por_arista"], {"frontend→productcatalogservice": 2.0,
                                           "recommendationservice→productcatalogservice": 1.0})
        m = r["por_metodo"]["frontend→hipstershop.ProductCatalogService/GetProduct"]
        self.assertEqual((m["peticion_media_B"], m["respuesta_media_B"], m["respuestas_distintas"]), (12.0, 149.0, 2))
        self.assertIn("recommendationservice→hipstershop.ProductCatalogService/ListProducts", r["por_metodo"])

    def test_contadores(self):
        antes = {"frontend": {"por_servicio": {"productcatalogservice": 10, "traceservice": 3}}}
        despues = {"frontend": {"por_servicio": {"productcatalogservice": 76, "currencyservice": 44, "traceservice": 9}}}
        self.assertEqual(cp.diferencias_contador(antes, despues, 2),
                         {"frontend→currencyservice": 22.0, "frontend→productcatalogservice": 33.0})


class Predicciones(unittest.TestCase):
    def test_cifras_del_informe_11(self):
        for variante, (llamadas, aristas) in {"base": (89, 14), "lote": (65, 14), "divisas": (64, 12),
                                              "sin_divisas": (64, 12), "lote_divisas": (40, 12)}.items():
            p = cp.prediccion(variante)
            self.assertEqual((sum(p.values()), len(p)), (llamadas, aristas), variante)

    def test_tratamientos_b4_b5(self):
        # B4 caliente: sin lecturas del catálogo desde frontend (33 menos) y, con cache_xiao, sin las
        # 6 GetSupportedCurrencies; B5 no cambia las aristas (sí el método)
        for variante, (llamadas, aristas) in {"cache": (56, 13), "cache_xiao": (50, 13), "solo_ids": (89, 14)}.items():
            p = cp.prediccion(variante)
            self.assertEqual((sum(p.values()), len(p)), (llamadas, aristas), variante)
        self.assertEqual(cp.tolerancia("base"), {})
        self.assertEqual(cp.comparar_prediccion({"frontend→productcatalogservice": 0.25}, {}, cp.tolerancia("cache")), [])
        self.assertEqual(len(cp.comparar_prediccion({"frontend→productcatalogservice": 0.75}, {}, cp.tolerancia("cache"))), 1)
        lp = "recommendationservice→hipstershop.ProductCatalogService/ListProducts"
        ids = "recommendationservice→hipstershop.ProductCatalogService/ListProductIds"
        self.assertEqual(cp.comparar_metodos({ids: {"llamadas_por_viaje": 5.0}}, "solo_ids"), [])
        self.assertEqual(len(cp.comparar_metodos({lp: {"llamadas_por_viaje": 5.0}}, "solo_ids")), 2)
        self.assertEqual(cp.comparar_metodos({lp: {"llamadas_por_viaje": 5.0}}, "base"), [])
        self.assertEqual(cp.comparar_metodos({}, "sin_divisas"), [])

    def test_banderas_por_variante(self):
        for variante, b in cp.BANDERAS.items():
            self.assertEqual(set(b), {"frontend", "checkoutservice", "recommendationservice"}, variante)
        self.assertEqual(cp.BANDERAS["cache_xiao"]["frontend"],
                         {"lote": False, "divisas_en_proceso": False, "cache_catalogo": True, "cache_divisas": True})
        self.assertEqual(cp.BANDERAS["solo_ids"]["recommendationservice"], {"solo_ids": True})
        self.assertEqual(cp.BANDERAS["lote"]["checkoutservice"], {"lote": True, "divisas_en_proceso": False})

    def test_comparar(self):
        self.assertEqual(cp.comparar_prediccion({"a→b": 2.0}, {"a→b": 2}), [])
        self.assertEqual(len(cp.comparar_prediccion({"a→b": 2.05}, {"a→b": 2, "a→c": 1})), 2)


class Hechos(unittest.TestCase):
    PAGINA = '<title> Online Boutique </title><a href="/product/X">x</a> €16.79 <b>€7.95</b> <a href="/product/Y">'

    def test_hechos_y_comparacion(self):
        h = cp.hechos_pagina({"paso": "GET /cart", "estado": 200, "cuerpo": self.PAGINA})
        self.assertEqual(h["importes"], ["€16.79", "€7.95"])
        self.assertEqual((h["enlaces_producto"], h["titulo"]), (2, "Online Boutique"))
        a = [{"productos": ["X", "Y"], "paginas": [h]}]
        b = [{"productos": ["X", "Y"], "paginas": [dict(h, importes=["€16.79", "€7.96"])]}]
        self.assertEqual(cp.comparar_hechos(a, a), [])
        self.assertEqual(len(cp.comparar_hechos(a, b)), 1)


class GanchosPython(unittest.TestCase):
    """tesis_observacion.py de recommendationservice, con un span y mensajes simulados."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location(
            "tesis_observacion", AQUI / "fuentes" / "recommendationservice" / "tesis_observacion.py")
        self.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m)

    class Span:
        def __init__(self, grabando=True):
            self.grabando, self.attrs = grabando, {}

        def is_recording(self):
            return self.grabando

        def set_attribute(self, k, v):
            self.attrs[k] = v

    class Mensaje:
        def __init__(self, datos):
            self.datos = datos

        def ByteSize(self):
            return len(self.datos)

        def SerializeToString(self, deterministic=False):
            return self.datos

    def test_tamanos_y_huellas(self):
        s = self.Span()
        self.m.tesis_peticion(s, self.Mensaje(b""))
        self.m.tesis_respuesta(s, self.Mensaje(b"x" * 1365))
        self.assertEqual(s.attrs["rpc.request.size"], 0)
        self.assertEqual(s.attrs["rpc.response.size"], 1365)
        self.assertEqual(s.attrs["rpc.request.hash"], "e3b0c44298fc1c14")  # sha256 vacío, como en Go
        self.assertEqual(len(s.attrs["rpc.response.hash"]), 16)

    def test_sin_trazado_no_toca_el_span(self):
        s = self.Span(grabando=False)
        self.m.tesis_peticion(s, self.Mensaje(b"abc"))
        self.m.tesis_respuesta(s, None)
        self.assertEqual(s.attrs, {})


if __name__ == "__main__":
    unittest.main()
