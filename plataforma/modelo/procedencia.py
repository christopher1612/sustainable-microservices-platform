"""Versión y commit de la plataforma, que el informe y la comparación registran (05 §5.1).

La versión sigue las fases del rediseño: 0.1 cerró la base segura (F0), 0.2 añade el modelo de
datos y el catálogo declarativo (F1) y 0.3 el motor de predicados por operación (F2–F3). El commit
se lee del repositorio si hay uno; si no, es None («no registrado»), nunca una cadena inventada.
"""

import subprocess
from pathlib import Path

VERSION = "0.3.0"


def commit_actual(directorio=None):
    """Hash del commit del repositorio que contiene la plataforma, o None si no se puede leer."""
    directorio = Path(directorio) if directorio else Path(__file__).resolve().parent
    try:
        resultado = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=directorio, capture_output=True, text=True, timeout=10, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return None
    commit = resultado.stdout.strip()
    return commit if resultado.returncode == 0 and commit else None
