"""Una celda de las instantáneas del motor por operación, dentro de la suite.

La comprobación completa (las quince celdas) la hace ``plataforma/verificar.sh`` con
``operaciones/instantaneas.py --check``; aquí se comprueba una celda de cada sistema para que una
deriva se vea también al correr solo las pruebas.
"""

import contextlib
import io
import unittest

from . import instantaneas


class InstantaneasDiagnosticoTests(unittest.TestCase):
    def test_una_celda_de_cada_sistema_coincide(self):
        generadas = instantaneas.generar({"sock-shop-original-1", "online-boutique-10-1"})
        self.assertEqual(len(generadas), 4)
        self.assertEqual(instantaneas.diferencias(generadas), [])

    def test_uso(self):
        with contextlib.redirect_stderr(io.StringIO()) as salida:
            self.assertEqual(instantaneas.main([]), 2)
        self.assertIn("uso:", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
