"""Intérprete de los predicados del catálogo con evaluación trivalente (01 §1.5, enmienda E2).

Un predicado es un árbol de datos (``modelo.catalogo``): términos «magnitud comparador umbral»
combinados con ``todos`` (conjunción de Kleene), ``alguno`` (disyunción de Kleene) y
``existe_operacion`` (disyunción de Kleene sobre las operaciones del alcance). Cada término vale
verdadero, falso o desconocido; uno desconocido lleva los requisitos que faltan para decidirlo.

El intérprete no sabe calcular magnitudes: recibe una función ``valorar(magnitud, argumentos,
operacion)`` que devuelve un ``magnitudes.Valor``. Así el catálogo decide qué se compara con qué
y el código solo calcula el vocabulario cerrado.
"""

from dataclasses import dataclass, field
from fractions import Fraction

if __package__ and "." in __package__:
    from ..modelo.catalogo import Alguno, Constante, ExisteOperacion, RefAlcance, RefDeclaracion, RefParametro, Termino, Todos
else:
    from modelo.catalogo import Alguno, Constante, ExisteOperacion, RefAlcance, RefDeclaracion, RefParametro, Termino, Todos

from .aritmetica import exacto, margen, redondeo, satisface


@dataclass
class TerminoEvaluado:
    nombre: str
    magnitud: str
    comparador: str
    valor: object
    umbral: object
    margen: object
    verdad: bool | None
    faltan: tuple = ()
    operacion: str | None = None
    nota: str | None = None


@dataclass
class Evaluacion:
    verdad: bool | None
    terminos: list = field(default_factory=list)
    variantes: list = field(default_factory=list)  # variantes cuyo subárbol es verdadero
    testigos: list = field(default_factory=list)  # operaciones que hacen verdadero un existe_operacion
    faltan: list = field(default_factory=list)  # requisitos de los términos desconocidos que deciden

def y(valores):
    valores = list(valores)
    if any(v is False for v in valores):
        return False
    if all(v is True for v in valores):
        return True
    return None


def o(valores):
    valores = list(valores)
    if any(v is True for v in valores):
        return True
    if all(v is False for v in valores):
        return False
    return None


class Interprete:
    """Evalúa árboles de predicado con los parámetros efectivos y una función de valoración."""

    def __init__(self, parametros, valorar, alcance=None, operaciones=()):
        self.parametros = parametros
        self.valorar = valorar
        self.alcance = alcance or {}
        self.operaciones = list(operaciones)

    def evaluar(self, nodo, operacion=None):
        evaluacion = Evaluacion(verdad=None)
        evaluacion.verdad, evaluacion.faltan = self._nodo(nodo, operacion, evaluacion)
        return evaluacion

    def _nodo(self, nodo, operacion, evaluacion):
        """(verdad, requisitos que faltan): solo cuentan los desconocidos que pueden cambiar el resultado.

        Con Kleene, un hermano falso en una conjunción o verdadero en una disyunción ya decide: los
        desconocidos de ese nodo no se piden como requisito.
        """
        if isinstance(nodo, Termino):
            termino = self.termino(nodo, operacion)
            evaluacion.terminos.append(termino)
            verdad, faltan = termino.verdad, list(termino.faltan) if termino.verdad is None else []
        elif isinstance(nodo, (Todos, Alguno, ExisteOperacion)):
            if isinstance(nodo, ExisteOperacion):
                hijos = []
                for op in self.operaciones:
                    hijo = self._nodo(nodo.existe_operacion, op, evaluacion)
                    hijos.append(hijo)
                    if hijo[0]:
                        evaluacion.testigos.append(op)
                verdad = o(v for v, _ in hijos)
            else:
                hijos = [self._nodo(h, operacion, evaluacion) for h in (nodo.todos if isinstance(nodo, Todos) else nodo.alguno)]
                verdad = (y if isinstance(nodo, Todos) else o)(v for v, _ in hijos)
            faltan = _union([f for v, fs in hijos if v is None for f in fs]) if verdad is None else []
        else:
            raise TypeError(f"nodo de predicado desconocido: {type(nodo).__name__}")
        variante = getattr(nodo, "variante", None)
        if variante is not None and verdad:
            evaluacion.variantes.append(variante)
        return verdad, faltan

    def umbral(self, referencia):
        if isinstance(referencia, RefParametro):
            return self.parametros[referencia.parametro]
        if isinstance(referencia, Constante):
            return Fraction(referencia.constante)
        raise TypeError(f"umbral no admitido: {referencia!r}")

    def argumentos(self, termino):
        resueltos = {}
        for nombre, referencia in (termino.argumentos or {}).items():
            if isinstance(referencia, RefParametro):
                resueltos[nombre] = self.parametros[referencia.parametro]
            elif isinstance(referencia, Constante):
                resueltos[nombre] = Fraction(referencia.constante)
            elif isinstance(referencia, RefAlcance):
                resueltos[nombre] = self.alcance.get(referencia.alcance)
            elif isinstance(referencia, RefDeclaracion):
                resueltos[nombre] = ("declaracion", referencia.declaracion)
        return resueltos

    def termino(self, nodo, operacion=None):
        argumentos = self.argumentos(nodo)
        umbral = self.umbral(nodo.umbral)
        valor = self.valorar(nodo.magnitud, argumentos, operacion)
        verdad = None
        if valor.valor is not None and (not valor.faltan or valor.decisivo):
            verdad = satisface(valor.valor, nodo.comparador, umbral)
            if valor.faltan and verdad:
                verdad = None  # una cota solo decide cuando falsea el término
        return TerminoEvaluado(
            nombre=nombre_de_termino(nodo, argumentos, operacion),
            magnitud=nodo.magnitud,
            comparador=nodo.comparador,
            valor=valor.valor,
            umbral=umbral,
            margen=None if verdad is None and valor.faltan else (margen(valor.valor, nodo.comparador, umbral) if valor.valor is not None else None),
            verdad=verdad,
            faltan=tuple(valor.faltan) if verdad is None else (),
            operacion=operacion,
            nota=valor.nota,
        )


def _union(elementos):
    salida = []
    for elemento in elementos:
        if elemento not in salida:
            salida.append(elemento)
    return salida


def nombre_de_termino(nodo, argumentos, operacion):
    partes = []
    for nombre, valor in sorted(argumentos.items()):
        if isinstance(valor, tuple):
            partes.append(f"{nombre}={valor[1]}")
        else:
            partes.append(f"{nombre}={exacto(valor) if not isinstance(valor, str) else valor}")
    magnitud = f"{nodo.magnitud}({', '.join(partes)})" if partes else nodo.magnitud
    umbral = nodo.umbral.parametro if isinstance(nodo.umbral, RefParametro) else nodo.umbral.constante
    prefijo = f"[{operacion}] " if operacion else ""
    return f"{prefijo}{magnitud} {nodo.comparador} {umbral}"


def termino_para_informe(termino):
    """Diccionario con la forma de ``modelo.informe.Termino``."""
    datos = {
        "nombre": termino.nombre,
        "valor": exacto(termino.valor),
        "umbral": exacto(termino.umbral),
        "margen": exacto(termino.margen),
        "verdad": termino.verdad,
    }
    if redondeo(termino.valor) is not None:
        datos["valor_redondeado"] = redondeo(termino.valor)
    return datos
