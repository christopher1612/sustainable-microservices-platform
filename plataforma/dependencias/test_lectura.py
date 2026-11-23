import unittest

if __package__:
    from .lectura import lectura_corrida
else:
    from lectura import lectura_corrida


class LecturaTests(unittest.TestCase):
    def test_same_edge_from_two_sources_is_not_summed(self):
        jaeger = [{"source": "orders", "target": "carts", "calls": 1, "bytes": None}]
        front = [{"source": "front-end", "target": "carts", "calls": 4, "bytes": None}]
        rows = lectura_corrida(jaeger, front)
        self.assertEqual(len(rows), 2)
        self.assertEqual({row["origen"] for row in rows}, {"jaeger", "registro-front"})
        self.assertEqual(sum(row["calls"] for row in rows if row["target"] == "carts"), 5)
        carts_from_jaeger = [row for row in rows if row["origen"] == "jaeger"][0]
        self.assertEqual(carts_from_jaeger["calls"], 1)

    def test_bytes_stay_with_their_source(self):
        jaeger = [{"source": "orders", "target": "payment", "calls": 1, "bytes": 80}]
        rows = lectura_corrida(jaeger, [])
        self.assertEqual(rows[0]["bytes"], 80)
        self.assertEqual(rows[0]["origen"], "jaeger")

    def test_empty_sources_stay_empty(self):
        self.assertEqual(lectura_corrida([], []), [])


class MetadataTests(unittest.TestCase):
    def test_protocol_and_partial_bytes_survive_the_reading(self):
        jaeger = [
            {
                "source": "orders",
                "target": "user",
                "calls": 3,
                "bytes": None,
                "bytes_peticion": None,
                "bytes_respuesta": None,
                "spans_con_tamano": 2,
                "protocolos": ["http"],
            }
        ]
        front = [{"source": "front-end", "target": "user", "calls": 1, "bytes": None, "protocolos": ["http"]}]
        rows = {row["origen"]: row for row in lectura_corrida(jaeger, front)}
        self.assertEqual(rows["jaeger"]["spans_con_tamano"], 2)
        self.assertEqual(rows["jaeger"]["protocolos"], ["http"])
        self.assertIn("bytes_peticion", rows["jaeger"])
        self.assertEqual(rows["registro-front"]["protocolos"], ["http"])
        self.assertNotIn("spans_con_tamano", rows["registro-front"])


if __name__ == "__main__":
    unittest.main()
