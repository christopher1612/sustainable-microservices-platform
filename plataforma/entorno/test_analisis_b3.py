import gzip
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_b3 as b

ROTACIONES = {1: ("control_a", "tratado_b"), 2: ("control_b", "tratado_a"), 3: ("control_a", "tratado_b"), 4: ("control_b", "tratado_a")}
COPIA = {"control_a": "ob-a", "tratado_a": "ob-a", "control_b": "ob-b", "tratado_b": "ob-b"}
# Rotaciones con ABBA por nivel (el resto, BAAB): la copia no queda alineada con la posición.
ABBA = {"reposo": (1, 2), "L40": (1, 2), "L75": (1, 3)}
REPARTO = {"frontend": 0.3, "productcatalogservice": 0.15, "checkoutservice": 0.08, "currencyservice": 0.12, "cartservice": 0.1,
           "adservice": 0.05, "shippingservice": 0.04, "recommendationservice": 0.1, "emailservice": 0.03, "paymentservice": 0.03}


def fila(brazo, nivel, bloque, posicion, sid, k, efecto, copia, ruido, valida=True, retry_of=None):
    azar = random.Random(k)
    tratado = brazo.startswith("tratado")
    ns = COPIA[brazo]
    reposo = nivel == "reposo"
    factor = 1 + (efecto if tratado else 0) + (copia if ns == "ob-b" else 0) + ruido * azar.uniform(-1, 1)
    total = (9.0 if reposo else 50.0) * factor
    sin_efecto = total / factor * (1 + (copia if ns == "ob-b" else 0))
    servicios = {s: {"cpu_s": sin_efecto * r} for s, r in REPARTO.items() if not (tratado and s == "currencyservice")}
    if tratado and not reposo:
        servicios["frontend"]["cpu_s"] *= 1.05
    pods = {f"{ns}/{s}-x": {"servicio": s, "memoria": {"fin": {"current": 60 * 2**20, "stat": {"anon": 40 * 2**20}}}}
            for s in REPARTO if not (tratado and s == "currencyservice")}
    otra = "ob-b" if ns == "ob-a" else "ob-a"
    pods[f"{otra}/frontend-y"] = {"servicio": "frontend", "memoria": {"fin": {"current": 1, "stat": {"anon": 1}}}}
    return {"namespace": ns, "arm": brazo, "level": nivel, "block": bloque, "position": posicion, "valid": valida, "retry_of": retry_of,
            "step_id": sid, "reasons": [] if valida else ["ausencia"],
            "journeys": {"orders_in_window": 0 if reposo else 1000, "journey_latency_p95_s": 0.1}, "generator": {"rate_achieved_per_s": 12.5},
            "counters": {"duration_s": 180.0, "cpu": {ns: {"_total": {"cpu_s": total}, **servicios}}, "rapl_j": {"package": 1000 + total * 10}},
            "perf": {"por_pedido": {"_total": {"instructions": total * 1e6}}, "por_servicio": {}},
            "lecturas": {"pods": pods}}


def registro(efecto=-0.03, copia=0.0, ruido=0.001, invalida=None):
    pasos, k = {}, 0
    for rot, (control, tratado) in ROTACIONES.items():
        for tipo, niveles in (("reposo", ("reposo",)), ("carga", ("L40", "L75"))):
            for nivel in niveles:
                bloques = [(1, None)] + ([(2, 1)] if invalida and invalida[:2] == (rot, nivel) else [])
                for bloque, original in bloques:
                    orden = (control, tratado, tratado, control) if rot in ABBA[nivel] else (tratado, control, control, tratado)
                    for pos, brazo in enumerate(orden, 1):
                        k += 1
                        sid = f"rot{rot}-{tipo}-{nivel}-b{bloque}-{pos}"
                        valida = not (invalida and original is None and invalida == (rot, nivel, pos))
                        pasos[sid] = {"type": "window", "attempts": [fila(brazo, nivel, bloque, pos, sid, k, efecto, copia, ruido, valida, original)]}
    pasos["censo-fin"] = {"type": "census", "final": True, "ok": True, "variante": "sin_divisas", "traza": {"llamadas_por_viaje": 64.0, "aristas": 12}}
    pasos["cal"] = {"type": "calibration", "final": True, "points": [{"synthetic_cores": c, "host_cores": c + 0.2, "package_w": 3.0 + 2.5 * c} for c in (0, 1, 2, 4)]}
    brazos = {n: {"tratamiento": "control" if n.startswith("control") else "sin_divisas"} for n in COPIA}
    return {"meta": {"params": {"brazos": brazos}, "precondiciones": [{"valores": {"kernel": "7.2.11-arch1-1"}}]}, "steps": pasos}


class Analisis(unittest.TestCase):
    def analizar(self, reg, **kw):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / b.REGISTRO).write_bytes(gzip.compress(json.dumps(reg).encode()))
            return b.analizar(d, replicas=200, b0=Path(d) / "no", b2_resultados=Path(d) / "no", **kw)

    def test_hipotesis_con_efecto_y_memoria(self):
        res = self.analizar(registro())
        self.assertEqual(res["unidades"]["bloques_carga"], 8)
        self.assertEqual(res["unidades"]["pares_reposo"], 8)
        h = res["hipotesis"]
        self.assertTrue(h["H1"]["metricas"]["cpu_namespace"]["rechaza"])
        self.assertAlmostEqual(h["H1"]["metricas"]["cpu_namespace"]["hl_relativo"], -0.03, places=2)
        self.assertTrue(h["H2"]["metricas"]["cpu_namespace"]["rechaza"])
        # Memoria: diez pods de 40 MiB anónimos frente a nueve.
        self.assertAlmostEqual(h["H3"]["metricas"]["memoria_anon"]["hl_relativo"], -0.1, places=6)
        self.assertTrue(h["H3"]["metricas"]["memoria_anon"]["rechaza"])
        self.assertAlmostEqual(h["H2"]["alfa"]["w_por_nucleo"], 2.5, places=3)
        self.assertLess(h["H2"]["energia_modelada"]["delta_p_mw"], 0)
        self.assertTrue(res["controles_negativos"]["cartservice"]["equivalente"])
        self.assertEqual(res["descriptivos"]["memoria_por_pod_mib_reposo"]["currencyservice"], {"control": 40.0})
        self.assertGreater(res["descriptivos"]["balance"]["delta_frontend_us_por_viaje"]["hl"], 0)
        self.assertEqual(res["censos"]["censo-fin"]["llamadas_por_viaje_trazas"], 64.0)
        self.assertIsNone(res["descriptivos"]["fraccion_del_ahorro_en_carga_no_explicada_por_b2_divisas"])

    def test_efecto_de_copia_por_el_modelo(self):
        res = self.analizar(registro(efecto=-0.03, copia=0.02))
        m = res["efecto_copia"]["modelos"]["carga"]
        self.assertAlmostEqual(m["copia_obb_relativo"], 0.02, places=2)
        self.assertTrue(m["copia_mayor_que_mitad_del_tratamiento"])
        self.assertAlmostEqual(res["hipotesis"]["H1"]["metricas"]["cpu_namespace"]["hl_relativo"], -0.03, places=2)

    def test_repeticion_sustituye_al_bloque_invalido(self):
        res = self.analizar(registro(invalida=(2, "L75", 3)))
        self.assertEqual(res["unidades"]["bloques_carga"], 8)
        self.assertEqual(res["unidades"]["repeticiones_usadas"], [{"paso": "rot2-carga", "nivel": "L75", "original": 1, "repeticion": 2}])
        self.assertEqual(res["ventanas"]["validas"], res["ventanas"]["total"] - 1)


@unittest.skipUnless((b.SOLUCION / b.REGISTRO).is_file(), "falta el registro versionado de B3")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(b.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
