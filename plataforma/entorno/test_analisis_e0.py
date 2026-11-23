import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_e0 as e


@unittest.skipUnless((e.SOLUCION / "e0RegistroReposoBloques.json.gz").is_file(), "faltan los registros versionados de E0")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(e.main(["--check"]), 0)

    def test_anonimiza_procesos_ajenos(self):
        self.assertEqual(e.anonimizar('{"pid": 1, "comm": "editor", "nucleos": 0.1}'), '{"pid": 1, "comm": "ajeno", "nucleos": 0.1}')


if __name__ == "__main__":
    unittest.main()
