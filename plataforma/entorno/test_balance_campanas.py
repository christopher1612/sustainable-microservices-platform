import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

if __package__:
    from . import balance_campanas as bc
else:
    import balance_campanas as bc

from motor.balance import NET_OPTIMIZATION, SHIFT_TO_PROVIDER, peso_del_par


def window(arm, block, orders_cpu, user_cpu, orders=100, level=10, valid=True, namespace=None, other=10.0):
    """One measured window shaped like a harness row: both namespaces are in the counters."""
    namespace = namespace or ("ss-a" if arm == "A" else "ss-b")
    standby = "ss-b" if namespace == "ss-a" else "ss-a"
    own = {
        "orders": {"cpu_s": orders_cpu, "nr_throttled": 0},
        "user": {"cpu_s": user_cpu},
        "carts": {"cpu_s": other},
        "_total": {"cpu_s": orders_cpu + user_cpu + other, "throttled_s": 0.0},
    }
    idle = {"orders": {"cpu_s": 1000.0}, "user": {"cpu_s": 1000.0}, "_total": {"cpu_s": 5000.0}}
    return {
        "copy": arm,
        "namespace": namespace,
        "level": level,
        "block": block,
        "valid": valid,
        "counters": {"cpu": {"_missing": [], namespace: own, standby: idle}},
        "journeys": {"orders_in_window": orders},
    }


def block(number, a, b, level=10, valid_b=(True, True)):
    """Two windows of arm A and two of arm B; a and b are (orders_cpu, user_cpu)."""
    return [
        window("A", number, *a, level=level),
        window("B", number, *b, level=level, valid=valid_b[0]),
        window("B", number, *b, level=level, valid=valid_b[1]),
        window("A", number, *a, level=level),
    ]


# Campaign 2 shape (proxy): orders falls ~20 %, user rises ~58 %, the pair rises.
PROXY = block(1, (58.0, 50.0), (46.0, 79.0)) + block(2, (58.0, 50.0), (47.0, 78.0))
# Campaign 3 shape (native): orders and user both fall, the pair falls ~19 %.
NATIVE = block(1, (58.0, 50.0), (45.0, 43.0)) + block(2, (58.0, 50.0), (44.0, 42.0))


class PoolingTest(unittest.TestCase):
    def test_only_valid_windows_of_complete_blocks_are_pooled(self):
        windows = block(1, (10.0, 10.0), (8.0, 8.0)) + block(2, (99.0, 99.0), (1.0, 1.0), valid_b=(True, False))
        pooled = bc.pooled_windows(windows)
        self.assertEqual(pooled[10]["bloques"], [1])
        self.assertEqual(len(pooled[10]["A"]), 2)
        self.assertEqual(len(pooled[10]["B"]), 2)
        self.assertTrue(all(row["block"] == 1 for arm in ("A", "B") for row in pooled[10][arm]))

    def test_an_invalid_window_inside_a_complete_block_is_not_pooled(self):
        windows = block(1, (10.0, 10.0), (8.0, 8.0)) + [window("A", 1, 500.0, 500.0, valid=False)]
        pooled = bc.pooled_windows(windows)
        self.assertEqual(len(pooled[10]["A"]), 2)

    def test_arm_record_sums_the_window_namespace_only_and_skips_private_keys(self):
        rows = [window("A", 1, 10.0, 20.0, orders=50), window("A", 1, 30.0, 40.0, orders=70, namespace="ss-b")]
        record = bc.arm_record(rows, "A")
        self.assertEqual(record["servicios"], {"orders": 40.0, "user": 60.0, "carts": 20.0})
        self.assertEqual(record["total"], 120.0)
        self.assertEqual(record["unidades"], 120)
        self.assertEqual(record["magnitud"], "cpu_s")
        self.assertEqual(record["unidad_funcional"], "pedido completado")
        self.assertIsInstance(record["namespace"], str)
        self.assertIn("ss-a", record["namespace"])
        self.assertIn("ss-b", record["namespace"])

    def test_arm_record_is_accepted_by_peso_del_par(self):
        record = bc.arm_record(PROXY[:1] + PROXY[3:4], "A")
        weight = peso_del_par(record, "orders", "user")
        self.assertAlmostEqual(weight["por_unidad"]["par"], 108.0 / 100)
        self.assertLessEqual(weight["par"], weight["total"])


class VerdictTest(unittest.TestCase):
    def test_proxy_shaped_campaign_is_a_shift_to_the_provider(self):
        result = bc.campaign_balance(PROXY)["10"]
        self.assertEqual(result["veredicto"], SHIFT_TO_PROVIDER)
        change = result["cambio_relativo"]
        self.assertLess(change["consumidor"], 0)
        self.assertGreater(change["proveedor"], 0)
        self.assertGreater(change["par"], 0)
        self.assertEqual(result["bloques"], 2)
        self.assertEqual(result["ventanas"], {"A": 4, "B": 4})

    def test_native_shaped_campaign_is_a_net_optimization(self):
        result = bc.campaign_balance(NATIVE)["10"]
        self.assertEqual(result["veredicto"], NET_OPTIMIZATION)
        self.assertLess(result["cambio_relativo"]["par"], 0)
        self.assertEqual((result["source"], result["target"]), ("orders", "user"))

    def test_levels_are_kept_apart(self):
        windows = NATIVE + block(1, (58.0, 50.0), (46.0, 79.0), level=20)
        result = bc.campaign_balance(windows)
        self.assertEqual(result["10"]["veredicto"], NET_OPTIMIZATION)
        self.assertEqual(result["20"]["veredicto"], SHIFT_TO_PROVIDER)


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="balance-campanas-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.output = self.tmp / "balanceCampanas.json"
        self.examples = self.tmp / "ejemplos"
        self.paths = ["--salida", str(self.output), "--ejemplos", str(self.examples)]

    def run_main(self, *args):
        with redirect_stdout(io.StringIO()) as out:
            code = bc.main([*args, *self.paths])
        return code, out.getvalue()

    def test_check_passes_on_a_fresh_record_and_fails_on_a_modified_one(self):
        code, _ = self.run_main("--escribir")
        self.assertEqual(code, 0)
        for name in ("campana2", "campana3"):
            for arm in ("antes", "despues"):
                record = json.loads((self.examples / name / f"{arm}.json").read_text())
                self.assertIn("nota", record)
                peso_del_par(record, "orders", "user")
        self.assertEqual(self.run_main("--check")[0], 0)
        report = json.loads(self.output.read_text())
        report["campana3"]["10"]["veredicto"] = "otro"
        self.output.write_text(json.dumps(report))
        code, text = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("veredicto", text)

    def test_check_fails_when_an_example_file_is_modified(self):
        self.run_main("--escribir")
        path = self.examples / "campana2" / "despues.json"
        record = json.loads(path.read_text())
        record["unidades"] += 1
        path.write_text(json.dumps(record))
        self.assertEqual(self.run_main("--check")[0], 1)

    def test_check_fails_when_the_record_is_missing(self):
        self.assertEqual(self.run_main("--check")[0], 1)


if __name__ == "__main__":
    unittest.main()
