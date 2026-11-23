import gzip
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_b0 as b
from entorno import campana


def fila(ns, brazo, nivel, bloque, posicion, cpu, valida=True, tasa=20.0, p95=0.2, emision=True):
    servicios = {"frontend": {"cpu_s": cpu * 0.3}, "productcatalogservice": {"cpu_s": cpu * 0.2},
                 "checkoutservice": {"cpu_s": cpu * 0.1}, "currencyservice": {"cpu_s": cpu * 0.1}}
    return {"namespace": ns, "arm": brazo, "level": nivel, "block": bloque, "position": posicion, "valid": valida, "rate": tasa,
            "retry_of": None, "reasons": [] if valida else ["frecuencia"],
            "journeys": {"orders_in_window": 1000, "journey_latency_p95_s": p95},
            "generator": {"regla_emision": {"ok": emision}, "regla_decide": "emision"},
            "counters": {"cpu": {ns: {"_total": {"cpu_s": cpu}, **servicios}}, "rapl_j": {"package": cpu * 10}},
            "perf": {"por_pedido": {"_total": {"instructions": cpu * 1e6}}}}


def registro(p95_por_tasa, ruido=0.001, desplazamiento=0.0):
    pasos = {}
    for tasa, p95 in p95_por_tasa.items():
        pasos[f"rodilla-K{tasa}"] = {"type": "window", "attempts": [fila("ob-x", "A", f"K{tasa}", None, 1, 50.0, tasa=tasa, p95=p95)]}
    k = 0
    for prefijo, ns, brazos, nb in (("aa-x", "ob-x", ("A", "A2"), 3), ("aa-ab", None, ("Ca", "Cb"), 2)):
        for nivel in ("L40", "L75"):
            for bloque in range(1, nb + 1):
                for pos, br in enumerate((brazos[0], brazos[1], brazos[1], brazos[0]), 1):
                    k += 1
                    cpu = 50.0 * (1 + ruido * ((k * 7) % 5 - 2) + (desplazamiento if br == brazos[1] else 0))
                    copia = ns or ("ob-a" if br == "Ca" else "ob-b")
                    pasos[f"{prefijo}-{nivel}-b{bloque}-{pos}"] = {"type": "window", "attempts": [fila(copia, br, nivel, bloque, pos, cpu)]}
    return {"meta": {"precondiciones": [{"valores": {"kernel": "7.2.11-arch1-1"}}]}, "steps": pasos}


RODILLA = {10: 0.15, 20: 0.16, 30: 0.17, 40: 0.2, 45: 0.25, 50: 0.4, 55: 0.6, 60: 2.0}


class Analisis(unittest.TestCase):
    def analizar(self, reg):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / b.REGISTRO).write_bytes(gzip.compress(json.dumps(reg).encode()))
            return b.analizar(d)

    def test_rodilla_y_niveles(self):
        r = b.rodilla(registro(RODILLA))
        self.assertEqual((r["capacidad"], r["techo"]), (45, 50))
        self.assertEqual(r["niveles"], {"L40": 17.5, "L75": 35.0})

    def test_rodilla_sin_techo_detiene(self):
        res = self.analizar(registro({t: 0.15 for t in RODILLA}))
        self.assertFalse(res["decision_be1"]["seguir"])
        self.assertTrue(any("no determina" in m for m in res["decision_be1"]["motivos"]))

    def test_sigue_con_aa_limpio(self):
        res = self.analizar(registro(RODILLA))
        self.assertEqual(res["decision_be1"], {"seguir": True, "motivos": [], "niveles": {"L40": 17.5, "L75": 35.0}})
        self.assertEqual(res["aa_una_copia"]["pares"]["cpu_namespace"]["n"], 12)
        self.assertEqual(res["aa_entre_copias"]["bloques"]["cpu_namespace"]["n"], 4)

    def test_aa_desplazado_detiene(self):
        res = self.analizar(registro(RODILLA, desplazamiento=0.02))
        self.assertTrue(any("excluye el 0" in m for m in res["decision_be1"]["motivos"]))

    def test_inscribe_be1_en_copias(self):
        res = self.analizar(registro(RODILLA))
        imagenes = {"fecha_inscripcion": "2026-11-18", "imagenes": {"tesis-ob-frontend:0.10.7-ref": {"id": "sha256:abc"}}}
        with tempfile.TemporaryDirectory() as d:
            plan, protocolo = Path(d) / "b-e1.json", Path(d) / "protocoloBE1.md"
            shutil.copy(b.PLAN_BE1, plan)
            shutil.copy(b.PROTOCOLO_BE1, protocolo)
            if not json.loads(plan.read_text()).get("borrador"):
                self.skipTest("B-E1 ya está inscrita")
            b.inscribir_be1(res, imagenes, plan, protocolo)
            p = json.loads(plan.read_text())
            self.assertFalse(p["borrador"])
            self.assertEqual([n["tasa"] for n in p["niveles"]], [17.5, 35.0])
            self.assertEqual(campana.validar_plan(p), [])
            texto = protocolo.read_text()
            self.assertIn("**Estado: inscrito el 2026-11-18", texto)
            self.assertIn("L40 = 17,5 y L75 = 35 viajes por segundo (rodilla de B0)", texto)
            self.assertNotIn("borrador para inscribir", texto)


@unittest.skipUnless((b.SOLUCION / b.REGISTRO).is_file(), "falta el registro versionado de B0")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(b.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
