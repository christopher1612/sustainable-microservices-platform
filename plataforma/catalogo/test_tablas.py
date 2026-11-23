import contextlib
import io
import re
import tempfile
import unittest
from pathlib import Path

from . import tablas
from .cargador import cargar_catalogo


class TablasGeneradasTests(unittest.TestCase):
    def test_los_archivos_coinciden_con_el_catalogo(self):
        self.assertEqual(tablas.diferencias(), [], "regenerar con python3 -m plataforma.catalogo.tablas --escribir")

    def test_generacion_determinista(self):
        self.assertEqual(tablas.generar(), tablas.generar())

    def test_cada_fila_tiene_todas_sus_columnas(self):
        for nombre, contenido in tablas.generar().items():
            columnas = len(re.findall(r"L\{", contenido.splitlines()[1]))
            cuerpo = contenido.split("\\midrule\n")[1].split("\\bottomrule")[0]
            for fila in cuerpo.split("\\addlinespace"):
                with self.subTest(tabla=nombre, fila=fila[:40]):
                    self.assertEqual(fila.count(" &"), columnas - 1)

    def test_una_fila_por_regla_y_por_parametro(self):
        generadas = tablas.generar()
        catalogo = cargar_catalogo()
        self.assertEqual(generadas["reglas"].count("\\\\\n") - 1, len(catalogo.reglas))
        self.assertEqual(generadas["parametros"].count("\\\\\n") - 1, len(catalogo.documento.parametros))
        self.assertEqual(generadas["evidencia"].count("\\\\\n") - 1, len(catalogo.reglas))
        self.assertEqual(generadas["guardas"].count("\\\\\n") - 1, len(catalogo.documento.guardas))

    def test_la_tabla_de_guardas_incluye_las_de_comparar(self):
        guardas = tablas.generar()["guardas"]
        self.assertIn("    anfitrion & Control del anfitrión & comparación & --- & evidenciada, declarada \\\\", guardas)
        self.assertIn("    G3 & Factor de red & comparación &", guardas)

    def test_el_predicado_sale_de_los_datos(self):
        self.assertIn(
            r"\(f_{\mathrm{rep}}(o, u \to v; m_{\min}) \ge \varphi_{\mathrm{rep}}\)", tablas.generar()["reglas"]
        )


class TablasDelManuscritoTests(unittest.TestCase):
    def test_tesis_tablas_coincide_con_el_catalogo(self):
        self.assertEqual(
            tablas.diferencias_manuscrito(), [], "regenerar con python3 -m plataforma.catalogo.tablas --escribir-manuscrito"
        )

    def test_sin_nombres_de_archivo(self):
        for nombre, contenido in tablas.generar_manuscrito().items():
            with self.subTest(tabla=nombre):
                self.assertIsNone(tablas.ARCHIVO.search(contenido), contenido)
                self.assertNotIn("plataforma/", contenido)

    def test_solo_cambian_la_cabecera_y_las_notas_con_archivo(self):
        generadas, manuscrito = tablas.generar(), tablas.generar_manuscrito()
        self.assertEqual(list(manuscrito), list(tablas.TABLAS_MANUSCRITO))
        self.assertLessEqual(manuscrito.keys(), generadas.keys())
        for nombre in ("reglas", "evidencia"):
            self.assertEqual(generadas[nombre].splitlines()[1:], manuscrito[nombre].splitlines()[1:])
        distintas = [
            (a, b) for a, b in zip(generadas["parametros"].splitlines()[1:], manuscrito["parametros"].splitlines()[1:]) if a != b
        ]
        self.assertEqual(len(distintas), 1)
        original, recortada = distintas[0]
        self.assertIn("sensibilidadK.json", original)
        self.assertTrue(original.startswith(recortada.rstrip(" \\")))

    def test_escribir_y_comprobar_en_otro_directorio(self):
        with tempfile.TemporaryDirectory() as carpeta:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(tablas.main(["--comprobar-manuscrito", carpeta]), 1)
            self.assertEqual(tablas.main(["--escribir-manuscrito", carpeta]), 0)
            self.assertEqual(sorted(p.name for p in Path(carpeta).iterdir()), ["evidencia.tex", "parametros.tex", "reglas.tex"])
            self.assertEqual(tablas.main(["--comprobar-manuscrito", carpeta]), 0)

    def test_guardas_en_el_manuscrito_solo_con_la_opcion(self):
        with tempfile.TemporaryDirectory() as carpeta:
            self.assertEqual(tablas.main(["--escribir-manuscrito", carpeta]), 0)
            self.assertFalse((Path(carpeta) / "guardas.tex").exists())
            with contextlib.redirect_stdout(io.StringIO()) as salida:
                self.assertEqual(tablas.main(["--comprobar-manuscrito", carpeta, "--con-guardas"]), 1)
            self.assertIn("guardas.tex", salida.getvalue())
            self.assertEqual(tablas.main(["--escribir-manuscrito", carpeta, "--con-guardas"]), 0)
            self.assertEqual(sorted(p.name for p in Path(carpeta).iterdir()), ["evidencia.tex", "guardas.tex", "parametros.tex", "reglas.tex"])
            self.assertEqual(tablas.main(["--comprobar-manuscrito", carpeta, "--con-guardas"]), 0)
            # La variante del manuscrito solo cambia la cabecera, sin nombres de archivo.
            contenido = (Path(carpeta) / "guardas.tex").read_text(encoding="utf-8")
            self.assertEqual(contenido.splitlines()[1:], tablas.generar()["guardas"].splitlines()[1:])
            self.assertNotIn("plataforma/", contenido)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            tablas.main(["--comprobar", "--con-guardas"])


class TextoLatexTests(unittest.TestCase):
    def test_caracteres_especiales_y_simbolos(self):
        self.assertEqual(tablas.texto("5 % & más"), r"5 \% \& más")
        self.assertEqual(tablas.texto("a → b ≥ c"), r"a \(\rightarrow\) b \(\ge\) c")
        self.assertEqual(tablas.texto("f_rep y ε_cal y N_min"), r"\(f_{\mathrm{rep}}\) y \(\varepsilon_{\mathrm{cal}}\) y \(N_{\min}\)")

    def test_un_caracter_sin_traduccion_es_un_error(self):
        with self.assertRaises(ValueError):
            tablas.texto("q̂")

    def test_numeros(self):
        self.assertEqual(tablas.numero("16384"), r"16\,384")
        self.assertEqual(tablas.numero("1448"), "1448")
        self.assertEqual(tablas.numero("1/2"), "1/2")


if __name__ == "__main__":
    unittest.main()
