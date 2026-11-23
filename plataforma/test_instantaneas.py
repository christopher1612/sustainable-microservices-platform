"""Characterization snapshots of the engine, the report and the command line.

Each snapshot is the current output on a recorded observation of the
repository: the examples under plataforma/ejemplos and the records under
documentacion/solucion that the engine consumes (the Sock Shop coverage cells,
the Online Boutique cells, the census graphs and the R3 verification cells).
A change in any of them must be deliberate: rewrite the snapshots with

    python3 plataforma/test_instantaneas.py --actualizar

and explain in the commit what changed and why.
"""

import gzip
import json
import subprocess
import sys
import unittest
from pathlib import Path

PLATAFORMA = Path(__file__).resolve().parent
ROOT = PLATAFORMA.parent
SOLUCION = ROOT / "documentacion" / "solucion"
INSTANTANEAS = PLATAFORMA / "instantaneas"

if str(PLATAFORMA) not in sys.path:
    sys.path.insert(0, str(PLATAFORMA))

from dependencias.aristas import edges_from_jaeger, tasas_silencio  # noqa: E402
from dependencias.ventanas import payload_de_filas  # noqa: E402
from entorno.admision import grafo_java  # noqa: E402
from informe import informe_de_fuentes  # noqa: E402
from motor.recomendacion import informar  # noqa: E402

EJ = "plataforma/ejemplos"
ALTERNATIVA = ("--jaeger", f"{EJ}/alternativa/jaeger.json", "--front", f"{EJ}/alternativa/front.log")
SILENCIO = (
    "--jaeger",
    f"{EJ}/silencio/jaeger.json",
    "--front",
    f"{EJ}/silencio/front.log",
    "--cpu",
    f"{EJ}/silencio/cpu.json",
    "--red",
    f"{EJ}/silencio/red.json",
    "--kepler",
    f"{EJ}/silencio/kepler.json",
)
BALANCE = ("--antes", f"{EJ}/balance/antes.json", "--despues", f"{EJ}/balance/despues.json")

# Invocations whose output (stdout, stderr and exit code) is fixed. Paths are
# relative to the repository root so the snapshot does not depend on the machine.
INVOCACIONES = {
    "ejemplo_silencio": ("informe", "--ejemplo", "silencio"),
    "ejemplo_silencio_json": ("informe", "--ejemplo", "silencio", "--json"),
    "ejemplo_alternativa": ("informe", "--ejemplo", "alternativa"),
    "ejemplo_alternativa_json": ("informe", "--ejemplo", "alternativa", "--json"),
    "archivos_alternativa": ("informe", *ALTERNATIVA, "--completo"),
    "archivos_alternativa_json": ("informe", *ALTERNATIVA, "--completo", "--json"),
    "archivos_alternativa_incompleto": ("informe", *ALTERNATIVA),
    "archivos_silencio": ("informe", *SILENCIO),
    "archivos_silencio_json": ("informe", *SILENCIO, "--json"),
    "archivos_silencio_completo": ("informe", *SILENCIO, "--completo"),
    "ventana_de_silencio": (
        "informe",
        *ALTERNATIVA,
        "--completo",
        "--jaeger-silencio",
        f"{EJ}/alternativa/jaeger.json",
        "--json",
    ),
    "g1_cpu": ("informe", *ALTERNATIVA, "--completo", "--senal-principal", "cpu_millicores"),
    "g1_joules_json": ("informe", *ALTERNATIVA, "--completo", "--senal-principal", "joules", "--json"),
    "g3": ("informe", *ALTERNATIVA, "--completo", "--factor-red-cambio"),
    "g3_con_diseno": ("informe", *ALTERNATIVA, "--completo", "--factor-red-cambio", "--cambio-de-diseno"),
    "g4": ("informe", *ALTERNATIVA, "--completo", "--operacional", "keda"),
    "balance_antes_despues": ("informe", *ALTERNATIVA, "--completo", *BALANCE, "--arista", "orders", "user"),
    "balance_antes_despues_json": (
        "informe",
        *ALTERNATIVA,
        "--completo",
        *BALANCE,
        "--arista",
        "orders",
        "user",
        "--json",
    ),
    "balance_campana3": (
        "informe",
        *ALTERNATIVA,
        "--completo",
        "--antes",
        f"{EJ}/balance/campana3/antes.json",
        "--despues",
        f"{EJ}/balance/campana3/despues.json",
        "--arista",
        "orders",
        "user",
        "--tolerancia",
        "0.05",
    ),
    "balance_ventana": (
        "informe",
        *ALTERNATIVA,
        "--completo",
        "--metricas-pods",
        f"{EJ}/balance/antes.json",
        "--arista",
        "orders",
        "user",
    ),
    "error_archivo_ausente": ("informe", "--jaeger", "no-existe.json", "--front", "no-existe.log"),
    "completo_solo_jaeger": ("informe", "--jaeger", f"{EJ}/silencio/jaeger.json", "--completo"),
    "error_completo_sin_jaeger": ("informe", "--front", f"{EJ}/silencio/front.log", "--completo"),
    "duraciones_r3": (
        "informe",
        *ALTERNATIVA,
        "--completo",
        "--jaeger-silencio",
        f"{EJ}/alternativa/jaeger.json",
        "--duracion-meseta",
        "300",
        "--duracion-silencio",
        "120",
    ),
    "error_sin_fuentes": ("informe",),
    "error_ejemplo_con_archivos": ("informe", "--ejemplo", "silencio", "--jaeger", f"{EJ}/silencio/jaeger.json"),
    "error_ejemplo_con_guarda": ("informe", "--ejemplo", "alternativa", "--operacional", "keda"),
    "error_balance_sin_arista": ("informe", *ALTERNATIVA, "--completo", *BALANCE),
    "error_balance_par_ausente": (
        "informe",
        *ALTERNATIVA,
        "--completo",
        "--metricas-pods",
        f"{EJ}/balance/antes.json",
        "--arista",
        "orders",
        "payment",
    ),
    "error_json_invalido": ("informe", "--jaeger", f"{EJ}/silencio/front.log", "--front", f"{EJ}/silencio/front.log"),
    "visor_archivo_ausente": ("visor", "no-existe.json", "--salida", "no-existe.html"),
}


def _cli(args):
    result = subprocess.run(
        [sys.executable, "-m", "plataforma", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    return {"args": list(args), "codigo": result.returncode, "stdout": result.stdout, "stderr": result.stderr}


def linea_de_comandos():
    return {name: _cli(args) for name, args in INVOCACIONES.items()}


def _filas_jsonl(path, key):
    opener = gzip.open if path.suffix == ".gz" else open
    filas = {}
    with opener(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                fila = json.loads(line)
                filas.setdefault(key(fila), []).append(fila)
    return filas


def _tramo(filas, nombre):
    return payload_de_filas([fila for fila in filas if fila["tramo"] == nombre])


def cobertura_sock_shop():
    """The nine Sock Shop coverage cells, on the path that backs the published table."""
    celdas = json.loads((SOLUCION / "coberturaR1R4.json").read_text(encoding="utf-8"))["celdas"]
    filas = _filas_jsonl(SOLUCION / "coberturaSpans.jsonl", lambda f: (f["condicion"], f["usuarios"]))
    out = {}
    for celda in celdas:
        cell = filas.get((celda["condicion"], celda["usuarios"]), [])
        meseta = edges_from_jaeger(_tramo(cell, "meseta"))
        silencio = edges_from_jaeger(_tramo(cell, "silencio"))
        grafo = grafo_java(meseta, [])
        tasas = tasas_silencio(grafo["aristas"], silencio, celda["duracion_meseta_s"], celda["duracion_silencio_s"])
        out[f"{celda['condicion']}/{celda['usuarios']}"] = {
            "meseta": meseta,
            "silencio": silencio,
            "grafo_completo": grafo["completo"],
            "silencio_por_arista": tasas,
            "recomendacion": informar(
                {"aristas": grafo["aristas"], "completo": bool(celda["censo"]), "silencio_por_arista": tasas}
            ),
        }
    return out


def online_boutique():
    """The six Online Boutique cells, through informe_de_fuentes as in the capture."""
    celdas = json.loads((SOLUCION / "segundoSistema.json").read_text(encoding="utf-8"))["celdas"]
    filas = _filas_jsonl(SOLUCION / "segundoSistemaSpans.jsonl.gz", lambda f: (f["nivel"], f["repeticion"]))
    out = {}
    for celda in celdas:
        cell = filas.get((celda["nivel"], celda["repeticion"]), [])
        out[f"{celda['nivel']}/{celda['repeticion']}"] = informe_de_fuentes(
            _tramo(cell, "meseta"),
            "",
            None,
            None,
            None,
            completo=bool(celda["completitud"]["completo"]),
            jaeger_silencio=_tramo(cell, "silencio"),
            duracion_meseta_s=celda["duracion_meseta_s"],
            duracion_silencio_s=celda["duracion_silencio_s"],
        )
    return out


def censo_sock_shop():
    """The census graphs as recorded, Jaeger rows alone and with the front-end rows."""
    puntos = json.loads((SOLUCION / "aristasCenso.json").read_text(encoding="utf-8"))["puntos"]
    out = {}
    for punto in puntos:
        grafo = punto["grafo"]
        jaeger = [{**row, "origen": "jaeger"} for row in grafo["aristas"]]
        front = [{**row, "origen": "registro-front"} for row in grafo.get("front") or []]
        out[str(punto["usuarios"])] = {
            "jaeger": informar({"aristas": jaeger, "completo": bool(grafo.get("completo"))}),
            "jaeger_y_front": informar({"aristas": jaeger + front, "completo": bool(grafo.get("completo"))}),
        }
    return out


def verificacion_r3():
    """The two R3 verification cells (polling and notification), rebuilt from raw rows."""
    celdas = json.loads((SOLUCION / "verificacionR3.json").read_text(encoding="utf-8"))["celdas"]
    filas = _filas_jsonl(SOLUCION / "verificacionR3Spans.jsonl", lambda f: f["modo"])
    out = {}
    for celda in celdas:
        cell = filas.get(celda["modo"], [])
        out[celda["modo"]] = informe_de_fuentes(
            _tramo(cell, "meseta"),
            "",
            None,
            None,
            None,
            completo=bool(celda["completo"]),
            jaeger_silencio=_tramo(cell, "silencio"),
            duracion_meseta_s=celda["duracion_meseta_s"],
            duracion_silencio_s=celda["duracion_silencio_s"],
        )
    return out


GRUPOS = {
    "linea_de_comandos": linea_de_comandos,
    "cobertura_sock_shop": cobertura_sock_shop,
    "online_boutique": online_boutique,
    "censo_sock_shop": censo_sock_shop,
    "verificacion_r3": verificacion_r3,
}


def _texto(value):
    return json.dumps(value, indent=1, ensure_ascii=False) + "\n"


def actualizar():
    INSTANTANEAS.mkdir(exist_ok=True)
    for name, build in GRUPOS.items():
        (INSTANTANEAS / f"{name}.json").write_text(_texto(build()), encoding="utf-8")
        print(f"escrita {name}.json")


class InstantaneasTests(unittest.TestCase):
    maxDiff = None

    def _check(self, name):
        stored = json.loads((INSTANTANEAS / f"{name}.json").read_text(encoding="utf-8"))
        current = json.loads(_texto(GRUPOS[name]()))
        if isinstance(stored, dict):
            self.assertEqual(sorted(stored), sorted(current), name)
            for key in stored:
                with self.subTest(grupo=name, caso=key):
                    self.assertEqual(stored[key], current[key])
        # Same content in the same order, byte for byte.
        self.assertEqual(
            (INSTANTANEAS / f"{name}.json").read_text(encoding="utf-8"), _texto(current), f"{name}: orden o formato"
        )

    def test_linea_de_comandos(self):
        self._check("linea_de_comandos")

    def test_cobertura_sock_shop(self):
        self._check("cobertura_sock_shop")

    def test_online_boutique(self):
        self._check("online_boutique")

    def test_censo_sock_shop(self):
        self._check("censo_sock_shop")

    def test_verificacion_r3(self):
        self._check("verificacion_r3")


if __name__ == "__main__":
    if "--actualizar" in sys.argv[1:]:
        actualizar()
    else:
        unittest.main()
