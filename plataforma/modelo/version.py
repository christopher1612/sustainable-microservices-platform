"""Versionado de los documentos (05 §5.1).

Cada documento lleva ``esquema`` y ``version`` MAYOR.MENOR.PARCHE. Un lector:

- rechaza con error un MAYOR que no conoce (no se abstiene);
- lee un MENOR posterior ignorando los campos que no conoce, y lo advierte;
- lee un MENOR anterior o igual con validación estricta (el PARCHE no cambia datos).
"""

from .tipos import ErrorDeValidacion

ESQUEMAS = ("plataforma/observacion", "plataforma/informe", "plataforma/catalogo", "plataforma/comparacion")


def partes(version):
    """(MAYOR, MENOR, PARCHE) de una versión semántica, o None si no lo es."""
    if not isinstance(version, str):
        return None
    trozos = version.split(".")
    if len(trozos) != 3 or not all(t.isdigit() and (t == "0" or not t.startswith("0")) for t in trozos):
        return None
    return tuple(int(t) for t in trozos)


def admitir(documento, esquema, conocida, archivo=None):
    """Comprueba esquema y versión de un documento decodificado.

    Devuelve (tolerar_desconocidos, avisos). Lanza ErrorDeValidacion de categoría «formato» si
    el documento no es del esquema esperado y de categoría «version» si su MAYOR es desconocido.
    """
    if not isinstance(documento, dict):
        tipo = "una lista" if isinstance(documento, list) else "un valor suelto"
        raise ErrorDeValidacion(f"se espera un objeto {esquema}, no {tipo}", archivo=archivo, categoria="formato")
    declarado = documento.get("esquema")
    if declarado != esquema:
        if declarado is None:
            mensaje = f"falta el campo «esquema»: no se reconoce como {esquema}"
        else:
            mensaje = f"es un documento {declarado!r}, no {esquema}"
        raise ErrorDeValidacion(mensaje, "esquema", archivo, categoria="formato")
    version = documento.get("version")
    leida = partes(version)
    if leida is None:
        raise ErrorDeValidacion(
            f"debe ser una versión MAYOR.MENOR.PARCHE, no {version!r}", "version", archivo, categoria="formato"
        )
    propia = partes(conocida)
    if leida[0] != propia[0]:
        raise ErrorDeValidacion(
            f"versión MAYOR {leida[0]} desconocida: este lector conoce {esquema} {propia[0]}.x",
            "version",
            archivo,
            categoria="version",
        )
    if leida[1] > propia[1]:
        aviso = (
            f"{esquema} {version} es posterior a {conocida}: se leen los campos conocidos y se ignoran los demás"
        )
        return True, [aviso]
    return False, []
