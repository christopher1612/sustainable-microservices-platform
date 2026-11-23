import unittest

if __package__:
    from .analisis_campana3 import analyze, block_differences, fisher_exact, incomplete_blocks, phase_summary, sensitivity, window_metrics
else:
    from analisis_campana3 import analyze, block_differences, fisher_exact, incomplete_blocks, phase_summary, sensitivity, window_metrics


def _window(arm, level, block, position, pair_cpu, phase="inicial", valid=True, orders=100, user_db=20.0):
    if phase == "inicial":
        ns = "ss-a" if arm == "A" else "ss-b"
    else:
        ns = "ss-b" if arm == "A" else "ss-a"
    other = "ss-b" if ns == "ss-a" else "ss-a"
    return {
        "copy": arm, "arm": arm, "phase": phase, "namespace": ns, "users": level, "level": level, "block": block,
        "position": position, "valid": valid, "tracing": False, "simultaneous": False,
        "journeys": {"orders_in_window": orders, "throughput_per_s": orders / 180, "order_latency_p50_s": 0.1,
                     "order_latency_p95_s": 0.3, "journey_latency_p50_s": 0.2},
        "counters": {
            "duration_s": 180.0, "host_cpu_s": 360.0, "rapl_j": {"package": 900.0, "dram": 90.0},
            "cpu": {
                ns: {"orders": {"cpu_s": pair_cpu * 0.5}, "user": {"cpu_s": pair_cpu * 0.5}, "user-db": {"cpu_s": user_db},
                     "front-end": {"cpu_s": 30.0}, "carts": {"cpu_s": 10.0}, "rabbitmq": {"cpu_s": 1.0},
                     "_total": {"cpu_s": pair_cpu + 70.0}},
                other: {"_total": {"cpu_s": 0.5}},
                "_missing": [],
            },
        },
        "kepler_j": {ns: {"orders": {"package": 30.0}, "user": {"package": 10.0}}},
    }


def _block(level, block, a_cpu, b_cpu, phase, valid_b=(True, True)):
    return [
        _window("A", level, block, 1, a_cpu, phase),
        _window("B", level, block, 2, b_cpu, phase, valid=valid_b[0]),
        _window("B", level, block, 3, b_cpu, phase, valid=valid_b[1]),
        _window("A", level, block, 4, a_cpu, phase),
    ]


class MetricTests(unittest.TestCase):
    def test_user_db_and_front_end_are_per_order(self):
        m = window_metrics(_window("B", 10, 1, 1, 100.0, user_db=25.0))
        self.assertAlmostEqual(m["cpu_user_db"], 0.25)
        self.assertAlmostEqual(m["cpu_front_end"], 0.30)
        self.assertAlmostEqual(m["cpu_pair"], 1.0)

    def test_pairing_is_by_arm_across_the_swap(self):
        windows = _block(10, 1, 100.0, 90.0, "inicial") + _block(10, 2, 100.0, 90.0, "intercambio")
        rows = block_differences(windows, "cpu_pair")[10]
        self.assertEqual([r["phase"] for r in rows], ["inicial", "intercambio"])
        self.assertTrue(all(abs(r["diff"] + 0.1) < 1e-12 for r in rows))


class IncompleteBlockTests(unittest.TestCase):
    def test_valid_windows_of_incomplete_blocks_are_counted(self):
        windows = _block(10, 1, 100.0, 90.0, "inicial") + _block(10, 2, 100.0, 90.0, "inicial", valid_b=(True, False))
        out = incomplete_blocks(windows)
        self.assertEqual(out["10"]["complete"], [1])
        self.assertEqual(out["10"]["incomplete"], [2])
        self.assertEqual(out["10"]["valid_windows_left_out"], 3)


class PhaseTests(unittest.TestCase):
    def test_copy_effect_is_half_the_difference_between_phases(self):
        # treatment -10, copy effect +2 (ss-b costs 2 more): B in ss-b first, then in ss-a
        windows = []
        for block in (1, 2, 3):
            windows += _block(10, block, 100.0, 92.0, "inicial")
        for block in (4, 5, 6):
            windows += _block(10, block, 102.0, 90.0, "intercambio")
        out = phase_summary(windows)["10"]
        self.assertAlmostEqual(out["inicial"]["median_diff"], -0.08)
        self.assertAlmostEqual(out["intercambio"]["median_diff"], -0.12)
        self.assertAlmostEqual(out["copy_effect"], 0.02)


class AnalyzeTests(unittest.TestCase):
    def test_analyze_reports_blocks_phases_and_extra_metrics(self):
        windows = []
        for block in range(1, 5):
            windows += _block(10, block, 100.0 + block, 90.0 + block, "inicial" if block <= 2 else "intercambio")
        points = [{"host_cores": c, "package_w": 4.0 + 3.0 * c, "source": "x"} for c in (0, 1, 2, 4)]
        out = analyze(windows, points, replicas=50, seed=1)
        self.assertIn("cpu_user_db", out["levels"][10])
        self.assertEqual(out["primary"][10]["n"], 4)
        self.assertIn("p_holm", out["primary"][10])
        self.assertEqual(out["blocks"]["10"]["valid_windows_left_out"], 0)
        self.assertIn("copy_effect", out["phases"]["10"])


class SensitivityTests(unittest.TestCase):
    def test_fisher_exact_two_sided(self):
        # reference values from the hypergeometric distribution
        self.assertAlmostEqual(fisher_exact(3, 37, 8, 32), 0.1926608, places=6)
        self.assertAlmostEqual(fisher_exact(0, 5, 5, 0), 2 / 252, places=9)
        self.assertAlmostEqual(fisher_exact(2, 2, 2, 2), 1.0)

    def test_lost_windows_are_counted_by_arm(self):
        windows = _block(10, 1, 100.0, 90.0, "inicial") + _block(10, 2, 100.0, 90.0, "inicial", valid_b=(False, False))
        out = sensitivity(windows)
        self.assertEqual(out["lost_windows"], {"A": 0, "B": 2})
        self.assertEqual(out["windows"], {"A": 4, "B": 4})
        self.assertAlmostEqual(out["lost_by_arm_fisher_p"], fisher_exact(0, 4, 2, 2))
        self.assertFalse(out["inscribed"])

    def test_all_blocks_treats_every_final_attempt_as_valid(self):
        windows = []
        for block in range(1, 7):
            windows += _block(10, block, 100.0, 90.0, "inicial", valid_b=(block != 3, True))
        out = sensitivity(windows)["all_blocks"]["10"]
        self.assertEqual(out["n"], 6)
        self.assertAlmostEqual(out["relative"], -0.1)
        self.assertEqual(block_differences(windows, "cpu_pair")[10][0]["block"], 1)
        self.assertEqual(len(block_differences(windows, "cpu_pair")[10]), 5)

    def test_analyze_reports_the_sensitivity(self):
        windows = []
        for block in range(1, 5):
            windows += _block(10, block, 100.0, 90.0, "inicial")
        points = [{"host_cores": c, "package_w": 4.0 + 3.0 * c, "source": "x"} for c in (0, 1, 2, 4)]
        out = analyze(windows, points, replicas=50, seed=1)
        self.assertEqual(out["sensitivity"]["all_blocks"]["10"]["n"], 4)


if __name__ == "__main__":
    unittest.main()
