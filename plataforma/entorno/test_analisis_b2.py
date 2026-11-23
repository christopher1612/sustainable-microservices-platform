import gzip
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_b2 as b

SECUENCIAS = (("ref", "lote", "divisas"), ("lote", "divisas", "ref"), ("divisas", "ref", "lote"),
              ("divisas", "lote", "ref"), ("lote", "ref", "divisas"), ("ref", "divisas", "lote"))
# Llamadas por viaje de los contadores (tabla de §2 del protocolo): frontend → catálogo y → divisas, checkout → catálogo.
LLAMADAS = {"ref": (33.0, 22.0, 2.0), "lote": (10.0, 22.0, 1.0), "divisas": (33.0, 0.0, 2.0)}


def fila(brazo, nivel, bloque, posicion, efecto, k, ruido, valida=True, retry_of=None):
    reparto = {"frontend": 0.3, "productcatalogservice": 0.15, "checkoutservice": 0.08, "currencyservice": 0.12, "recommendationservice": 0.1,
               "cartservice": 0.1, "adservice": 0.05, "shippingservice": 0.04, "paymentservice": 0.02, "emailservice": 0.02, "redis-cart": 0.02}
    azar = random.Random(k)
    cpu = 50.0 * (1 + efecto + ruido * azar.uniform(-1, 1))
    servicios = {s: {"cpu_s": 50.0 * r * (1 + ruido * azar.uniform(-1, 1))} for s, r in reparto.items()}
    if brazo == "lote":
        servicios["frontend"]["cpu_s"] *= 0.9
        servicios["productcatalogservice"]["cpu_s"] *= 1.02
    f_pcat, f_curr, co_pcat = LLAMADAS[brazo]
    return {"namespace": "ob-x", "arm": brazo, "level": nivel, "block": bloque, "position": posicion, "valid": valida, "retry_of": retry_of,
            "step_id": f"p-{nivel}-b{bloque}-{posicion}", "reasons": [] if valida else ["manipulacion"],
            "journeys": {"orders_in_window": 1000, "journey_latency_p95_s": 0.1}, "generator": {"rate_achieved_per_s": 12.5},
            "counters": {"cpu": {"ob-x": {"_total": {"cpu_s": cpu}, **servicios}}, "rapl_j": {"package": cpu * 10}},
            "perf": {"por_pedido": {"_total": {"instructions": cpu * 1e6}}, "por_servicio": {s: {"instructions": 1e8} for s in reparto}},
            "structural": {"diferencias": {"f_llamadas": {"por_pedido": {"por_servicio.productcatalogservice": f_pcat, "por_servicio.currencyservice": f_curr}},
                                           "co_llamadas": {"por_pedido": {"por_servicio.productcatalogservice": co_pcat}}}}}


def registro(efectos, bloques=8, ruido=0.0005, invalida=None):
    pasos, k = {}, 0
    for bloque in range(1, bloques + 1):
        for nivel in ("L40", "L75"):
            for pos, brazo in enumerate(SECUENCIAS[(bloque - 1) % 6], 1):
                k += 1
                valida = (nivel, bloque, pos) != invalida
                pasos[f"p-{nivel}-b{bloque}-{pos}"] = {"type": "window", "attempts": [fila(brazo, nivel, bloque, pos, efectos[brazo], k, ruido, valida)]}
    if invalida:
        nivel, original, _ = invalida
        for pos, brazo in enumerate(SECUENCIAS[0], 1):
            k += 1
            pasos[f"p-{nivel}-b{bloques + 1}-{pos}"] = {"type": "window", "attempts": [fila(brazo, nivel, bloques + 1, pos, efectos[brazo], k, ruido, retry_of=original)]}
    pasos["censo-ref"] = {"type": "census", "final": True, "ok": True, "variante": "base", "viajes": 40, "pedidos_admitidos": 40,
                          "traza": {"llamadas_por_viaje": 89.0, "aristas": 14, "por_arista": {}}, "contador_llamadas_por_viaje": 84.0, "errores": []}
    pasos["equivalencia"] = {"type": "check", "final": True, "ok": True, "codigo": 0}
    return {"meta": {"precondiciones": [{"valores": {"kernel": "7.2.11-arch1-1"}}]}, "steps": pasos}


class Analisis(unittest.TestCase):
    def analizar(self, reg, latencias=None):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / b.REGISTRO).write_bytes(gzip.compress(json.dumps(reg).encode()))
            if latencias is not None:
                (Path(d) / b.LATENCIAS).write_text(json.dumps(latencias))
            return b.analizar(d)

    def test_h1_y_h2_rechazan_con_efectos_claros(self):
        res = self.analizar(registro({"ref": 0.0, "lote": -0.03, "divisas": -0.02}))
        self.assertEqual(res["unidades"]["completas"], 16)
        h1 = res["hipotesis"]["H1"]["metricas"]
        self.assertTrue(h1["cpu_namespace"]["rechaza"])
        self.assertAlmostEqual(h1["cpu_namespace"]["hl_relativo"], -0.03, places=2)
        self.assertTrue(h1["rapl_package"]["contrastada"])
        self.assertTrue(res["hipotesis"]["H2"]["metricas"]["cpu_namespace"]["rechaza"])
        self.assertAlmostEqual(res["hipotesis"]["H1"]["nivel_holm"] + res["hipotesis"]["H2"]["nivel_holm"], 0.075)
        self.assertTrue(res["controles_negativos"]["cpu_cartservice_lote"]["equivalente"])
        self.assertTrue(res["latencia_p95_no_inferioridad"]["lote"]["no_inferior"])
        d = res["descriptivos"]
        self.assertEqual(d["llamadas_por_viaje_contadores"], {"ref": 57.0, "lote": 33.0, "divisas": 35.0})
        self.assertEqual(d["cpu_por_llamada_eliminada"]["lote"]["llamadas_eliminadas_por_viaje"], 24.0)
        self.assertEqual(d["balance_lote"]["lectura"], "neta")
        self.assertEqual(res["censos"]["censo-ref"]["llamadas_por_viaje_trazas"], 89.0)
        self.assertTrue(res["equivalencia_funcional"]["equivalencia"]["ok"])
        self.assertAlmostEqual(res["sensibilidad"]["modelo"]["lote_vs_ref"], -0.03, places=2)
        self.assertIsNone(res["latencia_por_paso_p95"])

    def test_sin_efecto_no_rechaza_y_la_jerarquia_se_detiene(self):
        res = self.analizar(registro({"ref": 0.0, "lote": 0.0, "divisas": 0.0}, ruido=0.002))
        h1 = res["hipotesis"]["H1"]["metricas"]
        self.assertFalse(h1["cpu_namespace"]["rechaza"])
        self.assertFalse(h1["rapl_package"]["contrastada"])

    def test_holm_detenido_impide_rechazar_con_p_bajo_su_nivel(self):
        # Holm con H1 y H2 empatadas en p = 0,0312: la primera se compara con 0,025 y no rechaza; la segunda, con
        # nivel 0,05, tampoco puede rechazar aunque su p quede por debajo.
        series = {"cpu_namespace": [-0.1] * 5, "rapl_package": [-0.1] * 5}
        out = b.jerarquia(series, ("cpu_namespace", "rapl_package"), 0.05, rechaza_principal=False)
        self.assertFalse(out["cpu_namespace"]["rechaza"])
        self.assertFalse(out["rapl_package"]["contrastada"])
        self.assertTrue(b.jerarquia(series, ("cpu_namespace", "rapl_package"), 0.05)["cpu_namespace"]["rechaza"])

    def test_repeticion_y_latencia_por_paso(self):
        reg = registro({"ref": 0.0, "lote": -0.03, "divisas": -0.02}, invalida=("L75", 3, 2))
        lat = {sid: {"GET /cart": {"p95_s": 0.02 if p["attempts"][-1]["arm"] == "lote" else 0.025}}
               for sid, p in reg["steps"].items() if p["type"] == "window"}
        res = self.analizar(reg, lat)
        self.assertEqual(res["unidades"]["completas"], 16)
        self.assertEqual(res["unidades"]["repeticiones_usadas"], [{"nivel": "L75", "original": 3, "repeticion": 9}])
        self.assertAlmostEqual(res["latencia_por_paso_p95"]["lote"]["GET /cart"]["hl_relativo"], -0.2, places=6)

    def test_versionar_copia_resumenes_del_generador(self):
        reg = registro({"ref": 0.0, "lote": 0.0, "divisas": 0.0}, bloques=1)
        with tempfile.TemporaryDirectory() as o, tempfile.TemporaryDirectory() as d:
            (Path(o) / "b2-viajes").mkdir()
            for sid, p in reg["steps"].items():
                if p["type"] == "window":
                    p["attempts"][-1]["generator_log"] = f"material-local/campanas/b2/b2-viajes/{sid}.jsonl.gz"
                    (Path(o) / "b2-viajes" / f"{sid}.json").write_text(json.dumps({"latencia_por_paso": {"GET /": {"p95_s": 0.01}}}))
            (Path(o) / b.ORIGEN).write_text(json.dumps(reg))
            r = b.versionar(o, d)
            self.assertEqual(r[b.LATENCIAS], 6)
            self.assertTrue((Path(d) / b.REGISTRO).is_file())


@unittest.skipUnless((b.SOLUCION / b.REGISTRO).is_file(), "falta el registro versionado de B2")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(b.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
