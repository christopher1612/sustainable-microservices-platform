import gzip
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_b1 as b

T0 = 1_800_000_000_000_000


def span(i, proceso, kind, metodo=None, servicio=None, tamanos=(12, 149), padre=None, t=T0 + 10):
    tags = [{"key": "span.kind", "value": kind}]
    if metodo:
        tags.append({"key": "rpc.method", "value": metodo})
    if servicio:
        tags.append({"key": "rpc.service", "value": servicio})
    if tamanos:
        tags += [{"key": "rpc.request.size", "value": tamanos[0]}, {"key": "rpc.response.size", "value": tamanos[1]}]
    s = {"spanID": f"s{i}", "processID": proceso, "startTime": t, "tags": tags}
    if padre:
        s["references"] = [{"refType": "CHILD_OF", "spanID": padre}]
    return s


def volcado(sin_tamano=False, servidor_distinto=False, sin_servidor=False):
    spans, i = [], 0
    for _ in range(3):
        i += 1
        spans.append(span(i, "p1", "client", "hipstershop.ProductCatalogService/GetProduct", tamanos=None if sin_tamano else (12, 149)))
        if not sin_servidor:
            spans.append(span(1000 + i, "p2", "server", tamanos=(12, 150 if servidor_distinto else 149), padre=f"s{i}"))
    i += 1
    spans.append(span(i, "p1", "client", "hipstershop.CurrencyService/Convert", tamanos=(20, 13)))
    i += 1
    spans.append(span(i, "p3", "client", "ListProducts", servicio="hipstershop.ProductCatalogService", tamanos=(0, 1365)))
    spans.append(span(1000 + i, "p2", "server", tamanos=(0, 1365), padre=f"s{i}"))
    i += 1
    spans.append(span(i, "p1", "client", "x/Fuera", t=T0 - 5_000_000))  # antes de la meseta: no cuenta
    traza = {"traceID": "t1", "spans": spans, "processes": {"p1": {"serviceName": "frontend"}, "p2": {"serviceName": "productcatalogservice"},
                                                             "p3": {"serviceName": "recommendationservice"}}}
    return {"data": [traza, dict(traza)]}  # la misma traza dos veces: los spans no se cuentan dos veces


def censo(sid, **kw):
    return {"type": "census", "final": True, "viajes": 300, "viajes_arranque": 120, "pedidos_admitidos_total": 420, "jaeger_estable": True,
            "truncado": False, "carga_us": [T0, T0 + 1_000_000], "archivo_trazas": f"b1-viajes/{sid}-jaeger.json.gz", "sha256_trazas": "x",
            "traza": {"llamadas_por_viaje": 89.0, "aristas": 14, "por_arista": {"frontend→productcatalogservice": 33.0, "frontend→currencyservice": 22.0,
                                                                                 "recommendationservice→productcatalogservice": 5.0, **{f"otra{k}": 29 / 11 for k in range(11)}}},
            **kw}


def registro(celdas):
    pasos = {"censo": censo("censo", ok=True, variante="base", errores=[])}
    for sid in celdas:
        pasos[sid] = censo(sid, silencio=f"{sid}-silencio")
        pasos[f"{sid}-silencio"] = {"type": "window", "attempts": [{"valid": True, "reasons": [],
                                                                     "manifiestos": {"apertura": {"archivo": f"b1-viajes/{sid}-silencio-manifiestos-apertura.json.gz"}}}]}
    return {"meta": {"params": {"pasos": [{"id": s, "tasa": 2.0} for s in celdas]},
                     "precondiciones_archivo": {"archivo": "b1-viajes/precondiciones-001.json", "sha256": "viejo"}}, "steps": pasos}


INFORME = {"resultados": [
    {"id": "R2-a", "regla": "R2", "estado": "emitida", "alcance": {"u": "frontend", "v": "productcatalogservice", "operacion": "GET /product/{id}"}},
    {"id": "R4-a", "regla": "R4", "estado": "no_emitida", "alcance": {"u": "recommendationservice", "v": "productcatalogservice", "operacion": None},
     "terminos": [{"nombre": "beta", "valor": 1365, "umbral": 1448, "verdad": False}]},
    {"id": "R1-a", "regla": "R1", "estado": "abstenida", "alcance": {"u": "frontend", "v": "currencyservice"}, "requisitos_faltantes": ["evidencia_operacional"]}],
    "linea_base": {"k_n": [{"u": "recommendationservice", "v": "productcatalogservice", "magnitud": "bytes", "p": 0.41, "k_superados": []},
                           {"u": "frontend", "v": "productcatalogservice", "magnitud": "llamadas", "p": 0.37, "k_superados": [2, 4]}]},
    "calidad": {"trazas": 10}}


def escribir(d, reg, volcados):
    (Path(d) / b.REGISTRO).write_bytes(gzip.compress(json.dumps(reg).encode()))
    for sid, v in volcados.items():
        (Path(d) / b.nombre_versionado(f"b1-viajes/{sid}-jaeger.json.gz")).write_bytes(gzip.compress(json.dumps(v).encode()))


class Analisis(unittest.TestCase):
    def test_nombre_versionado(self):
        self.assertEqual(b.nombre_versionado("b1-viajes/diag-D2-1-jaeger.json.gz"), "b1DiagD21Jaeger.json.gz")
        self.assertEqual(b.nombre_versionado("b1-viajes/precondiciones-001.json"), "b1Precondiciones001.json")

    def test_trazas_celda(self):
        t = b.trazas_celda(volcado(), T0, T0 + 1_000_000)
        self.assertEqual(t["spans_cliente_aplicacion"], 5)
        self.assertEqual(t["cobertura_pcat"], {"servidor": 4, "cliente": 4, "razon": 1.0})
        self.assertTrue(t["validacion_cruzada_pcat"]["iguales"])
        self.assertEqual(t["frente_a_estimacion"]["hipstershop.ProductCatalogService/GetProduct"]["diferencia_B"], 0.1)
        self.assertEqual(t["frente_a_estimacion"]["hipstershop.ProductCatalogService/ListProducts"]["diferencia_B"], 0.0)
        mal = b.trazas_celda(volcado(servidor_distinto=True), T0, T0 + 1_000_000)
        self.assertFalse(mal["validacion_cruzada_pcat"]["iguales"])
        self.assertEqual(mal["validacion_cruzada_pcat"]["pares_distintos"], 3)

    def test_analisis_con_motor_simulado(self):
        celdas = ("diag-D2-1", "diag-D5-1")
        llamados = []

        def motor(base, censo):
            llamados.append(censo)
            self.assertTrue((Path(base) / f"b1-viajes/{censo}-jaeger.json.gz").is_file())
            return INFORME

        with tempfile.TemporaryDirectory() as d:
            escribir(d, registro(celdas), {"censo": volcado(), "diag-D2-1": volcado(), "diag-D5-1": volcado(sin_servidor=True)})
            res = b.analizar(d, motor=motor, ruta_locust=Path(d) / "no")
        self.assertEqual(sorted(llamados), list(celdas))
        c1, c2 = res["celdas"]["diag-D2-1"], res["celdas"]["diag-D5-1"]
        self.assertTrue(c1["validez"]["valida"])
        self.assertFalse(c2["validez"]["criterios"]["cobertura_pcat"])
        self.assertEqual(c1["tasa"], 2.0)
        p = c1["predicciones"]
        self.assertTrue(p["frontend→productcatalogservice"]["supera"])
        self.assertAlmostEqual(p["frontend→productcatalogservice"]["p"], round(33 / 89, 4))
        m = c1["motor"]
        self.assertEqual(m["estados"], {"R1": {"abstenida": 1}, "R2": {"emitida": 1}, "R4": {"no_emitida": 1}})
        self.assertEqual(m["r4_rec_pcat"], {"estados": ["no_emitida"], "r_observado": 0.41})
        self.assertEqual(res["resumen"]["emitidas_en_todas_las_celdas_validas"], ["R2-a"])
        self.assertFalse(res["criterios_de_aborto"]["censo_no_reproduce_89_en_14"])
        self.assertFalse(res["criterios_de_aborto"]["cobertura_fuera_en_mas_de_una_celda"])
        self.assertEqual(res["archivos_que_faltan"], ["b1-viajes/diag-D2-1-silencio-manifiestos-apertura.json.gz",
                                                      "b1-viajes/diag-D5-1-silencio-manifiestos-apertura.json.gz", "b1-viajes/precondiciones-001.json"])

    def test_versionar_anonimiza_precondiciones(self):
        reg = registro(("diag-D2-1",))
        with tempfile.TemporaryDirectory() as o, tempfile.TemporaryDirectory() as d:
            (Path(o) / "b1-viajes").mkdir()
            (Path(o) / b.ORIGEN).write_text(json.dumps(reg))
            pre = '{"comm": "editor", "mensaje": "por encima del l\\u00edmite: editor(12) 0.7"}'
            (Path(o) / "b1-viajes" / "precondiciones-001.json").write_text(pre)
            (Path(o) / "b1-viajes" / "diag-D2-1-jaeger.json.gz").write_bytes(b"abc")
            tam = b.versionar(o, d)
            texto = (Path(d) / "b1Precondiciones001.json").read_text()
            self.assertNotIn("editor", texto)
            nuevo = b.leer_registro(d)
            self.assertEqual(nuevo["meta"]["precondiciones_archivo"]["sha256"], hashlib.sha256(texto.encode()).hexdigest())
            self.assertEqual(tam["b1DiagD21Jaeger.json.gz"], 3)
            self.assertIsNone(tam["b1CensoJaeger.json.gz"])


@unittest.skipUnless((b.SOLUCION / b.REGISTRO).is_file(), "falta el registro versionado de B1")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(b.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
