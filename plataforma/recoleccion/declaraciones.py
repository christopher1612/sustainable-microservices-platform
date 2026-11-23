"""Archivo de declaraciones de un sistema (``plataforma/declaraciones``), versionado junto al plan de campaña.

Reúne lo que la telemetría no dice y la observación necesita (01 §1.1, 05 §5.2–§5.3): la clasificación de
servicios, las plantillas de ruta, las rutas de salud y los métodos de lectura, la unidad funcional, la
política de muestreo, la unidad y la compresión de los tamaños por servicio emisor, los nombres con que
la telemetría llama a los servicios, y las declaraciones del protocolo (``sin_estado``, tolerancia de
obsolescencia, proyecciones, política operacional, ``alpha``, factor de emisión…) con la forma de 05
§5.3. Toda declaración lleva su origen y su evidencia; lo que no consta queda ausente y el motor se
abstiene con el requisito que falta.

Las muestras de cuerpos de las proyecciones se nombran relativas al archivo de declaraciones; la
recolección las copia junto a la observación y comprueba su huella. Las clases del archivo viven en
``modelo/declaraciones.py`` (con su esquema JSON publicado); aquí se leen y se aplican.
"""

from dataclasses import replace
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.declaraciones import (
        ESQUEMA,
        VERSION,
        DeclaracionesSistema,
        HuellaDeclarada,
        TamanosDeclarados,
        TrazadoDeclarado,
        UnidadFuncionalDeclarada,
    )
    from ..modelo.observacion import ProyeccionMuestra
    from ..modelo.tipos import ErrorDeValidacion, desde_json
    from ..modelo.version import admitir
else:
    from modelo import archivos
    from modelo.declaraciones import (
        ESQUEMA,
        VERSION,
        DeclaracionesSistema,
        HuellaDeclarada,
        TamanosDeclarados,
        TrazadoDeclarado,
        UnidadFuncionalDeclarada,
    )
    from modelo.observacion import ProyeccionMuestra
    from modelo.tipos import ErrorDeValidacion, desde_json
    from modelo.version import admitir

__all__ = [
    "ESQUEMA",
    "VERSION",
    "DeclaracionesSistema",
    "HuellaDeclarada",
    "TamanosDeclarados",
    "TrazadoDeclarado",
    "UnidadFuncionalDeclarada",
    "leer_declaraciones",
    "tamanos_por_servicio",
    "huellas_por_proveedor",
    "copiar_muestras",
]


def leer_declaraciones(ruta):
    """(DeclaracionesSistema, sha256) de un archivo de declaraciones; error con archivo y campo si no es válido."""
    ruta = Path(ruta)
    datos, sha = archivos.leer_json(ruta)
    tolerar, avisos = admitir(datos, ESQUEMA, VERSION, ruta)
    try:
        declaracion = desde_json(DeclaracionesSistema, datos, tolerar_desconocidos=tolerar, avisos=avisos)
    except ErrorDeValidacion as exc:
        raise exc.en(archivo=ruta) from None
    return declaracion, sha


def tamanos_por_servicio(declaracion):
    """{servicio: (unidad, comprimido)} de las declaraciones de tamaños."""
    salida = {}
    for entrada in declaracion.tamanos or []:
        for servicio in entrada.servicios:
            salida[servicio] = (entrada.unidad, entrada.comprimido)
    return salida


def huellas_por_proveedor(declaracion):
    """{(proveedor, punto de acceso o None): forma} de las huellas de respuesta declaradas."""
    return {(h.proveedor, h.punto_de_acceso): h.forma for h in declaracion.huellas_respuesta or []}


def copiar_muestras(declaracion, ruta_declaraciones, destino):
    """Copia las muestras de las proyecciones junto a la observación y comprueba su huella.

    Devuelve las ``Declaraciones`` con la muestra nombrada relativa al directorio de la observación.
    """
    declaraciones = declaracion.declaraciones
    if declaraciones is None or not declaraciones.proyecciones:
        return declaraciones
    origen = Path(ruta_declaraciones).resolve().parent
    destino = Path(destino)
    nuevas = []
    for i, proyeccion in enumerate(declaraciones.proyecciones):
        if not isinstance(proyeccion, ProyeccionMuestra):
            nuevas.append(proyeccion)
            continue
        fuente = origen / proyeccion.muestra
        try:
            datos = fuente.read_bytes()
        except FileNotFoundError:
            raise ErrorDeValidacion("no existe la muestra de cuerpos", f"declaraciones.proyecciones[{i}].muestra", ruta_declaraciones, categoria="formato") from None
        if archivos.sha256_de_bytes(datos) != proyeccion.sha256:
            raise ErrorDeValidacion(
                f"la muestra {proyeccion.muestra} no coincide con su sha256", f"declaraciones.proyecciones[{i}].sha256", ruta_declaraciones, categoria="huella"
            )
        relativa = Path("declaraciones") / Path(proyeccion.muestra).name
        (destino / relativa).parent.mkdir(parents=True, exist_ok=True)
        (destino / relativa).write_bytes(datos)
        nuevas.append(replace(proyeccion, muestra=relativa.as_posix()))
    return replace(declaraciones, proyecciones=nuevas)
