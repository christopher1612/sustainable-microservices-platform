import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import campana
from entorno import referencia_reposo_s4 as r


def registro(nucleos, valida=True):
    pasos = {}
    for ronda, valores in enumerate(nucleos, 1):
        for brazo, n in zip(r.BRAZOS, valores):
            pasos[f"r{ronda}-{brazo}"] = {"type": "window", "attempts": [{
                "arm": brazo, "namespace": "ss-x", "valid": valida,
                "counters": {"duration_s": 180.0, "cpu": {"ss-x": {"_total": {"cpu_s": n * 180.0}}}}}]}
    return {"meta": {"precondiciones": [{"valores": {"kernel": "k"}}]}, "steps": pasos}


class Calculo(unittest.TestCase):
    def test_maximo_entre_brazos_de_la_mediana(self):
        res = r.calcular(registro([(0.040, 0.050, 0.060, 0.090), (0.042, 0.052, 0.061, 0.095)]))
        self.assertTrue(res["estable"])
        self.assertEqual(res["ref_nucleos"], 0.0925)
        self.assertEqual(res["umbral_reposo"], 0.1425)

    def test_inestable_si_las_rondas_difieren(self):
        self.assertFalse(r.calcular(registro([(0.04, 0.05, 0.06, 0.09), (0.04, 0.05, 0.06, 0.12)]))["estable"])

    def test_inestable_si_hay_invalidas(self):
        self.assertFalse(r.calcular(registro([(0.04,) * 4, (0.04,) * 4], valida=False))["estable"])


class Aplicar(unittest.TestCase):
    def test_inscribe_en_una_copia_del_plan_y_valida(self):
        with tempfile.TemporaryDirectory() as d:
            plan = Path(d) / "s4.json"
            shutil.copy(r.PLAN, plan)
            original = json.loads(plan.read_text())
            if not original.get("borrador"):
                self.skipTest("s4.json ya está inscrito")
            r.aplicar(0.0925, plan)
            nuevo = json.loads(plan.read_text())
            self.assertEqual(nuevo["reglas_e0"], {"ref_nucleos": 0.0925})
            self.assertFalse(nuevo["borrador"])
            self.assertNotIn("drenaje_nucleos", nuevo["ventana"])
            self.assertEqual(campana.validar_plan(nuevo), [])


@unittest.skipUnless((r.SOLUCION / r.REGISTRO).is_file(), "falta el registro versionado de la referencia de reposo de S4")
class Recalculo(unittest.TestCase):
    def test_reproduce_el_resultado_versionado(self):
        self.assertEqual(r.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
