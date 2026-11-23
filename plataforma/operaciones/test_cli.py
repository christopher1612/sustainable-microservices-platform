"""Subcomando ``plataforma diagnosticar``: informe 1.0.0, texto legible y códigos de salida 0/1/2."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo.informe import leer_informe
    from ..modelo.observacion import escribir_observacion
else:
    from modelo.informe import leer_informe
    from modelo.observacion import escribir_observacion

from .apoyo_pruebas import Llamada, Sintetica
from .diagnostico import diagnosticar
from .texto import informe_legible

RAIZ = Path(__file__).resolve().parents[2]


def ejecutar(*args):
    entorno = dict(os.environ, PYTHONPATH=str(RAIZ))
    return subprocess.run([sys.executable, "-m", "plataforma", "diagnosticar", *args], cwd=RAIZ, capture_output=True, text=True, env=entorno)


def sintetica(truncada=False):
    s = Sintetica()
    for _ in range(30):
        s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}", veces=3)])])
    s.documento["fuentes"][0]["truncada"] = truncada
    return s


class DiagnosticarTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def escribir(self, s, nombre="o"):
        leida = s.leida()
        escribir_observacion(self.dir / nombre, leida.documento, leida.spans)
        return str(self.dir / nombre / "observacion.json")

    def test_0_informe_de_texto_y_json_validado(self):
        ruta = self.escribir(sintetica())
        salida = self.dir / "informe.json"
        resultado = ejecutar(ruta, "--salida", str(salida))
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertTrue(resultado.stdout.startswith("Diagnóstico: 1 emitidas, 0 bloqueadas"))
        self.assertIn("R2 (agregar) POST /orders orders -> user", resultado.stdout)
        self.assertIn("Por qué no", resultado.stdout)
        informe = leer_informe(salida)
        self.assertEqual(informe.esquema, "plataforma/informe")
        como_json = ejecutar(ruta, "--json")
        self.assertEqual(json.loads(como_json.stdout)["resultados"], json.loads(salida.read_text(encoding="utf-8"))["resultados"])

    def test_0_tambien_sin_ninguna_recomendacion(self):
        s = Sintetica()
        s.transaccion("GET /a")
        resultado = ejecutar(self.escribir(s))
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("sin candidatos", resultado.stdout)

    def test_2_observacion_no_evaluable_con_su_informe(self):
        ruta = self.escribir(sintetica(truncada=True))
        resultado = ejecutar(ruta, "--json")
        self.assertEqual(resultado.returncode, 2)
        informe = json.loads(resultado.stdout)
        self.assertEqual(informe["evaluable"], {"valor": False, "motivos": ["fuente_truncada:trazas"]})
        self.assertNotIn("resultados", informe)
        self.assertIn("no evaluable", resultado.stderr)

    def test_2_entrada_rechazada_con_su_categoria(self):
        lista = self.dir / "lista.json"
        lista.write_text("[]\n", encoding="utf-8")
        vacio = self.dir / "vacio.json"
        vacio.write_text("", encoding="utf-8")
        for ruta in (lista, vacio, self.dir / "no-existe.json"):
            with self.subTest(ruta=ruta.name):
                resultado = ejecutar(str(ruta), "--json")
                self.assertEqual(resultado.returncode, 2)
                self.assertIn("Datos inválidos (", resultado.stderr)
                self.assertIn(json.loads(resultado.stdout)["error"]["categoria"], ("formato", "dato"))

    def test_parametro_de_sensibilidad_marcado(self):
        resultado = ejecutar(self.escribir(sintetica()), "--parametro", "m_min=4", "--json")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        informe = json.loads(resultado.stdout)
        self.assertTrue(informe["entradas"]["parametros"]["m_min"]["desviado"])
        self.assertEqual(ejecutar(self.escribir(sintetica(), "p"), "--parametro", "m_min").returncode, 2)
        self.assertEqual(ejecutar(self.escribir(sintetica(), "q"), "--parametro", "no_existe=1").returncode, 2)

    def test_sensibilidad_en_el_informe_solo_si_se_pide(self):
        if __package__ and "." in __package__:
            from ..catalogo import cargar_catalogo
            from ..modelo.observacion import leer_observacion
        else:
            from catalogo import cargar_catalogo
            from modelo.observacion import leer_observacion
        from .sensibilidad import recorrer, tabla

        ruta = self.escribir(sintetica(), "sens")
        por_defecto, con = self.dir / "a.json", self.dir / "b.json"
        self.assertEqual(ejecutar(ruta, "--salida", str(por_defecto)).returncode, 0)
        resultado = ejecutar(ruta, "--sensibilidad", "--salida", str(con))
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        normal = leer_informe(por_defecto)
        self.assertEqual((normal.version, normal.sensibilidad), ("1.0.0", None))
        self.assertNotIn("sensibilidad", json.loads(por_defecto.read_text(encoding="utf-8")))
        informe = leer_informe(con)
        self.assertEqual(informe.version, "1.2.0")
        leida = leer_observacion(ruta)
        esperado = recorrer(leida, cargar_catalogo(), base=Path(ruta).parent)
        self.assertEqual(informe.sensibilidad, esperado)
        # El texto es el del informe por defecto seguido de la tabla de «plataforma sensibilidad».
        texto_normal = ejecutar(ruta).stdout
        self.assertTrue(resultado.stdout.startswith(texto_normal.split("\nAdvertencias")[0].rstrip("\n")))
        self.assertIn(tabla(esperado).split("\n")[0], resultado.stdout)
        conflicto = ejecutar(ruta, "--sensibilidad", "--parametro", "m_min=3")
        self.assertEqual(conflicto.returncode, 2)
        self.assertIn("--sensibilidad", conflicto.stderr)

    def test_la_sensibilidad_del_informe_es_de_su_observacion(self):
        if __package__ and "." in __package__:
            from ..modelo.informe import informe_desde_json
            from ..modelo.tipos import ErrorDeValidacion
        else:
            from modelo.informe import informe_desde_json
            from modelo.tipos import ErrorDeValidacion
        ruta = self.escribir(sintetica(), "otra")
        salida = self.dir / "c.json"
        self.assertEqual(ejecutar(ruta, "--sensibilidad", "--salida", str(salida)).returncode, 0)
        datos = json.loads(salida.read_text(encoding="utf-8"))
        datos["sensibilidad"]["observacion_sha256"] = "0" * 64
        with self.assertRaises(ErrorDeValidacion):
            informe_desde_json(datos)

    def test_ayuda_con_los_codigos_de_salida(self):
        texto = ejecutar("--help").stdout
        self.assertIn("Códigos de salida", texto)
        for codigo in ("0 ", "1 ", "2 "):
            self.assertIn(f"\n  {codigo}", texto)


class TextoTests(unittest.TestCase):
    def test_guarda_separada_de_requisito(self):
        s = Sintetica()
        for i in range(40):
            s.transaccion("GET /a", [Llamada("cat", "GET /catalogue", clave="k", huella="h")], inicio=2_000_000 + i * 1_000_000, instancia="f")
            s.transaccion("GET /b", [Llamada("lst", "GET /lista", clave="k", huella="h")], inicio=2_500_000 + i * 1_000_000, instancia="f")
        s.declarar(
            tolerancia_obsolescencia=[{"proveedor": "cat", "punto_de_acceso": "GET /catalogue", "no_tolera": True, "origen": "operador"}],
            operacional={"sin_politicas_operacionales": True, "origen": "operador"},
        )
        texto = informe_legible(diagnosticar(s.leida(), commit=None))
        bloqueadas = texto.index("Bloqueadas por una guarda")
        abstenidas = texto.index("Abstenidas por un requisito")
        self.assertIn("R5 (cachear) front -> cat GET /catalogue: guarda G5 (declarada)", texto[bloqueadas:abstenidas])
        self.assertIn("tolerancia_no_declarada", texto[abstenidas:])
        self.assertIn("front -> lst GET /lista", texto[abstenidas:])

    def test_alternativas_agrupadas(self):
        s = Sintetica()
        for _ in range(30):
            s.transaccion("GET /a", [Llamada("u", "GET /u", [Llamada("v", "GET /v/{id}", veces=2)])])
        texto = informe_legible(diagnosticar(s.leida(), commit=None))
        self.assertIn("alternativa: R1 (consolidar) u -> v: abstenida", texto)


if __name__ == "__main__":
    unittest.main()
