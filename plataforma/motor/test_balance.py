import unittest

if __package__:
    from .balance import comparar, peso_del_par
else:
    from balance import comparar, peso_del_par


def window(orders, user, units=1000, rest=10000.0, magnitud="cpu_ms"):
    return {
        "namespace": "sock-shop",
        "magnitud": magnitud,
        "unidad_funcional": "pedido completado",
        "unidades": units,
        "servicios": {"orders": orders, "user": user, "carts": rest},
    }


# Campaign 2, 10 users, per completed order: before R2 orders 5.81 ms and user 4.98 ms;
# after R2 with the proxy, orders 4.65 ms and user 7.85 ms.
BEFORE_PROXY = window(5810.0, 4980.0)
AFTER_PROXY = window(4650.0, 7850.0)


class PairWeightTests(unittest.TestCase):
    def test_pair_weight_and_per_unit_values(self):
        result = peso_del_par(window(3000.0, 1000.0, units=100, rest=6000.0), "orders", "user")
        self.assertEqual(result["source"], "orders")
        self.assertEqual(result["target"], "user")
        self.assertEqual(result["total"], 10000.0)
        self.assertAlmostEqual(result["peso"]["consumidor"], 0.3)
        self.assertAlmostEqual(result["peso"]["proveedor"], 0.1)
        self.assertAlmostEqual(result["peso"]["par"], 0.4)
        self.assertAlmostEqual(result["por_unidad"]["consumidor"], 30.0)
        self.assertAlmostEqual(result["por_unidad"]["proveedor"], 10.0)
        self.assertAlmostEqual(result["por_unidad"]["par"], 40.0)
        self.assertAlmostEqual(result["por_unidad"]["namespace"], 100.0)

    def test_declared_total_wins_over_the_sum_of_services(self):
        record = {**window(3000.0, 1000.0, units=100, rest=6000.0), "total": 20000.0}
        result = peso_del_par(record, "orders", "user")
        self.assertEqual(result["total"], 20000.0)
        self.assertAlmostEqual(result["peso"]["par"], 0.2)

    def test_missing_service_or_units_is_an_error_not_zero(self):
        with self.assertRaises(ValueError):
            peso_del_par(window(1.0, 1.0), "orders", "payment")
        with self.assertRaises(ValueError):
            peso_del_par(window(1.0, 1.0, units=0), "orders", "user")
        with self.assertRaises(ValueError):
            peso_del_par({**window(1.0, 1.0), "servicios": {"orders": -1.0, "user": 1.0}}, "orders", "user")


class ComparisonTests(unittest.TestCase):
    def test_proxy_case_is_a_shift_to_the_provider(self):
        result = comparar(BEFORE_PROXY, AFTER_PROXY, "orders", "user")
        change = result["cambio_relativo"]
        self.assertAlmostEqual(change["consumidor"], 4.65 / 5.81 - 1)
        self.assertAlmostEqual(change["proveedor"], 7.85 / 4.98 - 1)
        self.assertAlmostEqual(change["par"], 12.50 / 10.79 - 1)
        self.assertEqual(result["veredicto"], "desplazamiento hacia el proveedor")
        self.assertEqual(result["tolerancia"], 0.01)
        self.assertAlmostEqual(result["antes"]["por_unidad"]["par"], 10.79)
        self.assertAlmostEqual(result["despues"]["por_unidad"]["par"], 12.50)

    def test_pair_going_down_is_a_net_optimization(self):
        result = comparar(BEFORE_PROXY, window(5000.0, 4900.0), "orders", "user")
        self.assertEqual(result["veredicto"], "optimización neta")

    def test_consumer_up_and_provider_down_without_net_gain_is_a_shift_to_the_consumer(self):
        result = comparar(window(5000.0, 5000.0), window(6000.0, 4000.0), "orders", "user")
        self.assertEqual(result["veredicto"], "desplazamiento hacia el consumidor")

    def test_both_up_is_a_net_worsening(self):
        result = comparar(window(5000.0, 5000.0), window(5500.0, 5200.0), "orders", "user")
        self.assertEqual(result["veredicto"], "empeoramiento neto")

    def test_changes_inside_the_tolerance_are_no_change(self):
        result = comparar(window(5000.0, 5000.0), window(5040.0, 4970.0), "orders", "user")
        self.assertEqual(result["veredicto"], "sin cambio")
        wider = comparar(window(5000.0, 5000.0), window(5400.0, 5300.0), "orders", "user", tolerancia=0.1)
        self.assertEqual(wider["veredicto"], "sin cambio")
        self.assertEqual(wider["tolerancia"], 0.1)

    def test_per_unit_change_uses_the_functional_unit_count(self):
        # Same totals, twice the orders: every per-unit value halves.
        result = comparar(window(5000.0, 5000.0, units=1000), window(5000.0, 5000.0, units=2000), "orders", "user")
        self.assertAlmostEqual(result["cambio_relativo"]["par"], -0.5)
        self.assertEqual(result["veredicto"], "optimización neta")

    def test_zero_baseline_is_undetermined(self):
        result = comparar(window(5000.0, 0.0), window(5000.0, 100.0), "orders", "user")
        self.assertIsNone(result["cambio_relativo"]["proveedor"])
        self.assertEqual(result["veredicto"], "indeterminado")

    def test_records_with_different_quantities_are_not_compared(self):
        with self.assertRaises(ValueError):
            comparar(window(1.0, 1.0), window(1.0, 1.0, magnitud="joules_package"), "orders", "user")


if __name__ == "__main__":
    unittest.main()
