import threading
import unittest

if __package__:
    from .cuentas import COMPARTIDA, Turno, cuentas
else:
    from cuentas import COMPARTIDA, Turno, cuentas


class AccountTests(unittest.TestCase):
    def test_load_accounts_are_not_the_shared_user(self):
        filas = cuentas(10)
        nombres = [fila["username"] for fila in filas]
        self.assertEqual(len(nombres), len(set(nombres)))
        self.assertNotIn(COMPARTIDA, nombres)

    def test_an_account_is_not_in_flight_twice(self):
        turno = Turno(cuentas(2))
        vistos = []
        listo = threading.Event()

        def trabajo():
            fila = turno.tomar()
            vistos.append(fila["username"])
            if len(vistos) == 2:
                listo.set()
            listo.wait(1)
            turno.soltar(fila)

        hilos = [threading.Thread(target=trabajo) for _ in range(2)]
        for hilo in hilos:
            hilo.start()
        self.assertTrue(listo.wait(1))
        self.assertEqual(len(vistos), len(set(vistos)))
        for hilo in hilos:
            hilo.join(1)


if __name__ == "__main__":
    unittest.main()
