"""Catálogo declarativo de reglas R1 a R5, guardas, parámetros inscritos y líneas base.

- ``cargar_catalogo()`` devuelve el ``Catalogo`` verificado (G1a, delimitación, referencias,
  huella SHA-256);
- ``Catalogo.parametros_efectivos(sustituciones)`` da los parámetros con que evaluar, con las
  desviaciones del valor inscrito marcadas;
- ``tablas`` genera los fragmentos LaTeX de reglas, parámetros y evidencia.
"""

from .cargador import RUTA, Catalogo, ErrorDeCatalogo, cargar_catalogo, terminos
from .parametros import ParametrosEfectivos

__all__ = ["RUTA", "Catalogo", "ErrorDeCatalogo", "ParametrosEfectivos", "cargar_catalogo", "terminos"]
