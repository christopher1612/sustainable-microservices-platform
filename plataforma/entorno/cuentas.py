"""One account per in-flight journey. The shared demo user is not a load slot.

Sock Shop keys the cart by customer id. Concurrent journeys on one login
write the same cart.
"""

import queue

COMPARTIDA = "user"


def cuentas(n):
    if n < 1:
        raise ValueError("hace falta al menos una cuenta")
    filas = []
    for i in range(1, n + 1):
        nombre = f"carga-{i:02d}"
        if nombre == COMPARTIDA:
            raise ValueError(nombre)
        filas.append(
            {
                "username": nombre,
                "password": "carga-pass",
                "email": f"{nombre}@example.test",
                "firstName": "Carga",
                "lastName": f"{i:02d}",
            }
        )
    return filas


class Turno:
    def __init__(self, filas):
        self._queue = queue.Queue()
        self._nombres = set()
        for fila in filas:
            if fila["username"] in self._nombres or fila["username"] == COMPARTIDA:
                raise ValueError(fila["username"])
            self._nombres.add(fila["username"])
            self._queue.put(fila)

    def tomar(self):
        return self._queue.get()

    def soltar(self, fila):
        self._queue.put(fila)
