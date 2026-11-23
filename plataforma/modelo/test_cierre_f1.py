"""El ejemplo de documentacion/mejora/plataforma/f1-cierre.md se ejecuta y emite un informe válido."""

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CIERRE = RAIZ / "documentacion" / "mejora" / "plataforma" / "f1-cierre.md"


class EjemploDelCierreTests(unittest.TestCase):
    def test_el_ejemplo_construye_una_observacion_y_emite_un_informe_valido(self):
        bloques = re.findall(r"```python\n(.*?)```", CIERRE.read_text(encoding="utf-8"), re.DOTALL)
        self.assertEqual(len(bloques), 1)
        codigo = bloques[0] + (
            "\nfrom plataforma.modelo.informe import informe_desde_json"
            "\nfrom plataforma.modelo import a_json"
            "\nassert informe_desde_json(a_json(informe)).evaluable.valor"
            "\nassert informe.entradas.catalogo.sha256 == catalogo.sha256"
            "\nassert len(huella) == 64"
            "\nprint('ok')\n"
        )
        entorno = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
        resultado = subprocess.run(
            [sys.executable, "-c", codigo], cwd=RAIZ, capture_output=True, text=True, env=entorno
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout.strip(), "ok")


if __name__ == "__main__":
    unittest.main()
