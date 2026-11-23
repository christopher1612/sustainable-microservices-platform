#!/usr/bin/env python3
"""Instantáneas de la recolección: del censo del *front-end* trazado al informe, y del registro del arnés a la observación.

- ``censo-frontend``: el volcado de Jaeger reconstruido del censo (``apoyo_pruebas.censo_reconstruido``,
  que reproduce exactamente el resumen versionado en ``datos/censo-frontend.json``) pasa por
  ``recolectar arnes`` con las declaraciones de Sock Shop y por ``diagnosticar``; se guardan el informe
  JSON y su texto.
- ``humo-bloque``: el recorte del registro real de la prueba de humo del arnés (cuatro ventanas, métricas,
  RAPL, conteo externo) pasa por ``recolectar arnes``; se guarda el documento de la observación.

Las entradas se copian a un directorio temporal para que las rutas relativas de las fuentes no dependan
de la máquina. El commit de la plataforma no se registra.

    python3 plataforma/recoleccion/instantaneas.py --check       # 0 si coinciden, 1 si difieren
    python3 plataforma/recoleccion/instantaneas.py --actualizar  # reescribe las instantáneas
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo import archivos
    from ..modelo.tipos import a_json
    from ..operaciones.diagnostico import diagnosticar
    from ..operaciones.texto import informe_legible
    from . import flujos
    from .apoyo_pruebas import censo_reconstruido
elif __package__:
    # Importado como paquete de primer nivel (pruebas con plataforma/ en sys.path): mismas clases que el motor.
    from catalogo import cargar_catalogo
    from modelo import archivos
    from modelo.tipos import a_json
    from operaciones.diagnostico import diagnosticar
    from operaciones.texto import informe_legible
    from . import flujos
    from .apoyo_pruebas import censo_reconstruido
else:
    RAIZ_PAQUETE = Path(__file__).resolve().parents[2]
    if str(RAIZ_PAQUETE) not in sys.path:
        sys.path.insert(0, str(RAIZ_PAQUETE))
    from plataforma.catalogo import cargar_catalogo
    from plataforma.modelo import archivos
    from plataforma.modelo.tipos import a_json
    from plataforma.operaciones.diagnostico import diagnosticar
    from plataforma.operaciones.texto import informe_legible
    from plataforma.recoleccion import flujos
    from plataforma.recoleccion.apoyo_pruebas import censo_reconstruido

AQUI = Path(__file__).resolve().parent
DATOS = AQUI / "datos"
DECLARACIONES = AQUI.parent / "entorno" / "campana" / "declaraciones"
DESTINO = AQUI.parent / "instantaneas" / "recoleccion"
USO = "uso: instantaneas.py --check | --actualizar"


def observacion_censo(carpeta, limite=5000):
    """(ObservacionLeida, avisos, directorio) del censo del front-end reconstruido, escrita en ``carpeta``."""
    carpeta = Path(carpeta)
    entrada = carpeta / "entrada"
    entrada.mkdir(parents=True, exist_ok=True)
    shutil.copy(DATOS / "censo-frontend.json", entrada / "censo-frontend.json")
    resumen = json.loads((DATOS / "censo-frontend.json").read_text(encoding="utf-8"))
    (entrada / "censo-jaeger.json").write_text(json.dumps(censo_reconstruido(resumen), separators=(",", ":")), encoding="utf-8")
    destino = carpeta / "censo"
    leida, avisos = flujos.desde_arnes(
        destino, DECLARACIONES / "sock-shop.json", entrada / "censo-frontend.json", censo="censo", trazas_censo=entrada / "censo-jaeger.json", limite=limite, solo_censo=True
    )
    return leida, avisos, destino


def observacion_humo(carpeta):
    """(ObservacionLeida, avisos, directorio) del recorte del registro de humo, con todas sus ventanas."""
    carpeta = Path(carpeta)
    entrada = carpeta / "entrada"
    entrada.mkdir(parents=True, exist_ok=True)
    for nombre in ("humo-bloque-recorte.json", "precondiciones-humo.json"):
        shutil.copy(DATOS / nombre, entrada / nombre)
    destino = carpeta / "humo"
    leida, avisos = flujos.desde_arnes(
        destino, DECLARACIONES / "sock-shop.json", entrada / "humo-bloque-recorte.json", incluir_invalidas=True, reposo=True, ruta_precondiciones=entrada / "precondiciones-humo.json"
    )
    return leida, avisos, destino


def generar():
    """{archivo: texto} de las instantáneas."""
    catalogo = cargar_catalogo()
    salida = {}
    with tempfile.TemporaryDirectory() as carpeta:
        leida, _, destino = observacion_censo(carpeta)
        informe = diagnosticar(leida, catalogo, commit=None, base=destino)
        salida["censo-frontend.informe.json"] = archivos.texto_json(a_json(informe))
        salida["censo-frontend.txt"] = informe_legible(informe)
        leida, _, destino = observacion_humo(carpeta)
        salida["humo-bloque.observacion.json"] = (destino / "observacion.json").read_text(encoding="utf-8")
    return salida


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in (["--check"], ["--actualizar"]):
        print(USO, file=sys.stderr)
        return 2
    generadas = generar()
    if argv == ["--actualizar"]:
        DESTINO.mkdir(parents=True, exist_ok=True)
        for nombre, texto in generadas.items():
            (DESTINO / nombre).write_text(texto, encoding="utf-8")
        print(f"{len(generadas)} instantáneas escritas en {DESTINO}")
        return 0
    distintas = [n for n, t in generadas.items() if not (DESTINO / n).is_file() or (DESTINO / n).read_text(encoding="utf-8") != t]
    for nombre in distintas:
        print(f"difiere: {nombre}")
    print("instantáneas de la recolección: " + ("todas coinciden" if not distintas else f"{len(distintas)} difieren"))
    return 1 if distintas else 0


if __name__ == "__main__":
    sys.exit(main())
