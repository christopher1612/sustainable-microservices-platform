import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_s3 as s


class Funciones(unittest.TestCase):
    def test_pendiente_y_theil_sen(self):
        xs = [0.436, 4.448, 16.448, 64.448]
        ys = [0.001 - 0.0002 * x for x in xs]
        self.assertAlmostEqual(s.pendiente(xs, ys), -0.0002)
        self.assertAlmostEqual(s.theil_sen(xs, ys), -0.0002)

    def test_brazos_y_dosis(self):
        self.assertEqual(s.BRAZOS, ("c0", "c4", "c16", "c64", "p0", "p4", "p16", "p64"))
        self.assertEqual(s.X_KIB[64], 64.448)


@unittest.skipUnless((s.SOLUCION / s.REGISTRO).is_file(), "falta el registro versionado de S3")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(s.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
