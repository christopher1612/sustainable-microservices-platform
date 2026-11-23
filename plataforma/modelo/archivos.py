"""Lectura y escritura deterministas: JSON canónico y JSON Lines comprimido con su huella.

La misma entrada produce los mismos bytes: claves en el orden del modelo, sangría fija,
UTF-8 sin escapar, salto de línea final; el gzip no guarda fecha ni nombre de archivo.
Toda tabla grande se referencia por su SHA-256, y al leerla se comprueba.
"""

import gzip
import hashlib
import io
import json
from pathlib import Path

from .tipos import ErrorDeValidacion


def texto_json(valor):
    """Texto canónico de un documento JSON (ya en forma canónica: ver tipos.a_json)."""
    return json.dumps(valor, indent=1, ensure_ascii=False, allow_nan=False) + "\n"


def linea_json(valor):
    return json.dumps(valor, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def sha256_de_bytes(datos):
    return hashlib.sha256(datos).hexdigest()


def sha256_de_archivo(ruta):
    digest = hashlib.sha256()
    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(1 << 20), b""):
            digest.update(bloque)
    return digest.hexdigest()


def escribir_json(ruta, valor):
    """Escribe el documento y devuelve su SHA-256."""
    datos = texto_json(valor).encode("utf-8")
    Path(ruta).write_bytes(datos)
    return sha256_de_bytes(datos)


def bytes_jsonl(registros, comprimir):
    texto = "".join(linea_json(registro) + "\n" for registro in registros).encode("utf-8")
    if not comprimir:
        return texto
    salida = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=salida, mtime=0, compresslevel=9) as gz:
        gz.write(texto)
    return salida.getvalue()


def escribir_jsonl(ruta, registros):
    """Escribe una tabla JSON Lines (comprimida si termina en .gz) y devuelve (sha256, registros)."""
    registros = list(registros)
    datos = bytes_jsonl(registros, str(ruta).endswith(".gz"))
    Path(ruta).write_bytes(datos)
    return sha256_de_bytes(datos), len(registros)


def leer_json(ruta):
    """Decodifica un documento JSON. Archivo ausente, texto no UTF-8 o JSON inválido: error de formato."""
    ruta = Path(ruta)
    try:
        datos = ruta.read_bytes()
    except FileNotFoundError:
        raise ErrorDeValidacion("no existe el archivo", archivo=ruta, categoria="formato") from None
    except IsADirectoryError:
        raise ErrorDeValidacion("es un directorio, no un archivo", archivo=ruta, categoria="formato") from None
    try:
        return json.loads(datos.decode("utf-8"), parse_constant=_constante_invalida), sha256_de_bytes(datos)
    except UnicodeDecodeError as exc:
        raise ErrorDeValidacion(f"no es texto UTF-8: {exc.reason}", archivo=ruta, categoria="formato") from None
    except json.JSONDecodeError as exc:
        raise ErrorDeValidacion(
            f"JSON inválido: {exc.msg} (columna {exc.colno})", archivo=ruta, linea=exc.lineno, categoria="formato"
        ) from None


def leer_jsonl(ruta, sha256=None):
    """Itera (número de línea, valor) de una tabla JSON Lines, comprobando antes su huella."""
    ruta = Path(ruta)
    try:
        datos = ruta.read_bytes()
    except FileNotFoundError:
        raise ErrorDeValidacion("no existe la tabla referenciada", archivo=ruta, categoria="formato") from None
    if sha256 is not None and sha256_de_bytes(datos) != sha256:
        raise ErrorDeValidacion(
            f"la huella SHA-256 no coincide con la referenciada ({sha256})", archivo=ruta, categoria="huella"
        )
    if ruta.suffix == ".gz":
        try:
            datos = gzip.decompress(datos)
        except (OSError, EOFError) as exc:
            raise ErrorDeValidacion(f"gzip inválido: {exc}", archivo=ruta, categoria="formato") from None
    try:
        texto = datos.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErrorDeValidacion(f"no es texto UTF-8: {exc.reason}", archivo=ruta, categoria="formato") from None
    for numero, linea in enumerate(texto.splitlines(), start=1):
        if not linea.strip():
            continue
        try:
            yield numero, json.loads(linea, parse_constant=_constante_invalida)
        except json.JSONDecodeError as exc:
            raise ErrorDeValidacion(
                f"JSON inválido: {exc.msg}", archivo=ruta, linea=numero, categoria="formato"
            ) from None


def _constante_invalida(nombre):
    raise json.JSONDecodeError(f"{nombre} no es un valor JSON", nombre, 0)
