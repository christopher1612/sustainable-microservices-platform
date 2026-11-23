"""Subcomandos ``plataforma comparar`` y ``plataforma sensibilidad``: salida y códigos 0/1/2."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo.comparacion import leer_comparacion
    from ..modelo.informe import escribir_informe
    from ..operaciones.diagnostico import diagnosticar
else:
    from modelo.comparacion import leer_comparacion
    from modelo.informe import escribir_informe
    from operaciones.diagnostico import diagnosticar

from .casos import CAMPANAS, CONTROLES, escribir

RAIZ = Path(__file__).resolve().parents[2]


def ejecutar(*args):
    entorno = dict(os.environ, PYTHONPATH=str(RAIZ))
    return subprocess.run([sys.executable, "-m", "plataforma", *args], cwd=RAIZ, capture_output=True, text=True, env=entorno)


DATOS = Path("plataforma/comparacion/datos/lazo-r2")
ORDEN_EJEMPLO = (
    "comparar", str(DATOS / "antes" / "observacion.json"), str(DATOS / "despues" / "observacion.json"),
    "--registro", "documentacion/solucion/campana3.json", "--estimador", "diferencia", "--metrica-principal", "cpu_par",
    "--declarar", "sin_politicas_operacionales=replicas: 1 en los 14 despliegues; sin HPA, ScaledObject ni VPA",
    "--declarar", "asignacion_fija=nodeSelector por servicio (protocoloCampana3.md)",
)


class EjemploVersionadoTests(unittest.TestCase):
    """El caso mínimo versionado de `comparar` (lazo cerrado real de R2 en Sock Shop), invocable desde la línea de
    comandos tal cual: `python3 -m plataforma <ORDEN_EJEMPLO>` desde la raíz del repositorio."""

    def test_los_datos_versionados_son_los_de_casos(self):
        with tempfile.TemporaryDirectory() as carpeta:
            escribir(carpeta)
            for lado in ("antes", "despues"):
                for archivo in ("observacion.json", "spans.jsonl.gz"):
                    with self.subTest(lado=lado, archivo=archivo):
                        self.assertEqual((RAIZ / DATOS / lado / archivo).read_bytes(), (Path(carpeta) / lado / archivo).read_bytes())

    def test_orden_del_ejemplo(self):
        r = ejecutar(*ORDEN_EJEMPLO)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("R2|POST /orders|orders->user: transformación verificada; efecto corroborado", r.stdout)
        self.assertIn("deja de emitirse: R2|POST /orders|orders->user", r.stdout)
        sin_registro = ejecutar(*ORDEN_EJEMPLO[:3])
        self.assertEqual(sin_registro.returncode, 0, sin_registro.stderr)
        self.assertIn("R2|POST /orders|orders->user: transformación verificada; efecto sin_datos", sin_registro.stdout)


class CompararCliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls._tmp.name)
        cls.leidas = escribir(cls.dir)
        cls.antes = str(cls.dir / "antes" / "observacion.json")
        cls.despues = str(cls.dir / "despues" / "observacion.json")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_0_lazo_real_con_registro(self):
        salida = self.dir / "comparacion.json"
        declarar = [x for k, v in CONTROLES.items() for x in ("--declarar", f"{k}={v}")]
        r = ejecutar("comparar", self.antes, self.despues, "--registro", str(CAMPANAS["campana3"]), "--estimador", "diferencia", "--metrica-principal", "cpu_par", *declarar, "--salida", str(salida))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("R2|POST /orders|orders->user: transformación verificada; efecto corroborado", r.stdout)
        self.assertIn("cpu_par [10] (medida, efecto): 0.0107848 -> 0.00877102 s·núcleo/UF, -19.1%", r.stdout)
        comparacion = leer_comparacion(salida)
        self.assertEqual(comparacion.lazo.deja_de_emitirse, ["R2|POST /orders|orders->user"])

    def test_informe_de_antes_dado_y_sin_registro(self):
        informe = self.dir / "informe.json"
        escribir_informe(informe, diagnosticar(self.leidas["antes"], commit=None))
        r = ejecutar("comparar", self.antes, self.despues, "--informe-antes", str(informe), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        datos = json.loads(r.stdout)
        self.assertEqual(datos["entradas"]["antes"]["informe_sha256"], __import__("hashlib").sha256(informe.read_bytes()).hexdigest())
        self.assertEqual(datos["veredictos"][0]["efecto"], "sin_datos")

    def test_2_no_comparables_con_su_categoria(self):
        r = ejecutar("comparar", self.antes, self.antes, "--json")
        self.assertEqual(r.returncode, 2)
        datos = json.loads(r.stdout)
        self.assertFalse(datos["comparable"]["valor"])
        self.assertIn("misma_observacion", r.stderr)
        r = ejecutar("comparar", self.antes, self.despues, "--parametro", "m_min=3")
        self.assertEqual(r.returncode, 0, r.stderr)  # el informe de antes se diagnostica con los mismos parámetros

    def test_2_entrada_invalida(self):
        r = ejecutar("comparar", self.antes, self.despues, "--declarar", "otra=x", "--json")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(json.loads(r.stdout)["error"]["campo"], "--declarar")
        r = ejecutar("comparar", self.antes, str(self.dir / "no-existe.json"))
        self.assertEqual(r.returncode, 2)
        r = ejecutar("comparar", self.antes, self.despues, "--registro", str(CAMPANAS["campana3"]), "--brazo-despues", "Z")
        self.assertEqual(r.returncode, 2)
        self.assertIn("brazo 'Z'", r.stderr)

    def test_sensibilidad_tabla_y_json(self):
        r = ejecutar("sensibilidad", self.antes, "--solo", "m_min")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("m_min            4          0  desaparecen R2|POST /orders|orders->user", r.stdout)
        r = ejecutar("sensibilidad", self.antes, "--solo", "beta_min", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([v["valor"] for v in json.loads(r.stdout)["parametros"][0]["valores"]], ["512", "1448", "4096", "16384"])
        r = ejecutar("sensibilidad", self.antes, "--par", "m_min")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
