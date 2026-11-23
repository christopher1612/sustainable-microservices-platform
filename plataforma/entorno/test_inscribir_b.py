import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import campana
from entorno import inscribir_b as ib

IMAGENES = {"utc_carga": "2026-11-17T21:00:00Z",
            "imagenes": {f"tesis-ob-{s}:0.10.7-{v}": {"id": f"sha256:{s[:4]}{v}", "nodos": {}}
                         for s in ("frontend", "checkoutservice", "productcatalogservice", "recommendationservice") for v in ("x", "ref")}}
B0 = {"kernel": ["7.2.11-arch1-1"], "decision_be1": {"seguir": True, "motivos": [], "niveles": {"L40": 12.5, "L75": 22.5}},
      "rodilla": {"capacidad": 30.0},
      "efecto_minimo_detectable": {"B2": {"relativo": 0.001248}, "B3": {"relativo": 0.001625}},
      "aa_una_copia": {"pares": {"cpu_namespace": {"semiancho_ic95": 0.001077}}},
      "aa_entre_copias": {"pares": {"cpu_namespace": {"semiancho_ic95": 0.002222, "hl_relativo": 0.007815, "ic95_relativo": [0.00544, 0.009918], "n": 8}}}}


def registro_be1(desplazamiento):
    pasos = {}
    for b in range(1, 7):
        for nivel in ("L40", "L75"):
            for pos, br in enumerate("ABBA", 1):
                cpu = 50.0 * (1 + (desplazamiento if br == "B" else 0) + 0.0005 * ((b * pos) % 3 - 1))
                pasos[f"p1-{nivel}-b{b}-{pos}"] = {"type": "window", "attempts": [{
                    "level": nivel, "block": b, "arm": br, "valid": True, "namespace": "ob-a",
                    "journeys": {"orders_in_window": 1000}, "counters": {"cpu": {"ob-a": {"_total": {"cpu_s": cpu}}}}}]}
    return {"steps": pasos}


class Inscripcion(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        for n in ("b1", "b2", "b3"):
            shutil.copy(ib.CAMPANA / f"{n}.json", self.dir / f"{n}.json")
            shutil.copy(ib.SOLUCION / f"protocolo{n.upper()}.md", self.dir / f"protocolo{n.upper()}.md")
            if not json.loads((self.dir / f"{n}.json").read_text()).get("borrador"):
                self.skipTest(f"{n} ya está inscrito")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def args(self, n):
        return dict(plan=self.dir / f"{n}.json", protocolo=self.dir / f"protocolo{n.upper()}.md")

    def test_be1(self):
        self.assertTrue(ib.equivalencia_be1(registro_be1(-0.003))["equivalente"])
        self.assertFalse(ib.equivalencia_be1(registro_be1(0.03))["equivalente"])

    def test_b1(self):
        ib.inscribir_b1(B0, IMAGENES, "2026-11-18", **self.args("b1"))
        p = json.loads((self.dir / "b1.json").read_text())
        self.assertFalse(p["borrador"])
        self.assertNotIn("Borrador", p["descripcion"])
        self.assertIn("**Estado: inscrito el 2026-11-18", (self.dir / "protocoloB1.md").read_text())

    def test_b2(self):
        be1 = ib.equivalencia_be1(registro_be1(-0.003))
        r = ib.inscribir_b2(B0, IMAGENES, "2026-11-18", be1, **self.args("b2"))
        self.assertTrue(r["criterio_b0"]["cumple"])
        p = json.loads((self.dir / "b2.json").read_text())
        self.assertEqual([n["tasa"] for n in p["niveles"]], [12.5, 22.5])
        self.assertEqual((p["freq_ref_khz"], p["umbral_majfault"]), (2507475, 10))
        self.assertIn("entorno-b", [x["id"] for x in p["pasos"]])
        self.assertEqual(p["pasos"][[x["id"] for x in p["pasos"]].index("p")]["semilla"], 20261207)
        self.assertEqual(campana.validar_plan(p), [])
        texto = (self.dir / "protocoloB2.md").read_text()
        self.assertIn("L40 = 12,5 y L75 = 22,5 viajes por segundo (rodilla de B0)", texto)
        self.assertNotIn("borrador para inscribir", texto)
        self.assertIn("tolerancia de frecuencia del 15 %", texto)
        self.assertEqual(json.loads((self.dir / "b2.json").read_text())["estado_esperado"]["tolerancia_frecuencia"], 0.15)

    def test_b2_sin_equivalencia_no_escribe(self):
        antes = (self.dir / "b2.json").read_text()
        with self.assertRaises(SystemExit):
            ib.inscribir_b2(B0, IMAGENES, "2026-11-18", ib.equivalencia_be1(registro_be1(0.03)), **self.args("b2"))
        self.assertEqual((self.dir / "b2.json").read_text(), antes)

    def test_b3(self):
        ib.inscribir_b3(B0, IMAGENES, "2026-11-18", **self.args("b3"))
        p = json.loads((self.dir / "b3.json").read_text())
        self.assertFalse(p["borrador"])
        self.assertEqual([n.get("tasa") for n in p["niveles"]], [None, 12.5, 22.5])
        self.assertIs(p["estado_esperado"]["frecuencia_sin_carga"], False)
        self.assertEqual(p["estado_esperado"]["tolerancia_frecuencia"], 0.15)
        self.assertIn("tolerancia de frecuencia del 15 %", (self.dir / "protocoloB3.md").read_text())
        self.assertEqual(sum(x["bloques"] for x in p["pasos"] if x["tipo"] == "bloques"), 8)
        self.assertEqual(campana.validar_plan(p), [])
        self.assertIn("+0,78 %", (self.dir / "protocoloB3.md").read_text())

    def test_criterio_b0_falla(self):
        b0 = json.loads(json.dumps(B0))
        b0["aa_entre_copias"]["pares"]["cpu_namespace"]["semiancho_ic95"] = 0.2
        with self.assertRaises(SystemExit):
            ib.inscribir_b3(b0, IMAGENES, "2026-11-18", **self.args("b3"))


if __name__ == "__main__":
    unittest.main()
