"""Modelo de datos tipado y versionado: observación, informe, catálogo y comparación (05).

Interfaz para el motor por operación y la recolección:

- ``leer_observacion`` / ``escribir_observacion`` / ``evaluabilidad`` y las clases de
  ``modelo.observacion`` (``Observacion``, ``Span``, ``Ventana``, ``Fuente``…);
- ``Informe`` y sus partes en ``modelo.informe``; ``leer_informe`` / ``escribir_informe``;
- ``Comparacion`` en ``modelo.comparacion``;
- ``DocumentoCatalogo`` en ``modelo.catalogo`` (el cargador está en ``plataforma.catalogo``);
- ``ErrorDeValidacion`` para todo documento que no es lo que dice ser;
- ``desde_json`` / ``a_json`` para construir y escribir cualquier clase del modelo.
"""

from .comparacion import Comparacion, leer_comparacion
from .informe import Informe, escribir_informe, informe_desde_json, leer_informe
from .observacion import (
    Evaluabilidad,
    Observacion,
    ObservacionLeida,
    Span,
    escribir_observacion,
    evaluabilidad,
    leer_observacion,
    observacion_desde_json,
)
from .tipos import ErrorDeValidacion, a_json, desde_json

__all__ = [
    "Comparacion",
    "ErrorDeValidacion",
    "Evaluabilidad",
    "Informe",
    "Observacion",
    "ObservacionLeida",
    "Span",
    "a_json",
    "desde_json",
    "escribir_informe",
    "escribir_observacion",
    "evaluabilidad",
    "informe_desde_json",
    "leer_comparacion",
    "leer_informe",
    "leer_observacion",
    "observacion_desde_json",
]
