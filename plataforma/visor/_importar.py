"""Importa módulos hermanos de la plataforma tanto si se carga como paquete como desde ``plataforma/``."""

import importlib


def modulo(nombre):
    """``modulo("modelo.informe")`` es ``plataforma.modelo.informe`` (o ``modelo.informe`` fuera del paquete)."""
    base = __package__.rsplit(".", 1)[0] if __package__ and "." in __package__ else None
    return importlib.import_module(f"{base}.{nombre}" if base else nombre)
