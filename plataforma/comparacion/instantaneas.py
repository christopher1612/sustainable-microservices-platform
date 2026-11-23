#!/usr/bin/env python3
"""Instantáneas de la comparación y de la sensibilidad sobre los datos del repositorio.

- ``lazo-r2-campana3`` y ``lazo-r2-campana2``: el lazo cerrado real de R2 en Sock Shop
  (``comparacion.casos``) con el registro de cada campaña, el estimador inscrito y los controles
  declarados;
- ``lazo-r2-sin-registro``: la misma pareja de observaciones sin registro (sin datos de efecto);
- ``sensibilidad-sock-shop-original-10``: las rejillas del catálogo sobre la observación de antes, con el
  par ``m_min × phi_rep``.

El documento JSON y su texto se comparan con ``plataforma/instantaneas/comparacion/``. El commit de la
plataforma no se registra, para que no cambien con cada commit.

    python3 plataforma/comparacion/instantaneas.py --check       # 0 si coinciden, 1 si difieren
    python3 plataforma/comparacion/instantaneas.py --actualizar  # reescribe las instantáneas

Un cambio en ellas debe ser deliberado y explicarse en el commit.
"""

import sys
import tempfile
from pathlib import Path

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo import archivos
    from ..modelo.tipos import a_json
    from ..operaciones.sensibilidad import recorrer, tabla
    from . import casos
    from .comparar import comparar
    from .texto import comparacion_legible
else:
    RAIZ_PAQUETE = Path(__file__).resolve().parents[2]
    if str(RAIZ_PAQUETE) not in sys.path:
        sys.path.insert(0, str(RAIZ_PAQUETE))
    from plataforma.catalogo import cargar_catalogo
    from plataforma.comparacion import casos
    from plataforma.comparacion.comparar import comparar
    from plataforma.comparacion.texto import comparacion_legible
    from plataforma.modelo import archivos
    from plataforma.modelo.tipos import a_json
    from plataforma.operaciones.sensibilidad import recorrer, tabla

DESTINO = Path(__file__).resolve().parents[1] / "instantaneas" / "comparacion"
USO = "uso: instantaneas.py --check | --actualizar"


def _comparacion(nombre, comparacion):
    return {f"{nombre}.json": archivos.texto_json(a_json(comparacion)), f"{nombre}.txt": comparacion_legible(comparacion)}


def generar(nombres=None):
    """{archivo: texto} de las instantáneas."""
    salida = {}
    quiere = lambda n: nombres is None or n in nombres  # noqa: E731
    for campana in ("campana3", "campana2"):
        nombre = f"lazo-r2-{campana}"
        if quiere(nombre):
            salida.update(_comparacion(nombre, casos.lazo_real(campana)))
    if quiere("lazo-r2-sin-registro") or quiere("sensibilidad-sock-shop-original-10"):
        with tempfile.TemporaryDirectory() as carpeta:
            leidas = casos.escribir(carpeta)
        catalogo = cargar_catalogo()
        if quiere("lazo-r2-sin-registro"):
            c = comparar(leidas["antes"], leidas["despues"], catalogo=catalogo, tratadas=[casos.TRATADA], declaraciones=casos.CONTROLES, commit=None)
            salida.update(_comparacion("lazo-r2-sin-registro", c))
        if quiere("sensibilidad-sock-shop-original-10"):
            r = recorrer(leidas["antes"], catalogo, pares=[("m_min", "phi_rep")])
            salida["sensibilidad-sock-shop-original-10.json"] = archivos.texto_json(r)
            salida["sensibilidad-sock-shop-original-10.txt"] = tabla(r)
    return salida


def diferencias(generadas):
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
