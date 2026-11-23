"""One exclusion list of infrastructure services, shared by the readers and the engine."""

import unittest

from dependencias import aristas, registro_front
from dependencias.aristas import edges_from_jaeger
from dependencias.registro_front import edges_from_front_log
from motor.evaluar import evaluar

import infraestructura


def _span(target):
    return {
        "processID": "p1",
        "tags": [{"key": "span.kind", "value": "client"}, {"key": "http.url", "value": f"http://{target}/x"}],
    }


class InfraestructuraTests(unittest.TestCase):
    def test_every_reader_and_the_engine_use_the_same_list(self):
        names = sorted(infraestructura.NOMBRES)
        payload = {"data": [{"processes": {"p1": {"serviceName": "a"}}, "spans": [_span(n) for n in names]}]}
        self.assertEqual(edges_from_jaeger(payload), [])
        log = "".join(f"GET Request to: http://{name}/x\n" for name in names)
        self.assertEqual(edges_from_front_log(log), [])
        for name in names + ["orders-db"]:
            with self.subTest(name=name):
                row = {
                    "source": "a",
                    "target": name,
                    "llamadas_silencio": 60,
                    "llamadas_meseta": 60,
                    "duracion_silencio_s": 60,
                    "duracion_meseta_s": 60,
                }
                result = evaluar(
                    {
                        "completo": True,
                        "aristas": [
                            {"source": "a", "target": name, "calls": 1, "bytes": None},
                            {"source": "a", "target": "c", "calls": 1, "bytes": None},
                        ],
                        "silencio_por_arista": [row],
                    }
                )
                self.assertNotIn("R3", [item["regla"] for item in result["recomendaciones"]])

    def test_no_module_keeps_its_own_copy(self):
        for module in (aristas, registro_front):
            self.assertFalse(hasattr(module, "EXCLUDED_NAMES"), module.__name__)
        from motor import evaluar as engine

        self.assertFalse(hasattr(engine, "EXCLUDED_POLL_NAMES"))


if __name__ == "__main__":
    unittest.main()
