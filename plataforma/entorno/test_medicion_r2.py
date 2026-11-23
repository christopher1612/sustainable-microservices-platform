import unittest

if __package__:
    from .medicion_r2 import (
        CALENTAMIENTO_JVM,
        CALENTAMIENTO_PUERTA,
        ORDEN,
        PEDIDOS,
        REPETICIONES,
        _censo_ok,
        _esperado_user,
        _hecha,
    )
else:
    from medicion_r2 import (
        CALENTAMIENTO_JVM,
        CALENTAMIENTO_PUERTA,
        ORDEN,
        PEDIDOS,
        REPETICIONES,
        _censo_ok,
        _esperado_user,
        _hecha,
    )


class MeasurementPlanTests(unittest.TestCase):
    def test_order_matches_the_inscription(self):
        self.assertEqual(REPETICIONES, 10)
        self.assertEqual(len(ORDEN), 10)
        self.assertEqual(ORDEN[1], ("original", "r2"))
        self.assertEqual(ORDEN[2], ("r2", "original"))
        self.assertEqual(ORDEN[10], ("r2", "original"))

    def test_census_expectation_follows_the_image(self):
        self.assertEqual(PEDIDOS, 150)
        self.assertEqual(CALENTAMIENTO_PUERTA, 10)
        self.assertEqual(CALENTAMIENTO_JVM, 50)
        self.assertEqual(_esperado_user("original", PEDIDOS), 450)
        self.assertEqual(_esperado_user("r2", PEDIDOS), 150)

    def test_matching_census_is_admitted_even_without_jaeger_limit_flag(self):
        original = {"carts": 150, "payment": 150, "shipping": 150, "user": 450}
        r2 = {"carts": 150, "payment": 150, "shipping": 150, "user": 150}
        self.assertTrue(_censo_ok(150, original, "original"))
        self.assertTrue(_censo_ok(150, r2, "r2"))
        self.assertFalse(_censo_ok(149, original, "original"))
        self.assertFalse(_censo_ok(150, original, "r2"))

    def test_resume_skips_admitted_cells_and_retries_blocked_gates(self):
        ventanas = [
            {"repeticion": 1, "condicion": "original", "usuarios": 1, "bloqueado": False},
            {"repeticion": 1, "condicion": "r2", "bloqueado": True, "motivo": "puerta"},
        ]
        self.assertTrue(_hecha(ventanas, 1, "original", 1))
        self.assertFalse(_hecha(ventanas, 1, "original", 5))
        self.assertFalse(_hecha(ventanas, 1, "r2", 1))


if __name__ == "__main__":
    unittest.main()
