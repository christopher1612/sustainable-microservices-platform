import unittest

if __package__:
    from .control import delta_zonas, lado_a_lado
else:
    from control import delta_zonas, lado_a_lado


def row(pod, zone, joules, servicio="orders"):
    return {
        "namespace": "sock-shop",
        "pod": pod,
        "servicio": servicio,
        "zone": zone,
        "joules_total": joules,
        "clase": "estimacion",
    }


class ControlTests(unittest.TestCase):
    def test_zones_stay_separate_and_a_reset_is_not_a_saving(self):
        inicio = [row("orders-a", "core", 10), row("orders-a", "package", 30)]
        fin = [row("orders-a", "core", 12), row("orders-a", "package", 8)]
        deltas = delta_zonas(inicio, fin)
        by_zone = {item["zone"]: item for item in deltas}
        self.assertEqual(by_zone["core"]["joules"], 2)
        self.assertFalse(by_zone["package"]["valido"])
        self.assertNotIn("joules", by_zone["package"])
        self.assertNotIn("package+core", {item["zone"] for item in deltas})

    def test_a_missing_series_is_not_zero_and_is_recorded(self):
        inicio = [row("orders-a", "dram", 4)]
        deltas = delta_zonas(inicio, [])
        self.assertEqual(len(deltas), 1)
        self.assertFalse(deltas[0]["valido"])
        self.assertEqual(deltas[0]["motivo"], "pod_sin_lectura_final")
        self.assertNotIn("joules", deltas[0])

    def test_a_replaced_pod_leaves_a_record_on_both_sides(self):
        inicio = [row("orders-a", "package", 10)]
        fin = [row("orders-b", "package", 3)]
        deltas = delta_zonas(inicio, fin)
        self.assertEqual(
            [(item["pod"], item["valido"], item["motivo"]) for item in deltas],
            [("orders-a", False, "pod_sin_lectura_final"), ("orders-b", False, "pod_sin_lectura_inicial")],
        )

    def test_side_by_side_does_not_name_a_saving(self):
        con = [{"servicio": "orders", "zone": "core", "joules": 2, "valido": True, "clase": "estimacion"}]
        sin = [{"servicio": "orders", "zone": "core", "joules": 1, "valido": True, "clase": "estimacion"}]
        rows = lado_a_lado(con, sin)
        self.assertEqual(rows[0]["joules_con"], 2)
        self.assertEqual(rows[0]["joules_sin"], 1)
        self.assertNotIn("ahorro", rows[0])
        self.assertNotIn("recomendacion", rows[0])


if __name__ == "__main__":
    unittest.main()
