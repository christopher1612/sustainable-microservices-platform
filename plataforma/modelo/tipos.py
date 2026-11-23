"""Clases de datos validadas en tiempo de ejecución y su JSON Schema, de una sola descripción.

Una clase de datos describe un objeto JSON: la anotación de cada campo dice su tipo y
``campo()`` añade lo que la anotación no dice (si puede omitirse, si admite null). Las
restricciones que no son tipos (mínimo, patrón, longitud) van como ``Annotated``.

- ``desde_json`` construye y valida; un error nombra el campo con su ruta (``spans[3].estado``);
- ``a_json`` escribe la forma canónica: campos en el orden de la clase, opcionales ausentes
  omitidos, claves de los mapas ordenadas;
- ``esquema`` genera el JSON Schema 2020-12 de la misma descripción. Las comprobaciones que el
  esquema no puede expresar (ventanas sin solape, referencias entre campos) viven en el método
  ``validar`` de cada clase y se listan en ``$comment``.

Solo biblioteca estándar. Un campo obligatorio puede valer null si su anotación incluye None:
null significa «no registrado», nunca cero ni «no».
"""

import dataclasses
import functools
import math
import re
import sys
import types
import typing
from dataclasses import MISSING, fields, is_dataclass
from typing import Annotated, Any, Literal, Union, get_args, get_origin

JSON_SCHEMA = "https://json-schema.org/draft/2020-12/schema"


class ErrorDeValidacion(ValueError):
    """Un documento que no es lo que dice ser.

    Nombra el campo (ruta dentro del documento) y, cuando se conoce, el archivo y la línea.
    ``categoria`` clasifica el error para traducirlo a un código de salida:

    - ``formato``: no es JSON, no es un objeto o no es el documento esperado;
    - ``version``: versión MAYOR desconocida;
    - ``dato``: campo ausente, de otro tipo o fuera de dominio;
    - ``identidad``: dos registros con la misma identidad y contenido distinto;
    - ``huella``: un archivo referenciado no coincide con su SHA-256.
    """

    def __init__(self, mensaje, campo="", archivo=None, linea=None, categoria="dato"):
        self.mensaje = mensaje
        self.campo = campo
        self.archivo = None if archivo is None else str(archivo)
        self.linea = linea
        self.categoria = categoria
        super().__init__(self.texto())

    def texto(self):
        lugar = self.archivo or ""
        if self.linea is not None:
            lugar = f"{lugar}:{self.linea}" if lugar else f"línea {self.linea}"
        return ": ".join(parte for parte in (lugar, self.campo, self.mensaje) if parte)

    def en(self, archivo=None, linea=None, prefijo=""):
        """El mismo error situado en un archivo, una línea o bajo un campo padre."""
        campo = _unir(prefijo, self.campo) if prefijo else self.campo
        return ErrorDeValidacion(
            self.mensaje,
            campo,
            archivo if archivo is not None else self.archivo,
            linea if linea is not None else self.linea,
            self.categoria,
        )


# ---------------------------------------------------------------- restricciones


@dataclasses.dataclass(frozen=True)
class Minimo:
    valor: int


@dataclasses.dataclass(frozen=True)
class Patron:
    expresion: str
    descripcion: str


@dataclasses.dataclass(frozen=True)
class Longitud:
    minima: int
    maxima: int | None = None


RACIONAL = r"^-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?$"
VALOR_EXACTO = r"^(-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?|\+inf)$"

NoNegativo = Annotated[int, Minimo(0)]
Positivo = Annotated[int, Minimo(1)]
Nombre = Annotated[str, Patron(r"\S", "cadena no vacía")]
Sha256 = Annotated[str, Patron(r"^[0-9a-f]{64}$", "64 cifras hexadecimales en minúscula")]
Semver = Annotated[
    str, Patron(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$", "versión MAYOR.MENOR.PARCHE")
]
# Valor racional exacto como cadena: "17/33", "30", "-1/2". Nunca coma flotante.
Racional = Annotated[str, Patron(RACIONAL, "racional exacto como «p/q» o entero")]
# Racional exacto o «+inf» (q̂ con la meseta vacía, 01 §1.4.5).
ValorExacto = Annotated[str, Patron(VALOR_EXACTO, "racional exacto, entero o «+inf»")]
ReglaId = Annotated[str, Patron(r"^R[1-9][0-9]*$", "identificador de regla «Rn»")]
# Cualquier valor JSON (objeto, lista, cadena, número, booleano o null).
Json = Any


def campo(*, opcional=False, nulo=False, descripcion=None):
    """Metadatos de un campo.

    opcional: la clave puede omitirse (se lee como None y no se escribe).
    nulo: para un opcional, si además admite null explícito. Un campo obligatorio admite
    null si y solo si su anotación incluye None.
    """
    metadata = {"opcional": opcional, "nulo": nulo}
    if descripcion:
        metadata["descripcion"] = descripcion
    return dataclasses.field(default=None if opcional else MISSING, metadata=metadata)


def registro(cls):
    """Clase de datos inmutable de solo palabras clave: así los opcionales pueden ir en cualquier orden."""
    return dataclasses.dataclass(frozen=True, kw_only=True)(cls)


# ---------------------------------------------------------------- lectura


def desde_json(tipo, valor, campo="", tolerar_desconocidos=False, avisos=None):
    """Construye y valida ``tipo`` desde un valor JSON ya decodificado.

    Con tolerar_desconocidos (documento de una versión MENOR posterior) los campos que la
    clase no conoce se ignoran y se anota un aviso en ``avisos``; sin ella, son un error.
    """
    contexto = _Contexto(tolerar_desconocidos)
    resultado = _convertir(tipo, valor, campo, contexto)
    if avisos is not None:
        avisos.extend(contexto.avisos)
    return resultado


class _Contexto:
    def __init__(self, tolerar):
        self.tolerar = tolerar
        self.avisos = []


def _unir(ruta, nombre):
    if isinstance(nombre, int):
        return f"{ruta}[{nombre}]"
    return f"{ruta}.{nombre}" if ruta else str(nombre)


def _error(mensaje, ruta):
    return ErrorDeValidacion(mensaje, ruta)


def _convertir(tipo, valor, ruta, contexto):
    restricciones = ()
    if get_origin(tipo) is Annotated:
        tipo, *restricciones = get_args(tipo)
    resultado = _convertir_base(tipo, valor, ruta, contexto)
    for restriccion in restricciones:
        _aplicar(restriccion, resultado, ruta)
    return resultado


def _convertir_base(tipo, valor, ruta, contexto):
    origen = get_origin(tipo)
    if tipo is Any:
        _comprobar_json(valor, ruta)
        return valor
    if origen in (Union, types.UnionType):
        return _convertir_union(get_args(tipo), valor, ruta, contexto)
    if tipo is type(None):
        if valor is not None:
            raise _error(f"debe ser null, no {valor!r}", ruta)
        return None
    if valor is None:
        raise _error("no puede ser null", ruta)
    if origen is Literal:
        opciones = get_args(tipo)
        if not any(valor == opcion and type(valor) is type(opcion) for opcion in opciones):
            raise _error(f"debe ser uno de {', '.join(map(repr, opciones))}, no {valor!r}", ruta)
        return valor
    if tipo is bool:
        if not isinstance(valor, bool):
            raise _error(f"debe ser verdadero o falso (true/false), no {valor!r}", ruta)
        return valor
    if tipo is int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise _error(f"debe ser un entero, no {valor!r}", ruta)
        return valor
    if tipo is float:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise _error(f"debe ser un número, no {valor!r}", ruta)
        if isinstance(valor, float) and not math.isfinite(valor):
            raise _error(f"debe ser un número finito, no {valor!r}", ruta)
        return valor
    if tipo is str:
        if not isinstance(valor, str):
            raise _error(f"debe ser una cadena, no {valor!r}", ruta)
        return valor
    if origen is list:
        if not isinstance(valor, list):
            raise _error(f"debe ser una lista, no {_tipo_json(valor)}", ruta)
        (elemento,) = get_args(tipo)
        return [_convertir(elemento, item, _unir(ruta, i), contexto) for i, item in enumerate(valor)]
    if origen is dict:
        if not isinstance(valor, dict):
            raise _error(f"debe ser un objeto, no {_tipo_json(valor)}", ruta)
        _, elemento = get_args(tipo)
        return {clave: _convertir(elemento, item, _unir(ruta, clave), contexto) for clave, item in valor.items()}
    if is_dataclass(tipo):
        return _construir(tipo, valor, ruta, contexto)
    raise TypeError(f"tipo no admitido en el modelo: {tipo!r}")


def _convertir_union(opciones, valor, ruta, contexto):
    if valor is None and type(None) in opciones:
        return None
    no_nulas = [opcion for opcion in opciones if opcion is not type(None)]
    if len(no_nulas) == 1:
        return _convertir(no_nulas[0], valor, ruta, contexto)
    fallos = []
    for opcion in no_nulas:
        parcial = _Contexto(contexto.tolerar)
        try:
            resultado = _convertir(opcion, valor, ruta, parcial)
        except ErrorDeValidacion as exc:
            fallos.append(exc.texto())
            continue
        contexto.avisos.extend(parcial.avisos)
        return resultado
    raise _error("no coincide con ninguna forma admitida (" + "; ".join(fallos) + ")", ruta)


def _construir(cls, valor, ruta, contexto):
    if not isinstance(valor, dict):
        raise _error(f"debe ser un objeto, no {_tipo_json(valor)}", ruta)
    anotaciones = _anotaciones(cls)
    desconocidos = [clave for clave in valor if clave not in anotaciones]
    if desconocidos:
        if not contexto.tolerar:
            raise _error("campo desconocido", _unir(ruta, desconocidos[0]))
        nombres = ", ".join(sorted(desconocidos))
        contexto.avisos.append(f"{ruta or 'documento'}: campos desconocidos ignorados: {nombres}")
    datos = {}
    for f in fields(cls):
        sub = _unir(ruta, f.name)
        if f.name not in valor:
            if f.metadata.get("opcional"):
                datos[f.name] = None
                continue
            raise _error("campo obligatorio ausente", sub)
        item = valor[f.name]
        if item is None and f.metadata.get("opcional") and not f.metadata.get("nulo"):
            raise _error("no puede ser null: si no se conoce, se omite", sub)
        datos[f.name] = _convertir(anotaciones[f.name], item, sub, contexto)
    objeto = cls(**datos)
    validar = getattr(objeto, "validar", None)
    if validar is not None:
        validar(ruta)
    return objeto


def _aplicar(restriccion, valor, ruta):
    if valor is None:
        return
    if isinstance(restriccion, Minimo):
        if valor < restriccion.valor:
            raise _error(f"debe ser mayor o igual que {restriccion.valor}, no {valor!r}", ruta)
    elif isinstance(restriccion, Patron):
        if not re.search(_python(restriccion.expresion), valor):
            raise _error(f"debe ser {restriccion.descripcion}, no {valor!r}", ruta)
    elif isinstance(restriccion, Longitud):
        if len(valor) < restriccion.minima or (restriccion.maxima is not None and len(valor) > restriccion.maxima):
            esperado = (
                f"exactamente {restriccion.minima}"
                if restriccion.maxima == restriccion.minima
                else f"al menos {restriccion.minima}"
            )
            raise _error(f"debe tener {esperado} elementos, no {len(valor)}", ruta)


def _python(expresion):
    """La expresión con la semántica de ECMA-262 que usa JSON Schema: «$» no admite un salto final."""
    return expresion[:-1] + r"\Z" if expresion.endswith("$") else expresion


def _comprobar_json(valor, ruta):
    if valor is None or isinstance(valor, (bool, int, str)):
        return
    if isinstance(valor, float):
        if not math.isfinite(valor):
            raise _error(f"debe ser un número finito, no {valor!r}", ruta)
        return
    if isinstance(valor, list):
        for i, item in enumerate(valor):
            _comprobar_json(item, _unir(ruta, i))
        return
    if isinstance(valor, dict):
        for clave, item in valor.items():
            if not isinstance(clave, str):
                raise _error(f"clave no textual {clave!r}", ruta)
            _comprobar_json(item, _unir(ruta, clave))
        return
    raise _error(f"no es un valor JSON: {valor!r}", ruta)


def _tipo_json(valor):
    return {dict: "un objeto", list: "una lista", str: "una cadena", bool: "un booleano"}.get(
        type(valor), "null" if valor is None else "un número"
    )


@functools.cache
def _anotaciones(cls):
    modulo = sys.modules[cls.__module__]
    return typing.get_type_hints(cls, globalns=vars(modulo), include_extras=True)


# ---------------------------------------------------------------- escritura


def a_json(objeto):
    """Forma canónica: campos en el orden de la clase, opcionales ausentes omitidos, mapas ordenados."""
    if is_dataclass(objeto):
        salida = {}
        for f in fields(objeto):
            valor = getattr(objeto, f.name)
            if valor is None and f.metadata.get("opcional"):
                continue
            salida[f.name] = a_json(valor)
        return salida
    if isinstance(objeto, (list, tuple)):
        return [a_json(item) for item in objeto]
    if isinstance(objeto, dict):
        return {clave: a_json(objeto[clave]) for clave in sorted(objeto)}
    return objeto


# ---------------------------------------------------------------- esquema


def esquema(cls, identificador, titulo, comentario=None):
    """JSON Schema 2020-12 de una clase de datos, con cada clase anidada en $defs."""
    definiciones = {}
    raiz = _esquema_de(cls, definiciones)
    documento = {"$schema": JSON_SCHEMA, "$id": identificador, "title": titulo}
    if comentario:
        documento["$comment"] = comentario
    documento.update(raiz)
    documento["$defs"] = {nombre: definiciones[nombre] for nombre in sorted(definiciones)}
    return documento


def _esquema_de(tipo, definiciones):
    restricciones = ()
    if get_origin(tipo) is Annotated:
        tipo, *restricciones = get_args(tipo)
    salida = _esquema_base(tipo, definiciones)
    for restriccion in restricciones:
        if isinstance(restriccion, Minimo):
            salida["minimum"] = restriccion.valor
        elif isinstance(restriccion, Patron):
            salida["pattern"] = restriccion.expresion
        elif isinstance(restriccion, Longitud):
            salida["minItems"] = restriccion.minima
            if restriccion.maxima is not None:
                salida["maxItems"] = restriccion.maxima
    return salida


def _esquema_base(tipo, definiciones):
    origen = get_origin(tipo)
    if tipo is Any:
        return {}
    if origen in (Union, types.UnionType):
        opciones = get_args(tipo)
        return {"anyOf": [_esquema_de(opcion, definiciones) for opcion in opciones]}
    if tipo is type(None):
        return {"type": "null"}
    if origen is Literal:
        valores = list(get_args(tipo))
        return {"const": valores[0]} if len(valores) == 1 else {"enum": valores}
    simples = {bool: "boolean", int: "integer", float: "number", str: "string"}
    if tipo in simples:
        return {"type": simples[tipo]}
    if origen is list:
        (elemento,) = get_args(tipo)
        return {"type": "array", "items": _esquema_de(elemento, definiciones)}
    if origen is dict:
        _, elemento = get_args(tipo)
        return {"type": "object", "additionalProperties": _esquema_de(elemento, definiciones)}
    if is_dataclass(tipo):
        nombre = tipo.__name__
        if nombre not in definiciones:
            definiciones[nombre] = {}  # marca: en construcción (tipos recursivos)
            definiciones[nombre] = _esquema_clase(tipo, definiciones)
        return {"$ref": f"#/$defs/{nombre}"}
    raise TypeError(f"tipo no admitido en el modelo: {tipo!r}")


def _esquema_clase(cls, definiciones):
    anotaciones = _anotaciones(cls)
    propiedades = {}
    obligatorios = []
    for f in fields(cls):
        tipo = anotaciones[f.name]
        opcional = f.metadata.get("opcional")
        if opcional and not f.metadata.get("nulo"):
            tipo = _sin_none(tipo)
        propiedad = _esquema_de(tipo, definiciones)
        if f.metadata.get("descripcion"):
            propiedad = {"description": f.metadata["descripcion"], **propiedad}
        propiedades[f.name] = propiedad
        if not opcional:
            obligatorios.append(f.name)
    salida = {"type": "object"}
    documentacion = (cls.__doc__ or "").strip().split("\n\n")[0]
    if documentacion and not documentacion.startswith(cls.__name__ + "("):
        salida["description"] = " ".join(documentacion.split())
    salida["properties"] = propiedades
    if obligatorios:
        salida["required"] = obligatorios
    salida["additionalProperties"] = False
    return salida


def _sin_none(tipo):
    if get_origin(tipo) in (Union, types.UnionType):
        opciones = [opcion for opcion in get_args(tipo) if opcion is not type(None)]
        if len(opciones) == 1:
            return opciones[0]
        return Union[tuple(opciones)]
    return tipo
