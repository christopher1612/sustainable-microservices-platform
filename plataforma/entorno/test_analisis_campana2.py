import unittest

if __package__:
    from .analisis_campana2 import (
        analyze,
        block_differences,
        calibrate_alpha,
        delta_energy,
        paired_summary,
        sample_size,
        window_metrics,
    )
else:
    from analisis_campana2 import (
        analyze,
        block_differences,
        calibrate_alpha,
        delta_energy,
        paired_summary,
        sample_size,
        window_metrics,
    )


def _window(copy, level, block, position, pair_cpu, orders=100, valid=True, package=900.0):
    ns = "ss-a" if copy == "A" else "ss-b"
    other = "ss-b" if copy == "A" else "ss-a"
    return {
        "copy": copy,
        "namespace": ns,
        "users": level,
        "level": level,
        "block": block,
        "position": position,
        "valid": valid,
        "tracing": False,
        "simultaneous": False,
        "journeys": {"orders_in_window": orders, "throughput_per_s": orders / 180, "order_latency_p50_s": 0.1,
                     "order_latency_p95_s": 0.3, "errors_total": 0},
        "counters": {
            "duration_s": 180.0,
            "host_cpu_s": 360.0,
            "rapl_j": {"package": package, "dram": 90.0},
            "cpu": {
                ns: {"orders": {"cpu_s": pair_cpu * 0.75}, "user": {"cpu_s": pair_cpu * 0.25}, "carts": {"cpu_s": 10.0},
                     "rabbitmq": {"cpu_s": 1.0}, "_total": {"cpu_s": pair_cpu + 40.0}},
                other: {"_total": {"cpu_s": 0.5}},
            },
        },
        "kepler_j": {ns: {"orders": {"package": 30.0}, "user": {"package": 10.0}}},
    }


class MetricTests(unittest.TestCase):
    def test_window_metrics_are_per_order(self):
        row = window_metrics(_window("A", 20, 1, 1, pair_cpu=20.0, orders=100))
        self.assertAlmostEqual(row["cpu_pair"], 0.2)
        self.assertAlmostEqual(row["cpu_orders"], 0.15)
        self.assertAlmostEqual(row["cpu_user"], 0.05)
        self.assertAlmostEqual(row["cpu_namespace"], 0.6)
        self.assertAlmostEqual(row["cpu_carts"], 0.1)
        self.assertAlmostEqual(row["cpu_rabbitmq"], 0.01)
        self.assertAlmostEqual(row["cpu_standby"], 0.005)
        self.assertAlmostEqual(row["rapl_package"], 9.0)
        self.assertAlmostEqual(row["rapl_dram"], 0.9)
        self.assertAlmostEqual(row["kepler_orders"], 0.3)
        self.assertAlmostEqual(row["kepler_pair"], 0.4)
        self.assertAlmostEqual(row["host_cores"], 2.0)
        self.assertAlmostEqual(row["package_w"], 5.0)
        self.assertAlmostEqual(row["order_latency_p95_s"], 0.3)

    def test_block_differences_use_means_of_two_windows(self):
        windows = [
            _window("A", 20, 1, 1, 20.0), _window("B", 20, 1, 2, 18.0),
            _window("B", 20, 1, 3, 16.0), _window("A", 20, 1, 4, 22.0),
            # block 2 is incomplete (an invalid B) and must be dropped
            _window("B", 20, 2, 1, 15.0), _window("A", 20, 2, 2, 20.0),
            _window("A", 20, 2, 3, 20.0), _window("B", 20, 2, 4, 15.0, valid=False),
        ]
        rows = block_differences(windows, "cpu_pair")
        self.assertEqual(list(rows), [20])
        self.assertEqual(len(rows[20]), 1)
        self.assertAlmostEqual(rows[20][0]["a"], 0.21)
        self.assertAlmostEqual(rows[20][0]["b"], 0.17)
        self.assertAlmostEqual(rows[20][0]["diff"], -0.04)

    def test_paired_summary_reports_relative_effect_on_the_median_of_a(self):
        row = paired_summary([-1.0, -2.0, -3.0], [10.0, 20.0, 30.0])
        self.assertEqual(row["hl"], -2.0)
        self.assertAlmostEqual(row["relative"], -0.1)
        self.assertEqual(row["n"], 3)
        self.assertAlmostEqual(row["p"], 0.25)


class AlphaTests(unittest.TestCase):
    def test_linear_calibration(self):
        points = [{"host_cores": c, "package_w": 5.0 + 3.0 * c} for c in (0.5, 1, 2, 4, 6)]
        row = calibrate_alpha(points, levels_cores={10: 1.0, 40: 4.0}, replicas=300, seed=1)
        self.assertAlmostEqual(row["alpha_w_per_core"], 3.0)
        self.assertAlmostEqual(row["p0_w"], 5.0)
        self.assertAlmostEqual(row["r2"], 1.0)
        self.assertFalse(row["nonlinear"])
        self.assertAlmostEqual(row["local_alpha"][10], 3.0)

    def test_curved_calibration_is_flagged_and_uses_local_slopes(self):
        points = [{"host_cores": c, "package_w": 5.0 + 3.0 * c + 0.5 * c * c + e}
                  for c, e in ((0.5, 0.01), (1, -0.02), (2, 0.02), (3, -0.01), (4, 0.01), (6, -0.02))]
        row = calibrate_alpha(points, levels_cores={10: 1.0, 40: 4.0}, replicas=300, seed=1)
        self.assertTrue(row["nonlinear"])
        self.assertAlmostEqual(row["local_alpha"][10], 4.0, places=1)
        self.assertAlmostEqual(row["local_alpha"][40], 7.0, places=1)

    def test_delta_energy_joint_bootstrap_collapses_on_exact_inputs(self):
        points = [{"host_cores": c, "package_w": 5.0 + 3.0 * c} for c in (0.5, 1, 2, 4, 6)]
        row = delta_energy([-0.02] * 6, points, local_at=None, replicas=200, seed=2)
        self.assertAlmostEqual(row["estimate_j_per_order"], -0.06)
        self.assertAlmostEqual(row["ci"][0], -0.06)
        self.assertAlmostEqual(row["ci"][1], -0.06)


class PlanningTests(unittest.TestCase):
    def test_sample_size_from_relative_spread(self):
        # ((1.95996 + 0.84162) * 0.05 / 0.05)^2 / 0.955 = 8.22 -> 9 blocks.
        self.assertEqual(sample_size(0.05, effect=0.05, alpha=0.05, power=0.8), 9)

    def test_sample_size_never_below_the_exact_wilcoxon_floor(self):
        # 2 / 2^n <= 0.05 / 3 needs n >= 7.
        self.assertEqual(sample_size(0.001, effect=0.05, alpha=0.05 / 3, power=0.8), 7)


class AnalyzeTests(unittest.TestCase):
    def test_analyze_applies_holm_across_levels_and_reports_both_energy_scopes(self):
        windows = []
        for level in (10, 20):
            for block in range(1, 7):
                a = 20.0 + block
                windows += [_window("A", level, block, 1, a), _window("B", level, block, 2, a * 0.9),
                            _window("B", level, block, 3, a * 0.9), _window("A", level, block, 4, a)]
        points = [{"host_cores": c, "package_w": 5.0 + 3.0 * c} for c in (0.5, 1, 2, 4, 6)]
        row = analyze(windows, points, replicas=200, seed=3)
        primary = row["primary"]
        self.assertEqual(sorted(primary), [10, 20])
        self.assertAlmostEqual(primary[10]["p"], 2 / 64)
        self.assertAlmostEqual(primary[10]["p_holm"], 2 * 2 / 64)
        self.assertLess(primary[20]["relative"], 0)
        self.assertIn("pair", row["delta_energy"][10])
        self.assertIn("namespace", row["delta_energy"][10])
        self.assertIn("cpu_namespace", row["levels"][10])
        self.assertIn("rapl_package", row["levels"][10])


if __name__ == "__main__":
    unittest.main()
