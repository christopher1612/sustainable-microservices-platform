import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_e1 as e


class Estadistica(unittest.TestCase):
    def test_critico_wilcoxon_tablas(self):
        # Valores de tablas del rango con signo (una cola): n = 10, α = 0,05 -> 10; n = 18, α = 0,05 -> 47.
        self.assertEqual(e.critico_wilcoxon(10, 0.05), 10)
        self.assertEqual(e.critico_wilcoxon(18, 0.05), 47)
        self.assertEqual(e.critico_wilcoxon(3, 0.05), -1)

    def test_hodges_lehmann_y_equivalencia(self):
        filas = [{"d": math.log(1 + x)} for x in (0.001, -0.002, 0.0005, -0.001, 0.002, 0.0, -0.0015, 0.001, 0.0003, -0.0007)]
        r = e.equivalencia(filas)
        self.assertTrue(r["equivalente"])
        self.assertLess(r["p_tost"][0], 0.05)
        lejos = [{"d": math.log(1.03) + f["d"]} for f in filas]
        self.assertFalse(e.equivalencia(lejos)["equivalente"])

    def test_ols(self):
        xs = [[1.0, 0.0], [1.0, 1.0], [1.0, 2.0]]
        b = e.ols(xs, [1.0, 3.0, 5.0])
        self.assertAlmostEqual(b[0], 1.0)
        self.assertAlmostEqual(b[1], 2.0)


@unittest.skipUnless((e.SOLUCION / e.REGISTROS["e1"]).is_file(), "faltan los registros versionados de E1")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(e.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
