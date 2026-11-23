import unittest

if __package__:
    from .admision import censo_completo, grafo_java, viaje_admitido
else:
    from admision import censo_completo, grafo_java, viaje_admitido


def paso(nombre, estado, cuerpo=""):
    return {"paso": nombre, "estado": estado, "recorte": cuerpo, "latencia_s": 0.01}


class AdmissionTests(unittest.TestCase):
    def test_created_order_is_admitted(self):
        viaje = [
            paso("POST /cart", 201),
            paso("POST /orders", 201, '{"id":"abc"}'),
        ]
        self.assertTrue(viaje_admitido(viaje)["admitido"])

    def test_order_without_created_body_is_not_admitted(self):
        viaje = [paso("POST /orders", 201, "")]
        resultado = viaje_admitido(viaje)
        self.assertFalse(resultado["admitido"])
        self.assertEqual(resultado["fallos"][0]["paso"], "POST /orders")

    def test_cart_500_voids_the_window(self):
        viaje = [
            paso("POST /cart", 500, "Cannot find item in cart"),
            paso("POST /orders", 201, '{"id":"abc"}'),
        ]
        resultado = viaje_admitido(viaje)
        self.assertFalse(resultado["admitido"])
        self.assertEqual(resultado["fallos"][0]["estado"], 500)

    def test_front_log_does_not_enter_n(self):
        jaeger = [
            {"source": "orders", "target": "carts", "calls": 1, "bytes": None},
            {"source": "orders", "target": "payment", "calls": 1, "bytes": None},
            {"source": "orders", "target": "shipping", "calls": 1, "bytes": None},
            {"source": "orders", "target": "user", "calls": 3, "bytes": None},
        ]
        front = [{"source": "front-end", "target": "carts", "calls": 40, "bytes": None}]
        grafo = grafo_java(jaeger, front)
        self.assertEqual(grafo["n"], 4)
        self.assertTrue(grafo["completo"])
        self.assertEqual(grafo["front"][0]["calls"], 40)
        self.assertNotIn("front-end", {row["source"] for row in grafo["aristas"]})
        self.assertTrue(all(item["k_elegido"] is None for item in grafo["informe"]["recomendaciones"] + grafo["informe"]["silencio"]))

    def test_missing_java_target_is_not_a_complete_graph(self):
        jaeger = [
            {"source": "orders", "target": "carts", "calls": 6, "bytes": None},
            {"source": "orders", "target": "payment", "calls": 1, "bytes": None},
            {"source": "orders", "target": "user", "calls": 1, "bytes": None},
        ]
        grafo = grafo_java(jaeger, [])
        self.assertFalse(grafo["completo"])
        self.assertEqual(grafo["informe"]["recomendaciones"], [])
        self.assertIn("shipping", grafo["faltan"])

    def test_a_short_span_set_is_not_a_census(self):
        aristas = [
            {"target": "carts", "calls": 28},
            {"target": "payment", "calls": 28},
            {"target": "shipping", "calls": 28},
            {"target": "user", "calls": 89},
        ]
        self.assertFalse(censo_completo(aristas, 30))
        self.assertTrue(
            censo_completo(
                [
                    {"target": "carts", "calls": 30},
                    {"target": "payment", "calls": 30},
                    {"target": "shipping", "calls": 30},
                    {"target": "user", "calls": 90},
                ],
                30,
            )
        )


if __name__ == "__main__":
    unittest.main()
