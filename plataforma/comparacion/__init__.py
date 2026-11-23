"""Lazo cerrado: ``comparar`` (antes y después de una refactorización) y su salida legible.

- ``comparar(leida_antes, leida_despues, ...)`` → ``modelo.comparacion.Comparacion`` 1.1.0;
- ``registro.Registro``: un registro de campaña con bloques pareados, del que sale el efecto;
- ``texto.comparacion_legible(comparacion)`` → texto.
"""

from .comparar import comparar
from .registro import Registro

__all__ = ["Registro", "comparar"]
