"""Los esquemas publicados coinciden con las clases y aceptan y rechazan lo mismo que ellas.

Se comprueba con un validador mínimo del subconjunto de JSON Schema 2020-12 que el generador
emite; si el paquete jsonschema está instalado (dependencia solo de desarrollo), también con él.
"""

import copy
import json
import random
import re
import unittest

from . import esquemas
from .apoyo_pruebas import informe_minimo, observacion_minima, resultado, span
from .archivos import texto_json
from .comparacion import Comparacion
from .informe import Informe
from .observacion import Observacion, Span
from .test_comparacion import comparacion
from .tipos import ErrorDeValidacion, desde_json

try:  # pragma: no cover - depende del entorno de desarrollo
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None


class ErrorDeEsquema(Exception):
    pass


def validar(instancia, nodo, raiz):
    """Validador del subconjunto de JSON Schema que emite tipos.esquema."""
    if "$ref" in nodo:
        nombre = nodo["$ref"].removeprefix("#/$defs/")
        validar(instancia, raiz["$defs"][nombre], raiz)
    if "anyOf" in nodo:
        for opcion in nodo["anyOf"]:
            try:
                validar(instancia, opcion, raiz)
                break
            except ErrorDeEsquema:
                continue
        else:
            raise ErrorDeEsquema("anyOf")
    if "const" in nodo and not _igual(instancia, nodo["const"]):
        raise ErrorDeEsquema("const")
    if "enum" in nodo and not any(_igual(instancia, valor) for valor in nodo["enum"]):
        raise ErrorDeEsquema("enum")
    tipo = nodo.get("type")
    if tipo is not None and not _es_tipo(instancia, tipo):
        raise ErrorDeEsquema(f"type {tipo}")
    if isinstance(instancia, str) and "pattern" in nodo and not re.search(_ecma(nodo["pattern"]), instancia):
        raise ErrorDeEsquema("pattern")
    if _numero(instancia) and "minimum" in nodo and instancia < nodo["minimum"]:
        raise ErrorDeEsquema("minimum")
    if isinstance(instancia, list):
        if len(instancia) < nodo.get("minItems", 0) or len(instancia) > nodo.get("maxItems", len(instancia)):
            raise ErrorDeEsquema("items count")
        for item in instancia:
            if "items" in nodo:
                validar(item, nodo["items"], raiz)
    if isinstance(instancia, dict):
        for clave in nodo.get("required", ()):
            if clave not in instancia:
                raise ErrorDeEsquema(f"required {clave}")
        propiedades = nodo.get("properties", {})
        adicionales = nodo.get("additionalProperties", True)
        for clave, valor in instancia.items():
            if clave in propiedades:
                validar(valor, propiedades[clave], raiz)
            elif adicionales is False:
                raise ErrorDeEsquema(f"additional {clave}")
            elif isinstance(adicionales, dict):
                validar(valor, adicionales, raiz)


def _ecma(patron):
    return patron[:-1] + r"\Z" if patron.endswith("$") else patron


def _numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _igual(a, b):
    return a == b and type(a) is type(b)


def _es_tipo(valor, tipo):
    comprobaciones = {
        "string": lambda v: isinstance(v, str),
        "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
        "number": _numero,
        "boolean": lambda v: isinstance(v, bool),
        "null": lambda v: v is None,
        "object": lambda v: isinstance(v, dict),
        "array": lambda v: isinstance(v, list),
    }
    return comprobaciones[tipo](valor)


def acepta(nombre, instancia):
    raiz = esquemas.generar(nombre)
    try:
        validar(instancia, raiz, raiz)
    except ErrorDeEsquema:
        return False
    return True


# Errores de forma (no de coherencia entre campos): el esquema debe rechazarlos también.
DE_FORMA = (
    "campo obligatorio ausente",
    "campo desconocido",
    "debe ser un entero",
    "debe ser una cadena",
    "debe ser verdadero o falso",
    "debe ser una lista",
    "debe ser un objeto",
    "no puede ser null",
)


def _nodos(valor, ruta=()):
    yield ruta, valor
    if isinstance(valor, dict):
        for clave, item in valor.items():
            yield from _nodos(item, ruta + (clave,))
    elif isinstance(valor, list):
        for i, item in enumerate(valor):
            yield from _nodos(item, ruta + (i,))


def _mutar(documento, azar):
    copia = copy.deepcopy(documento)
    rutas = [ruta for ruta, _ in _nodos(copia) if ruta]
    ruta = azar.choice(rutas)
    padre = copia
    for paso in ruta[:-1]:
        padre = padre[paso]
    ultimo = ruta[-1]
    accion = azar.choice(("borrar", "tipo", "extra"))
    if accion == "borrar" and isinstance(padre, dict):
        del padre[ultimo]
    elif accion == "extra" and isinstance(padre[ultimo], dict):
        padre[ultimo]["campo_ajeno"] = 1
    else:
        actual = padre[ultimo]
        reemplazos = [v for v in ("texto", 7, True, None, [], {}) if type(v) is not type(actual)]
        padre[ultimo] = azar.choice(reemplazos)
    return copia


class PublicadosTests(unittest.TestCase):
    def test_cada_esquema_publicado_coincide_con_su_clase(self):
        self.assertEqual(esquemas.diferencias(), [], "regenerar con python3 -m plataforma.modelo.esquemas --escribir")

    def test_cada_esquema_declara_2020_12(self):
        for nombre in esquemas.ESQUEMAS:
            documento = json.loads(esquemas.ruta(nombre).read_text(encoding="utf-8"))
            self.assertEqual(documento["$schema"], "https://json-schema.org/draft/2020-12/schema")
            self.assertEqual(texto_json(documento), esquemas.ruta(nombre).read_text(encoding="utf-8"))


class AcuerdoTests(unittest.TestCase):
    CASOS = (
        ("observacion", Observacion, observacion_minima),
        ("span", Span, lambda: span(http={"metodo": "GET", "url": None, "ruta": "/x", "ruta_plantilla": None}, atributos={"a": 1})),
        ("informe", Informe, lambda: informe_minimo() | {"resultados": [resultado()]}),
        ("comparacion", Comparacion, comparacion),
    )

    def _clase_acepta(self, clase, instancia):
        try:
            desde_json(clase, instancia)
        except ErrorDeValidacion as exc:
            return False, exc.mensaje
        return True, None

    def test_los_documentos_validos_pasan_el_esquema(self):
        for nombre, _, fabrica in self.CASOS:
            with self.subTest(nombre):
                self.assertTrue(acepta(nombre, fabrica()))

    def test_el_esquema_y_la_clase_rechazan_las_mismas_formas(self):
        azar = random.Random(20261114)
        for nombre, clase, fabrica in self.CASOS:
            base = fabrica()
            for _ in range(300):
                mutado = _mutar(base, azar)
                del_esquema = acepta(nombre, mutado)
                de_clase, mensaje = self._clase_acepta(clase, mutado)
                with self.subTest(nombre, mutado=json.dumps(mutado)[:200]):
                    if not del_esquema:
                        self.assertFalse(de_clase, "el esquema es más estricto que la clase")
                    if mensaje and mensaje.startswith(DE_FORMA):
                        self.assertFalse(del_esquema, f"la clase rechaza «{mensaje}» y el esquema acepta")

    @unittest.skipIf(jsonschema is None, "jsonschema no está instalado (dependencia solo de desarrollo)")
    def test_con_jsonschema(self):  # pragma: no cover
        for nombre, _, fabrica in self.CASOS:
            raiz = esquemas.generar(nombre)
            jsonschema.Draft202012Validator.check_schema(raiz)
            jsonschema.Draft202012Validator(raiz).validate(fabrica())


if __name__ == "__main__":
    unittest.main()
