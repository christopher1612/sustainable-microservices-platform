"""Parámetros efectivos: los inscritos (02 §2.9), con las sustituciones de un análisis de sensibilidad.

Un análisis de sensibilidad pasa sus valores como datos; ninguna constante de módulo se
reescribe. Cada valor que se aparta del inscrito queda marcado como desviado, y el informe
lo registra junto al inscrito.
"""

from fractions import Fraction

if __package__ and "." in __package__:
    from ..modelo.informe import ParametroEfectivo
    from ..modelo.tipos import ErrorDeValidacion
else:
    from modelo.informe import ParametroEfectivo
    from modelo.tipos import ErrorDeValidacion


def racional(valor, nombre="valor"):
    """Fraction exacta de un entero, una Fraction o una cadena «p/q». Un float no es exacto: error."""
    if isinstance(valor, bool):
        raise ErrorDeValidacion(f"debe ser un racional exacto, no {valor!r}", nombre)
    if isinstance(valor, (int, Fraction)):
        return Fraction(valor)
    if isinstance(valor, str):
        try:
            return Fraction(valor)
        except (ValueError, ZeroDivisionError):
            pass
    raise ErrorDeValidacion(
        f"debe ser un racional exacto (entero, Fraction o cadena «p/q»), no {valor!r}", nombre
    )


def texto(valor):
    """Cadena exacta de un racional o de un conjunto de racionales."""
    if isinstance(valor, tuple):
        return [texto(v) for v in valor]
    return str(valor)


def valor_inscrito(parametro):
    if isinstance(parametro.valor, list):
        return tuple(Fraction(v) for v in parametro.valor)
    return Fraction(parametro.valor)


class ParametrosEfectivos:
    """Valores con que se evalúa: los inscritos salvo los sustituidos."""

    def __init__(self, documento, sustituciones=None):
        self._parametros = {p.id: p for p in documento.parametros}
        self._inscritos = {id_: valor_inscrito(p) for id_, p in self._parametros.items()}
        self._efectivos = dict(self._inscritos)
        for id_, valor in (sustituciones or {}).items():
            if id_ not in self._parametros:
                raise ErrorDeValidacion(f"parámetro desconocido; los inscritos son {', '.join(self._parametros)}", id_)
            if isinstance(self._inscritos[id_], tuple):
                if isinstance(valor, (str, bytes)) or not hasattr(valor, "__iter__"):
                    raise ErrorDeValidacion("es un conjunto de valores: se sustituye por una lista", id_)
                self._efectivos[id_] = tuple(racional(v, id_) for v in valor)
            else:
                self._efectivos[id_] = racional(valor, id_)

    def __getitem__(self, id_):
        return self._efectivos[id_]

    def __iter__(self):
        return iter(self._efectivos)

    def inscrito(self, id_):
        return self._inscritos[id_]

    def desviados(self):
        return tuple(id_ for id_ in self._efectivos if self._efectivos[id_] != self._inscritos[id_])

    def en_rejilla(self, id_):
        """Si el valor efectivo está en la rejilla de sensibilidad inscrita; None si no tiene rejilla."""
        rejilla = self._parametros[id_].sensibilidad
        if rejilla is None:
            return None
        valores = self._efectivos[id_]
        valores = valores if isinstance(valores, tuple) else (valores,)
        if isinstance(rejilla, list):
            puntos = {Fraction(v) for v in rejilla}
            return all(v in puntos for v in valores)
        desde, hasta, paso = Fraction(rejilla.desde), Fraction(rejilla.hasta), Fraction(rejilla.paso)
        return all(desde <= v <= hasta and ((v - desde) / paso).denominator == 1 for v in valores)

    def para_informe(self):
        """{id: ParametroEfectivo} con todos los parámetros, para ``entradas.parametros`` del informe."""
        return {
            id_: ParametroEfectivo(
                valor=texto(self._efectivos[id_]),
                inscrito=texto(self._inscritos[id_]),
                desviado=self._efectivos[id_] != self._inscritos[id_],
                en_rejilla=self.en_rejilla(id_),
            )
            for id_ in self._efectivos
        }
