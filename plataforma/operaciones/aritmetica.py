"""Aritmética de las decisiones: racionales exactos, mediana superior, márgenes e intervalo de Wilson.

Toda comparación de una magnitud con un umbral se hace con ``Fraction`` (01 §1.0). Los
comparadores admitidos son ``>=``, ``<=`` y ``=`` (enmienda E6, 02 §2.11) y el margen se define
para los tres de modo que es no negativo si y solo si el término se satisface:

- ``>=``: ``valor − umbral``;
- ``<=``: ``umbral − valor``;
- ``=``:  ``−|valor − umbral|`` (cero si se satisface; negativo, la distancia, si no).

``+inf`` (q̂ con la meseta vacía, 01 §1.4.5) solo aparece como valor de una magnitud; su margen
frente a ``>=`` es ``+inf`` y frente a ``<=`` o ``=`` el término es falso con margen ``-inf``, que
el informe no puede expresar como racional y se da como ``None`` junto a ``verdad: false``.
"""

import math
from fractions import Fraction
from statistics import NormalDist

INF = math.inf


def med_sup(valores):
    """Mediana superior: el valor en la posición ⌈N/2⌉ de mayor a menor (01 §1.0); None si no hay valores."""
    if not valores:
        return None
    orden = sorted(valores, reverse=True)
    return orden[math.ceil(len(orden) / 2) - 1]


def fraccion_que_alcanza(valores, minimo):
    """|{x ∈ valores : x ≥ minimo}| / |valores| como racional exacto; None sin valores."""
    if not valores:
        return None
    return Fraction(sum(1 for x in valores if x >= minimo), len(valores))


def satisface(valor, comparador, umbral):
    if valor == INF:
        return comparador == ">="
    if comparador == ">=":
        return valor >= umbral
    if comparador == "<=":
        return valor <= umbral
    if comparador == "=":
        return valor == umbral
    raise ValueError(f"comparador desconocido {comparador!r}")


def margen(valor, comparador, umbral):
    """Margen exacto del término (E6). INF frente a >= da INF; frente a <= o = da None (no expresable)."""
    if valor == INF:
        return INF if comparador == ">=" else None
    valor, umbral = Fraction(valor), Fraction(umbral)
    if comparador == ">=":
        return valor - umbral
    if comparador == "<=":
        return umbral - valor
    if comparador == "=":
        return -abs(valor - umbral)
    raise ValueError(f"comparador desconocido {comparador!r}")


def exacto(valor):
    """Cadena exacta para el informe: «17/33», «3», «+inf»; None se conserva."""
    if valor is None:
        return None
    if valor == INF:
        return "+inf"
    if isinstance(valor, bool):
        return str(int(valor))
    valor = Fraction(valor)
    return str(valor.numerator) if valor.denominator == 1 else f"{valor.numerator}/{valor.denominator}"


def redondeo(valor, cifras=4):
    """Redondeo solo para mostrar."""
    if valor is None or valor == INF:
        return None
    return round(float(valor), cifras)


def wilson(exitos, total, confianza):
    """Intervalo de Wilson para una proporción, al nivel de confianza dado (presentación, 02 §2.9)."""
    if total == 0:
        return None
    z = NormalDist().inv_cdf(1 - (1 - float(confianza)) / 2)
    p = exitos / total
    centro = (p + z * z / (2 * total)) / (1 + z * z / total)
    radio = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return [round(max(0.0, centro - radio), 4), round(min(1.0, centro + radio), 4)]


def distribucion(valores):
    """{valor: frecuencia} con las claves como texto, en orden numérico."""
    cuenta = {}
    for valor in valores:
        cuenta[valor] = cuenta.get(valor, 0) + 1
    return {str(clave): cuenta[clave] for clave in sorted(cuenta)}


def cuantil7(valores, q):
    """Cuantil descriptivo tipo 7 de Hyndman y Fan (interpolación lineal); solo para mostrar."""
    xs = sorted(valores)
    if not xs:
        return None
    h = (len(xs) - 1) * q
    bajo = math.floor(h)
    alto = min(bajo + 1, len(xs) - 1)
    return xs[bajo] + (h - bajo) * (xs[alto] - xs[bajo])
