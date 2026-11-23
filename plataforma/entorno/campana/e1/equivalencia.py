"""Equivalencia funcional de E1 en las dos copias, con la comprobación de la campaña 3.

    python3 plataforma/entorno/campana/e1/equivalencia.py

En cada copia (ss-a y ss-b): un cliente con tres direcciones y tres tarjetas y un pedido que
nombra la segunda dirección y la tercera tarjeta; el pedido almacenado debe llevar exactamente
esas dos (`campana3.equivalence`, sin cambios). Termina con 0 si las dos copias cumplen.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from entorno import campana2 as c2
from entorno import campana3 as c3


class Registro:
    def __init__(self):
        self.filas = {}

    def done(self, sid):
        return False

    def record(self, sid, fila):
        self.filas[sid] = fila


def main():
    c2.COPIES = {"A": "ss-a", "B": "ss-b"}
    registro = Registro()
    for copia in ("A", "B"):
        c3.equivalence(registro, f"equivalencia-{c2.COPIES[copia]}", copia)
    print(json.dumps(registro.filas, indent=1, default=str))
    return 0 if all(f["ok"] for f in registro.filas.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
