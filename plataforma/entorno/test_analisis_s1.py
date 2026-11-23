import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_s1 as s


class Anonimizacion(unittest.TestCase):
    def test_comm_y_mensaje(self):
        texto = '{"comm": "editor", "mensaje": "por encima del l\\u00edmite: editor(12) 0.7; cerrar"}'
        r = s.anonimizar(texto)
        self.assertNotIn("editor", r)
        self.assertIn("ajeno(12)", r)


@unittest.skipUnless((s.SOLUCION / "s1Registro.json.gz").is_file(), "faltan los registros versionados de S1")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(s.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
