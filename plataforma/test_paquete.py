"""The platform is an importable package: no module edits sys.path to load it."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CODIGO = """
import sys
before = list(sys.path)
import plataforma.informe
import plataforma.cli
import plataforma.motor.recomendacion
import plataforma.motor.balance
import plataforma.dependencias.aristas
import plataforma.metricas.pod
import plataforma.visor.casos
import plataforma.visor.generar
import plataforma.modelo
import plataforma.catalogo
import plataforma.catalogo.tablas
assert sys.path == before, "sys.path cambió al importar"
for nombre in ("informe", "motor", "modelo", "catalogo"):
    assert nombre not in sys.modules, f"módulo de primer nivel cargado: {nombre}"
print("ok")
"""

# Los módulos de plataforma/entorno que importan otros de la plataforma se cargan como paquete sin una segunda
# identidad de primer nivel (entorno.*, metricas.*, …). Quedan fuera censo_boutique, que depende de
# refactor/boutique (carga entorno como módulo de primer nivel), y los módulos de V1, que no son de esta migración.
CODIGO_ENTORNO = """
import importlib, sys
before = list(sys.path)
MIGRADOS = (
    "admision", "analisis_campana2", "analisis_campana3", "balance_campanas", "campana", "campana2", "campana3",
    "carga_aislada", "comprobacion_r2", "contadores_perf", "control_observacion", "diagnostico_boutique",
    "diagnostico_cobertura", "figuras_campana2", "figuras_campana3", "frontend_trazas.censo", "generador_abierto",
    "medicion_r2", "memoria_cgroup", "puerta_seca", "recalcular_boutique", "recalcular_campana2",
    "recalcular_campana3", "recalcular_cobertura", "reglas_e0", "sensibilidad_k", "verificacion_r3", "viaje_boutique",
)
for nombre in MIGRADOS:
    importlib.import_module(f"plataforma.entorno.{nombre}")
import plataforma.comparacion.registro as registro
a2, a3, estadistica = registro.analisis()
assert a2.__name__ == "plataforma.entorno.analisis_campana2", a2.__name__
assert estadistica.__name__ == "plataforma.metricas.estadistica", estadistica.__name__
assert sys.path == before, "sys.path cambió al importar"
primer_nivel = ("entorno", "motor", "informe", "metricas", "modelo", "operaciones", "dependencias", "recoleccion", "catalogo", "heredado", "infraestructura")
cargados = sorted(n for n in sys.modules if n.split(".")[0] in primer_nivel)
assert not cargados, cargados
print(len(MIGRADOS))
"""


def _env():
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    return env


class PaqueteTests(unittest.TestCase):
    def test_import_as_a_package_without_touching_sys_path(self):
        result = subprocess.run(
            [sys.executable, "-c", CODIGO], cwd=ROOT, capture_output=True, text=True, env=_env()
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "ok")

    def test_entorno_se_importa_como_paquete_sin_segunda_identidad(self):
        result = subprocess.run([sys.executable, "-c", CODIGO_ENTORNO], cwd=ROOT, capture_output=True, text=True, env=_env())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(int(result.stdout.strip()), 28)

    def test_module_entry_point_runs_from_another_directory(self):
        env = _env()
        env["PYTHONPATH"] = str(ROOT)
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [sys.executable, "-m", "plataforma", "informe", "--ejemplo", "alternativa", "--json"],
                cwd=folder,
                capture_output=True,
                text=True,
                env=env,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"regla": "R2"', result.stdout)


if __name__ == "__main__":
    unittest.main()
