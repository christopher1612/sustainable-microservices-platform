#!/usr/bin/env python3
"""Instantáneas del informe 1.0.0 del motor por operación sobre las observaciones de la relectura.

Para cada celda de Sock Shop (cobertura) y de Online Boutique (campaña de diagnóstico), la
observación del adaptador heredado con las declaraciones de la relectura (``operaciones.relectura``)
se escribe en un directorio temporal, se relee y se diagnostica; el informe JSON y su texto se
comparan con ``plataforma/instantaneas/diagnostico/``. El commit de la plataforma no se registra en
las instantáneas, para que no cambien con cada commit.

    python3 plataforma/operaciones/instantaneas.py --check       # 0 si coinciden, 1 si difieren
    python3 plataforma/operaciones/instantaneas.py --actualizar  # reescribe las instantáneas

Un cambio en ellas debe ser deliberado y explicarse en el commit.
"""

import sys
import tempfile
from pathlib import Path

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo import archivos
    from ..modelo.observacion import escribir_observacion
    from ..modelo.tipos import a_json
    from . import relectura
    from .diagnostico import diagnosticar
    from .texto import informe_legible
else:
    RAIZ_PAQUETE = Path(__file__).resolve().parents[2]
    if str(RAIZ_PAQUETE) not in sys.path:
        sys.path.insert(0, str(RAIZ_PAQUETE))
    from plataforma.catalogo import cargar_catalogo
    from plataforma.modelo import archivos
    from plataforma.modelo.observacion import escribir_observacion
    from plataforma.modelo.tipos import a_json
    from plataforma.operaciones import relectura
    from plataforma.operaciones.diagnostico import diagnosticar
    from plataforma.operaciones.texto import informe_legible

DESTINO = Path(__file__).resolve().parents[1] / "instantaneas" / "diagnostico"
USO = "uso: instantaneas.py --check | --actualizar"


def celdas():
    """[(nombre, Observacion, [Span])] de las quince celdas, en orden."""
    salida = []
    for clave, documento, spans in relectura.sock_shop():
        salida.append((f"sock-shop-{clave.replace('/', '-')}", documento, spans))
    for clave, documento, spans in relectura.online_boutique():
        salida.append((f"online-boutique-{clave.replace('/', '-')}", documento, spans))
    return salida


def generar(nombres=None):
    """{archivo: texto} de las instantáneas (informe JSON y texto) de cada celda."""
    catalogo = cargar_catalogo()
    salida = {}
    for nombre, documento, spans in celdas():
        if nombres is not None and nombre not in nombres:
            continue
        with tempfile.TemporaryDirectory() as carpeta:
            leida = escribir_observacion(carpeta, documento, spans)
        informe = diagnosticar(leida, catalogo, commit=None)
        salida[f"{nombre}.json"] = archivos.texto_json(a_json(informe))
        salida[f"{nombre}.txt"] = informe_legible(informe)
    return salida


def diferencias(generadas):
    """Archivos que difieren de los versionados (o faltan)."""
    distintos = []
    for archivo, texto in sorted(generadas.items()):
        ruta = DESTINO / archivo
        if not ruta.exists() or ruta.read_text(encoding="utf-8") != texto:
            distintos.append(archivo)
    return distintos


def main(argv):
    if argv not in (["--check"], ["--actualizar"]):
        print(USO, file=sys.stderr)
        return 2
    generadas = generar()
    if argv == ["--actualizar"]:
        DESTINO.mkdir(parents=True, exist_ok=True)
        for archivo, texto in generadas.items():
            (DESTINO / archivo).write_text(texto, encoding="utf-8")
        print(f"escritas {len(generadas)} instantáneas en {DESTINO}")
        return 0
    distintos = diferencias(generadas)
    sobrantes = sorted(p.name for p in DESTINO.glob("*") if p.name not in generadas) if DESTINO.exists() else []
    for archivo in distintos:
        print(f"DIFIERE {archivo}")
    for archivo in sobrantes:
        print(f"SOBRA {archivo}")
    if distintos or sobrantes:
        return 1
    print(f"{len(generadas)} instantáneas idénticas")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
