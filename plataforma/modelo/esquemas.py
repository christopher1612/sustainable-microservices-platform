"""JSON Schema 2020-12 publicado de cada documento y de cada registro de tabla.

Los esquemas se generan desde las clases de datos (``tipos.esquema``) y se versionan en
``plataforma/modelo/esquemas/``; ``test_esquemas`` falla si un archivo no coincide con su clase.

    python3 -m plataforma.modelo.esquemas --escribir     # regenera los archivos
    python3 -m plataforma.modelo.esquemas --comprobar    # 1 si alguno difiere
"""

import argparse
import sys
from pathlib import Path

from . import catalogo, comparacion, declaraciones, informe, observacion
from .archivos import texto_json
from .tipos import esquema

DIRECTORIO = Path(__file__).resolve().parent / "esquemas"

COMPROBACIONES_EN_CODIGO = {
    "observacion": (
        "Además, en código: fin_us > inicio_us y ventanas sin solape; identificadores únicos de ventana y "
        "de fuente; toda referencia a una ventana existe; con «heredado», estructura plana. Al leer las "
        "tablas: huella SHA-256 y número de registros; identidad (traza, span, tipo) única; cada span en la "
        "ventana que contiene su inicio; con estructura «arbol», al menos un span server. Una fuente "
        "truncada deja la observación no evaluable."
    ),
    "informe": (
        "Además, en código: con evaluable falso no hay resultados; con verdadero, calidad, operaciones, "
        "aristas, linea_base y resultados son obligatorios; no_emitida lleva un término falso con margen "
        "negativo, abstenida un requisito y bloqueada su guarda; identificadores de resultado únicos."
    ),
    "catalogo": (
        "Además, al cargar: G1a (ningún predicado de regla usa magnitudes de CPU, energía, memoria, "
        "contadores, carbono, latencia ni red del pod), ninguna regla de clase cambio_de_estilo, cada "
        "parámetro, guarda, regla y argumento referido existe, y el valor inscrito está en su rejilla."
    ),
    "comparacion": (
        "Además, en código: no comparables implica sin postcondiciones, sin lazo, sin efecto ni veredictos y "
        "con motivos; en una comparable, ninguna ventana en los dos lados (un mismo identificador en dos observaciones solo se "
        "admite con los intervalos de ambos lados, que no se solapan); una postcondición concuerda con sus "
        "términos; sin bloques pareados no hay veredicto corroborado, contrario ni no detectado; "
        "no_atribuible y solo él nombra lo que lo impide."
    ),
    "declaraciones": (
        "Además, al leerlo (recoleccion/declaraciones.py): las muestras de cuerpos de las proyecciones existen "
        "junto al archivo y coinciden con su sha256; los alias y los servicios gRPC se aplican antes de "
        "resolver destinos; una huella declarada canónica sustituye a la de los bytes en los spans cliente "
        "hacia ese proveedor o punto de acceso."
    ),
}

# nombre de archivo -> (clase, $id, título, comentario)
ESQUEMAS = {
    "observacion": (
        observacion.Observacion,
        "urn:plataforma:observacion:1.0.0",
        "plataforma/observacion 1.2.0",
        COMPROBACIONES_EN_CODIGO["observacion"],
    ),
    "span": (observacion.Span, "urn:plataforma:observacion:span:1.0.0", "Registro de spans.jsonl.gz", None),
    "metrica": (
        observacion.MetricaServicio,
        "urn:plataforma:observacion:metrica:1.0.0",
        "Registro de metricas.jsonl",
        None,
    ),
    "energia": (
        observacion.RegistroEnergia,
        "urn:plataforma:observacion:energia:1.0.0",
        "Registro de energia.jsonl",
        None,
    ),
    "informe": (informe.Informe, "urn:plataforma:informe:1.1.0", "plataforma/informe 1.1.0", COMPROBACIONES_EN_CODIGO["informe"]),
    "catalogo": (
        catalogo.DocumentoCatalogo,
        "urn:plataforma:catalogo:1.0.0",
        "plataforma/catalogo 1.0.0",
        COMPROBACIONES_EN_CODIGO["catalogo"],
    ),
    "comparacion": (
        comparacion.Comparacion,
        "urn:plataforma:comparacion:1.1.0",
        "plataforma/comparacion 1.1.0",
        COMPROBACIONES_EN_CODIGO["comparacion"],
    ),
    "declaraciones": (
        declaraciones.DeclaracionesSistema,
        "urn:plataforma:declaraciones:1.1.0",
        "plataforma/declaraciones 1.1.0",
        COMPROBACIONES_EN_CODIGO["declaraciones"],
    ),
}


def generar(nombre):
    clase, identificador, titulo, comentario = ESQUEMAS[nombre]
    return esquema(clase, identificador, titulo, comentario)


def ruta(nombre):
    return DIRECTORIO / f"{nombre}.schema.json"


def diferencias():
    """Nombres de los esquemas cuyo archivo publicado no coincide con el generado."""
    return [nombre for nombre in ESQUEMAS if not ruta(nombre).is_file() or ruta(nombre).read_text(encoding="utf-8") != texto_json(generar(nombre))]


def escribir():
    DIRECTORIO.mkdir(exist_ok=True)
    for nombre in ESQUEMAS:
        ruta(nombre).write_text(texto_json(generar(nombre)), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--escribir", action="store_true")
    modo.add_argument("--comprobar", action="store_true")
    args = parser.parse_args(argv)
    if args.escribir:
        escribir()
        return 0
    distintos = diferencias()
    for nombre in distintos:
        print(f"difiere: {ruta(nombre)}")
    return 1 if distintos else 0


if __name__ == "__main__":
    sys.exit(main())
