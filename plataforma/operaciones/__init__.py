"""Motor de predicados por operación (especificación 01–03 y 05).

- ``diagnosticar(leida, catalogo, sustituciones)`` → ``modelo.informe.Informe`` 1.0.0;
- ``texto.informe_legible(informe)`` → salida de texto;
- ``trazas.admitir``, ``magnitudes.Medidas``: admisión y magnitudes, para quien necesite el detalle.
"""

from .diagnostico import diagnosticar

__all__ = ["diagnosticar"]
