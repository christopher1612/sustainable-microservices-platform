"""Exportación a Markdown del texto legible (``--md`` de ``diagnosticar`` y ``comparar``)."""

import contextlib
import io
import re
import tempfile
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..cli import main
    from ..modelo.observacion import escribir_observacion
else:
    from cli import main
    from modelo.observacion import escribir_observacion

from .markdown import a_markdown, escapar, texto_plano

INSTANTANEAS = Path(__file__).resolve().parents[1] / "instantaneas"
MUESTRAS = [INSTANTANEAS / "diagnostico" / "sock-shop-original-10.txt", INSTANTANEAS / "diagnostico" / "online-boutique-10-1.txt",
            INSTANTANEAS / "comparacion" / "lazo-r2-campana2.txt", INSTANTANEAS / "comparacion" / "lazo-r2-sin-registro.txt"]


def lineas_del_texto(texto):
    return [re.sub(r"^- ", "", l.strip()) for l in texto.split("\n") if l.strip()]


def _ejecutar(*argumentos):
    salida, errores = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(errores):
        codigo = main(list(argumentos))
    return codigo, salida.getvalue(), errores.getvalue()


class MarkdownTests(unittest.TestCase):
    def test_no_pierde_ni_cambia_ninguna_linea(self):
        for ruta in MUESTRAS:
            with self.subTest(ruta=ruta.name):
                texto = ruta.read_text(encoding="utf-8")
                self.assertEqual(texto_plano(a_markdown(texto)), lineas_del_texto(texto))

    def test_estructura(self):
        md = a_markdown((INSTANTANEAS / "diagnostico" / "sock-shop-original-10.txt").read_text(encoding="utf-8"))
        self.assertTrue(md.startswith("**Diagnóstico: "))
        self.assertIn("\n### Recomendaciones emitidas (1), por preferencia y prioridad:\n\n- 1\\. R2 (agregar)", md)
        self.assertIn("\n  - f_rep(m=2) >= phi_rep: 1 frente a 1/2, margen 1/2\n", md)
        self.assertIn("\nLíneas base: ", md)  # una línea suelta es un párrafo, no un encabezado
        self.assertNotIn("\n\n\n", md)

    def test_escapes(self):
        self.assertEqual(escapar("f_rep y _total y a*b y `x` y <b> y a < b"), "f_rep y \\_total y a\\*b y \\`x\\` y \\<b> y a < b")
        self.assertEqual(escapar("# no es título"), "\\# no es título")
        self.assertEqual(escapar("1. no es lista"), "1\\. no es lista")


class LineaDeComandosTests(unittest.TestCase):
    def test_diagnosticar_y_comparar_con_md(self):
        if __package__ and "." in __package__:
            from ..comparacion.apoyo_pruebas import lado, pedidos
        else:
            from comparacion.apoyo_pruebas import lado, pedidos
        with tempfile.TemporaryDirectory() as carpeta:
            rutas = []
            for nombre, posterior, user in (("a", False, 3), ("b", True, 1)):
                s = lado(posterior=posterior)
                pedidos(s, user=user)
                leida = s.leida()
                escribir_observacion(Path(carpeta) / nombre, leida.documento, leida.spans, leida.metricas, leida.energia)
                rutas.append(str(Path(carpeta) / nombre / "observacion.json"))
            for argumentos in (("diagnosticar", rutas[0]), ("comparar", *rutas, "--tratada", "R2|POST /orders|orders->user")):
                with self.subTest(subcomando=argumentos[0]):
                    codigo, texto, errores = _ejecutar(*argumentos)
                    self.assertEqual(codigo, 0, errores)
                    codigo, md, _ = _ejecutar(*argumentos, "--md")
                    self.assertEqual(codigo, 0)
                    self.assertEqual(md, a_markdown(texto))
                    self.assertEqual(texto_plano(md), lineas_del_texto(texto))
                    codigo, _, errores = _ejecutar(*argumentos, "--md", "--json")
                    self.assertEqual(codigo, 2)
                    self.assertIn("--md y --json son incompatibles", errores)


if __name__ == "__main__":
    unittest.main()
