import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_s1_sobrecosto as s


@unittest.skipUnless((s.SOLUCION / s.REGISTRO).is_file(), "falta el registro versionado del paso 5 de S1")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(s.main(["--check"]), 0)

    def test_orden_de_los_bloques(self):
        r = s.analizar()
        self.assertEqual([r["ventanas"][f"b1-{i}"]["brazo"] for i in range(1, 5)], ["sin_trazas", "con_trazas", "con_trazas", "sin_trazas"])
        self.assertEqual([r["ventanas"][f"b2-{i}"]["brazo"] for i in range(1, 5)], ["con_trazas", "sin_trazas", "sin_trazas", "con_trazas"])


if __name__ == "__main__":
    unittest.main()
