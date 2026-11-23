import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import figuras_s3 as f


@unittest.skipUnless(f.RESULTADOS.is_file(), "faltan los resultados versionados de S3")
class Figura(unittest.TestCase):
    def test_cuatro_dosis_y_pendiente(self):
        r = json.loads(f.RESULTADOS.read_text())
        texto = f.svg(r)
        self.assertEqual(texto.count("<circle"), 4)
        self.assertIn("13,0 µs de CPU por KiB y pedido", texto)
        self.assertEqual([round(x, 3) for _, x, _, _, _ in f.puntos(r)], [0.436, 4.448, 16.448, 64.448])

    def test_reproduce_la_figura_versionada(self):
        r = json.loads(f.RESULTADOS.read_text())
        self.assertEqual(f.svg(r), (f.OUT / f.NOMBRE).read_text())


if __name__ == "__main__":
    unittest.main()
