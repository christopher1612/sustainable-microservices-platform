import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_s5 as s


def ventana(nivel, bloque, brazo, valida=True, cpu=1.0):
    return {"type": "window", "attempts": [{"level": nivel, "block": bloque, "arm": brazo, "valid": valida, "position": 1}],
            "cpu": cpu}


class Funciones(unittest.TestCase):
    def test_unidades_exigen_los_dos_brazos_validos(self):
        reg = {"steps": {"a": ventana("L40", 1, "sin"), "b": ventana("L40", 1, "cache"),
                         "c": ventana("L75", 1, "sin"), "d": ventana("L75", 1, "cache", valida=False), "meta": {}}}
        completas, incompletas = s.unidades(reg)
        self.assertEqual([(u["nivel"], u["bloque"]) for u in completas], [("L40", 1)])
        self.assertEqual([(u["nivel"], u["bloque"]) for u in incompletas], [("L75", 1)])

    def test_tost_equivalente_con_diferencias_pequenas(self):
        ds = [math.log(1 + d) for d in (-0.004, -0.002, 0.0, 0.001, 0.003, -0.001, 0.002, -0.003)]
        self.assertTrue(s.tost(ds, 0.02)["equivalente"])
        self.assertFalse(s.tost([d - 0.05 for d in ds], 0.02)["equivalente"])


@unittest.skipUnless((s.SOLUCION / s.REGISTRO).is_file(), "falta el registro versionado de S5")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(s.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
