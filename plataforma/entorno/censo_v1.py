"""Paso `censo` del arnés para la validación V1: reexporta `plataforma/refactor/v1/censo.py`.

El arnés (`campana.py`) importa el módulo del censo como `entorno.<perfil.censo>`; los planes de V1
(`campana/v1.json`, `campana/v1-ob.json`) declaran `"perfil": {"censo": "censo_v1"}`. Toda la lógica está
en `refactor/v1/censo.py`, junto al espécimen.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from refactor.v1.censo import censar, validar_variante  # noqa: E402,F401
