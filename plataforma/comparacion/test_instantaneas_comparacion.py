"""Instantáneas de la comparación en la suite: el lazo real con la campaña 3 y la pareja sin registro.

El resto (campaña 2 y sensibilidad) lo comprueba ``plataforma/comparacion/instantaneas.py --check`` en
``verificar.sh`` y en la integración continua.
"""

import unittest

from .instantaneas import DESTINO, generar


class InstantaneasComparacionTests(unittest.TestCase):
    def test_lazo_real_y_sin_registro(self):
        generadas = generar({"lazo-r2-campana3", "lazo-r2-sin-registro"})
        self.assertEqual(len(generadas), 4)
        for archivo, texto in sorted(generadas.items()):
            with self.subTest(archivo=archivo):
                self.assertEqual(texto, (DESTINO / archivo).read_text(encoding="utf-8"), f"regenerar con instantaneas.py --actualizar si el cambio es deliberado: {archivo}")


if __name__ == "__main__":
    unittest.main()
