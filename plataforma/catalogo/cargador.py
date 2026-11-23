"""Carga del catálogo declarativo con sus comprobaciones.

Al cargar se verifica, además del esquema del documento:

(a) G1a: ningún predicado de regla ni de línea base usa una magnitud de CPU, energía,
    memoria, contadores, carbono, latencia o red del pod (02 §2.8, 04 §4.6);
(b) la delimitación que sustituye a G2: ninguna regla de clase «cambio_de_estilo»;
(c) que cada parámetro, guarda, regla, declaración, variante y argumento referido existe,
    que cada regla tiene todos sus componentes y que el valor inscrito está en su rejilla;
(d) la huella SHA-256 del archivo, que el informe registra.
"""

import functools
from fractions import Fraction
from dataclasses import dataclass, fields
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.catalogo import Alguno, DocumentoCatalogo, ExisteOperacion, RefDeclaracion, RefParametro, Termino, Todos
    from ..modelo.informe import GuardaInforme, VersionHuella
    from ..modelo.magnitudes import PROHIBIDAS_EN_PREDICADOS, VOCABULARIO
    from ..modelo.observacion import Declaraciones
    from ..modelo.tipos import ErrorDeValidacion, desde_json
    from ..modelo.version import admitir
else:
    from modelo import archivos
    from modelo.catalogo import Alguno, DocumentoCatalogo, ExisteOperacion, RefDeclaracion, RefParametro, Termino, Todos
    from modelo.informe import GuardaInforme, VersionHuella
    from modelo.magnitudes import PROHIBIDAS_EN_PREDICADOS, VOCABULARIO
    from modelo.observacion import Declaraciones
    from modelo.tipos import ErrorDeValidacion, desde_json
    from modelo.version import admitir

from .parametros import ParametrosEfectivos

RUTA = Path(__file__).resolve().parent / "catalogo.json"
ESQUEMA = "plataforma/catalogo"
VERSION = "1.1.0"
DECLARACIONES = frozenset(f.name for f in fields(Declaraciones))


class ErrorDeCatalogo(ErrorDeValidacion):
    """El catálogo no supera una de sus comprobaciones de carga."""


@dataclass(frozen=True)
class Catalogo:
    documento: DocumentoCatalogo
    sha256: str
    ruta: Path

    @property
    def version(self):
        return self.documento.version

    @property
    def reglas(self):
        return self.documento.reglas

    def regla(self, id_):
        return _por_id(self.documento.reglas, id_, "regla")

    def guarda(self, id_):
        return _por_id(self.documento.guardas, id_, "guarda")

    def parametro(self, id_):
        return _por_id(self.documento.parametros, id_, "parámetro")

    def linea_base(self, id_):
        return _por_id(self.documento.lineas_base, id_, "línea base")

    def huella(self):
        """``{version, sha256}`` que el informe registra en ``entradas.catalogo``."""
        return VersionHuella(version=self.version, sha256=self.sha256)

    def enmiendas_aplicadas(self):
        return [enmienda.id for enmienda in self.documento.enmiendas]

    def parametros_efectivos(self, sustituciones=None):
        """Parámetros con que evaluar; las sustituciones (sensibilidad) quedan marcadas como desviadas."""
        return ParametrosEfectivos(self.documento, sustituciones)

    def guarda_g1a(self):
        """G1a en el informe: satisfecha por construcción, con la versión y la huella del catálogo."""
        return GuardaInforme(
            id="G1a",
            estado="satisfecha_por_construccion",
            origen="catalogo",
            conflicto=False,
            evidencia=[f"catálogo {self.version} sha256 {self.sha256}"],
        )


def _por_id(elementos, id_, que):
    for elemento in elementos:
        if elemento.id == id_:
            return elemento
    raise KeyError(f"{que} desconocida en el catálogo: {id_}")


@functools.cache
def _cargar_ruta(ruta):
    return cargar_catalogo_sin_cache(Path(ruta))


def cargar_catalogo(ruta=RUTA):
    """Catálogo validado y verificado. El de la plataforma se lee una vez por proceso."""
    ruta = Path(ruta).resolve()
    if ruta == RUTA:
        return _cargar_ruta(str(ruta))
    return cargar_catalogo_sin_cache(ruta)


def cargar_catalogo_sin_cache(ruta):
    datos, sha = archivos.leer_json(ruta)
    tolerar, avisos = admitir(datos, ESQUEMA, VERSION, ruta)
    try:
        documento = desde_json(DocumentoCatalogo, datos, tolerar_desconocidos=tolerar, avisos=avisos)
    except ErrorDeValidacion as exc:
        raise exc.en(archivo=ruta) from None
    verificar(documento, ruta)
    return Catalogo(documento=documento, sha256=sha, ruta=ruta)


# ---------------------------------------------------------------- comprobaciones


def verificar(documento, archivo=None):
    """Comprobaciones de carga (a), (b) y (c). Lanza ErrorDeCatalogo nombrando el elemento."""

    def falla(mensaje, campo=""):
        raise ErrorDeCatalogo(mensaje, campo, archivo)

    parametros = _unicos(documento.parametros, "parametros", falla)
    reglas = _unicos(documento.reglas, "reglas", falla)
    guardas = _unicos(documento.guardas, "guardas", falla)
    _unicos(documento.lineas_base, "lineas_base", falla)
    _unicos(documento.requisitos_comunes, "requisitos_comunes", falla)

    for i, regla in enumerate(documento.reglas):
        sitio = f"reglas[{i}] ({regla.id})"
        # (b) delimitación en lugar de G2
        if regla.clase == documento.delimitacion.clase_excluida:
            falla(f"la clase {regla.clase!r} está excluida del catálogo (delimitación que sustituye a G2)", f"{sitio}.clase")
        # (c) componentes
        for nombre in ("compromisos", "anclas", "calificadores", "requisitos", "relaciones"):
            if not getattr(regla, nombre):
                falla("componente vacío", f"{sitio}.{nombre}")
        if not regla.alcance.campos:
            falla("componente vacío", f"{sitio}.alcance.campos")
        _unicos(regla.requisitos, f"{sitio}.requisitos", falla)
        variantes = {variante.id for variante in regla.transformacion.variantes}
        # (a) G1a y referencias del predicado
        for ruta, nodo in _nodos(regla.predicado, f"{sitio}.predicado"):
            variante = getattr(nodo, "variante", None)
            if variante is not None and variante not in variantes:
                falla(f"variante {variante!r} no declarada en la transformación", ruta)
            if isinstance(nodo, Termino):
                _comprobar_termino(nodo, ruta, parametros, falla, predicado=True)
        for j, requisito in enumerate(regla.requisitos):
            _comprobar_requisito(requisito, f"{sitio}.requisitos[{j}]", parametros, falla)
        for nombre in regla.postcondicion.parametros:
            if nombre not in parametros:
                falla(f"parámetro inexistente {nombre!r}", f"{sitio}.postcondicion.parametros")
        for id_guarda in regla.guardas:
            guarda = guardas.get(id_guarda)
            if guarda is None:
                falla(f"guarda inexistente {id_guarda!r}", f"{sitio}.guardas")
            if guarda.ambito != "informe" or regla.id not in guarda.aplica_a:
                falla(f"la guarda {id_guarda} no se declara aplicable a {regla.id} en el informe", f"{sitio}.guardas")
        for j, relacion in enumerate(regla.relaciones):
            if relacion.con not in reglas or relacion.con == regla.id:
                falla(f"relación con una regla inexistente o consigo misma: {relacion.con!r}", f"{sitio}.relaciones[{j}].con")

    for i, guarda in enumerate(documento.guardas):
        sitio = f"guardas[{i}] ({guarda.id})"
        for id_regla in guarda.aplica_a:
            if id_regla not in reglas:
                falla(f"regla inexistente {id_regla!r}", f"{sitio}.aplica_a")
            if guarda.ambito == "informe" and guarda.id not in reglas[id_regla].guardas:
                falla(f"{id_regla} no lista la guarda {guarda.id}", f"{sitio}.aplica_a")
        if guarda.condicion is not None:
            for ruta, nodo in _nodos(guarda.condicion, f"{sitio}.condicion"):
                if isinstance(nodo, Termino):
                    _comprobar_termino(nodo, ruta, parametros, falla, predicado=False)

    for i, requisito in enumerate(documento.requisitos_comunes):
        _comprobar_requisito(requisito, f"requisitos_comunes[{i}]", parametros, falla)

    for i, linea in enumerate(documento.lineas_base):
        sitio = f"lineas_base[{i}] ({linea.id})"
        for nombre in linea.parametros:
            if nombre not in parametros:
                falla(f"parámetro inexistente {nombre!r}", f"{sitio}.parametros")
        if linea.predicado is not None:
            for ruta, nodo in _nodos(linea.predicado, f"{sitio}.predicado"):
                if isinstance(nodo, Termino):
                    _comprobar_termino(nodo, ruta, parametros, falla, predicado=True)

    for i, grupo in enumerate(documento.preferencia.grupos):
        for id_regla in grupo:
            if id_regla not in reglas:
                falla(f"regla inexistente {id_regla!r}", f"preferencia.grupos[{i}]")

    for i, parametro in enumerate(documento.parametros):
        _comprobar_rejilla(parametro, f"parametros[{i}] ({parametro.id})", falla)

    heredado = documento.motor_heredado
    if set(heredado.fichas) != set(heredado.estado_de_validacion):
        falla("las fichas y el estado de validación no cubren las mismas reglas", "motor_heredado")
    identificadores = {linea.id for linea in documento.lineas_base}
    for id_linea in heredado.lineas_base:
        if id_linea not in identificadores:
            falla(f"línea base inexistente {id_linea!r}", "motor_heredado.lineas_base")


def _unicos(elementos, campo, falla):
    vistos = {}
    for i, elemento in enumerate(elementos):
        if elemento.id in vistos:
            falla(f"identificador repetido {elemento.id!r}", f"{campo}[{i}].id")
        vistos[elemento.id] = elemento
    return vistos


def _nodos(nodo, ruta):
    """Recorre un árbol de predicado: (ruta, nodo) de cada nodo, término incluido."""
    yield ruta, nodo
    if isinstance(nodo, Todos):
        for i, hijo in enumerate(nodo.todos):
            yield from _nodos(hijo, f"{ruta}.todos[{i}]")
    elif isinstance(nodo, Alguno):
        for i, hijo in enumerate(nodo.alguno):
            yield from _nodos(hijo, f"{ruta}.alguno[{i}]")
    elif isinstance(nodo, ExisteOperacion):
        yield from _nodos(nodo.existe_operacion, f"{ruta}.existe_operacion")


def terminos(nodo):
    """Términos de un árbol de predicado, en orden."""
    return [hijo for _, hijo in _nodos(nodo, "") if isinstance(hijo, Termino)]


def _comprobar_termino(termino, ruta, parametros, falla, predicado):
    magnitud = VOCABULARIO[termino.magnitud]
    if predicado and magnitud.clase in PROHIBIDAS_EN_PREDICADOS:
        falla(
            f"G1a: el predicado usa {termino.magnitud!r}, magnitud de clase {magnitud.clase!r}; "
            "CPU, energía, memoria, contadores, carbono, latencia y red del pod nunca disparan una regla",
            f"{ruta}.magnitud",
        )
    argumentos = termino.argumentos or {}
    if set(argumentos) != set(magnitud.argumentos):
        esperados = ", ".join(magnitud.argumentos) or "ninguno"
        falla(f"{termino.magnitud} lleva los argumentos {esperados}, no {', '.join(argumentos) or 'ninguno'}", f"{ruta}.argumentos")
    for nombre, valor in [("umbral", termino.umbral), *((f"argumentos.{k}", v) for k, v in argumentos.items())]:
        if isinstance(valor, RefParametro) and valor.parametro not in parametros:
            falla(f"parámetro inexistente {valor.parametro!r}", f"{ruta}.{nombre}")
        if isinstance(valor, RefDeclaracion) and valor.declaracion.split(".")[0] not in DECLARACIONES:
            falla(f"declaración inexistente {valor.declaracion!r}", f"{ruta}.{nombre}")


def _comprobar_requisito(requisito, ruta, parametros, falla):
    for i, termino in enumerate(requisito.terminos or []):
        _comprobar_termino(termino, f"{ruta}.terminos[{i}]", parametros, falla, predicado=True)
    for nombre in requisito.parametros or []:
        if nombre not in parametros:
            falla(f"parámetro inexistente {nombre!r}", f"{ruta}.parametros")
    if requisito.declaracion is not None and requisito.declaracion not in DECLARACIONES:
        falla(f"declaración inexistente {requisito.declaracion!r}", f"{ruta}.declaracion")


def _comprobar_rejilla(parametro, ruta, falla):
    rejilla = parametro.sensibilidad
    if rejilla is None:
        return
    valores = parametro.valor if isinstance(parametro.valor, list) else [parametro.valor]
    valores = [Fraction(v) for v in valores]
    if isinstance(rejilla, list):
        puntos = {Fraction(v) for v in rejilla}
        fuera = [v for v in valores if v not in puntos]
    else:
        desde, hasta, paso = Fraction(rejilla.desde), Fraction(rejilla.hasta), Fraction(rejilla.paso)
        if paso <= 0 or hasta < desde:
            falla("rejilla vacía", f"{ruta}.sensibilidad")
        fuera = [v for v in valores if not (desde <= v <= hasta and ((v - desde) / paso).denominator == 1)]
    if fuera:
        falla(f"el valor inscrito {', '.join(map(str, fuera))} no está en su rejilla de sensibilidad", f"{ruta}.sensibilidad")
