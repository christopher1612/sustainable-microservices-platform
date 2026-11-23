import unittest

if __package__:
    from .campana2 import (
        cpu_seconds,
        drain_reached,
        journey_stats,
        percentile,
        plan_blocks,
        queue_messages,
        restart_problems,
        sanitize_manifest,
        window_reasons,
    )
else:
    from campana2 import (
        cpu_seconds,
        drain_reached,
        journey_stats,
        percentile,
        plan_blocks,
        queue_messages,
        restart_problems,
        sanitize_manifest,
        window_reasons,
    )


class ManifestTests(unittest.TestCase):
    def test_sanitize_drops_cluster_state_and_keeps_the_spec(self):
        deploy = {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {
                "name": "orders",
                "namespace": "sock-shop",
                "uid": "x",
                "resourceVersion": "1",
                "generation": 4,
                "creationTimestamp": "t",
                "managedFields": [],
                "labels": {"name": "orders"},
                "annotations": {
                    "deployment.kubernetes.io/revision": "7",
                    "kubectl.kubernetes.io/last-applied-configuration": "{}",
                },
            },
            "spec": {
                "replicas": 1,
                "template": {
                    "metadata": {
                        "labels": {"name": "orders"},
                        "annotations": {"kubectl.kubernetes.io/restartedAt": "t", "prometheus.io/scrape": "false"},
                    },
                    "spec": {"containers": [{"name": "orders", "image": "weaveworksdemos/orders:0.4.7"}]},
                },
            },
            "status": {"replicas": 1},
        }
        clean = sanitize_manifest(deploy)
        self.assertEqual(clean["metadata"], {"name": "orders", "labels": {"name": "orders"}})
        self.assertNotIn("status", clean)
        self.assertEqual(clean["spec"]["template"]["metadata"]["annotations"], {"prometheus.io/scrape": "false"})
        self.assertEqual(clean["spec"]["template"]["spec"]["containers"][0]["image"], "weaveworksdemos/orders:0.4.7")

    def test_sanitize_service_drops_allocated_addresses_and_node_port(self):
        svc = {
            "apiVersion": "v1",
            "kind": "Service",
            "metadata": {"name": "front-end", "namespace": "sock-shop"},
            "spec": {
                "type": "NodePort",
                "clusterIP": "10.96.99.36",
                "clusterIPs": ["10.96.99.36"],
                "ports": [{"port": 80, "targetPort": 8079, "nodePort": 30001, "protocol": "TCP"}],
                "selector": {"name": "front-end"},
            },
        }
        clean = sanitize_manifest(svc)
        self.assertNotIn("clusterIP", clean["spec"])
        self.assertNotIn("clusterIPs", clean["spec"])
        self.assertEqual(clean["spec"]["ports"], [{"port": 80, "targetPort": 8079, "protocol": "TCP"}])


class PlanTests(unittest.TestCase):
    def test_blocks_are_abba_or_baab_and_seeded(self):
        plan = plan_blocks([10, 20], 3, seed=11)
        self.assertEqual(plan, plan_blocks([10, 20], 3, seed=11))
        self.assertEqual(len(plan), 2 * 3 * 4)
        blocks = {}
        for row in plan:
            blocks.setdefault((row["level"], row["block"]), []).append(row)
        self.assertEqual(len(blocks), 6)
        for rows in blocks.values():
            sequence = "".join(r["copy"] for r in sorted(rows, key=lambda r: r["position"]))
            self.assertIn(sequence, ("ABBA", "BAAB"))
            self.assertEqual({r["order"] for r in rows}, {sequence})
            self.assertEqual(len({r["id"] for r in rows}), 4)

    def test_a_block_runs_contiguously_and_rounds_cover_every_level(self):
        plan = plan_blocks([10, 20, 40], 2, seed=5)
        keys = [(r["level"], r["block"]) for r in plan]
        for i in range(0, len(keys), 4):
            self.assertEqual(len(set(keys[i : i + 4])), 1)
        first_round = {keys[i][0] for i in range(0, 12, 4)}
        self.assertEqual(first_round, {10, 20, 40})

    def test_different_seeds_change_the_draw(self):
        draws = {tuple(r["copy"] for r in plan_blocks([10, 20, 40], 4, seed=s)) for s in range(6)}
        self.assertGreater(len(draws), 1)


class CounterTests(unittest.TestCase):
    def test_cpu_seconds_sums_pods_by_service(self):
        start = {"ss-a": {"orders-1": {"service": "orders", "usage_usec": 1_000_000, "nr_throttled": 1, "throttled_usec": 0},
                          "user-1": {"service": "user", "usage_usec": 0, "nr_throttled": 0, "throttled_usec": 0}}}
        end = {"ss-a": {"orders-1": {"service": "orders", "usage_usec": 4_500_000, "nr_throttled": 3, "throttled_usec": 250_000},
                        "user-1": {"service": "user", "usage_usec": 500_000, "nr_throttled": 0, "throttled_usec": 0}}}
        row = cpu_seconds(start, end)
        self.assertEqual(row["ss-a"]["orders"], {"cpu_s": 3.5, "nr_throttled": 2, "throttled_s": 0.25})
        self.assertEqual(row["ss-a"]["user"]["cpu_s"], 0.5)
        self.assertEqual(row["ss-a"]["_total"]["cpu_s"], 4.0)
        self.assertEqual(row["_missing"], [])

    def test_cpu_seconds_flags_a_pod_that_vanished(self):
        start = {"ss-a": {"orders-1": {"service": "orders", "usage_usec": 1, "nr_throttled": 0, "throttled_usec": 0}}}
        row = cpu_seconds(start, {"ss-a": {}})
        self.assertEqual(row["_missing"], ["ss-a/orders-1"])

    def test_percentile_linear(self):
        self.assertEqual(percentile([1, 2, 3, 4], 0.5), 2.5)
        self.assertAlmostEqual(percentile(list(range(1, 101)), 0.95), 95.05)
        self.assertIsNone(percentile([], 0.5))

    def test_journey_stats_count_only_orders_closed_inside_the_window(self):
        records = [
            {"t_start": 0.0, "t_end": 9.0, "admitted": True, "order_latency_s": 0.1, "order_status": 201},
            {"t_start": 9.5, "t_end": 12.0, "admitted": True, "order_latency_s": 0.2, "order_status": 201},
            {"t_start": 12.0, "t_end": 15.0, "admitted": True, "order_latency_s": 0.4, "order_status": 201},
            {"t_start": 15.0, "t_end": 18.0, "admitted": False, "order_latency_s": 0.3, "order_status": 500},
            {"t_start": 19.0, "t_end": 21.0, "admitted": True, "order_latency_s": 0.9, "order_status": 201},
        ]
        row = journey_stats(records, 10.0, 20.0)
        self.assertEqual(row["orders_in_window"], 2)
        self.assertEqual(row["errors_total"], 1)
        self.assertEqual(row["orders_201_total"], 4)
        self.assertAlmostEqual(row["throughput_per_s"], 0.2)
        self.assertAlmostEqual(row["order_latency_p50_s"], 0.3)
        self.assertAlmostEqual(row["journey_latency_p50_s"], 2.75)


class DrainTests(unittest.TestCase):
    def test_drain_needs_an_empty_queue_and_quiet_cpu_for_the_whole_span(self):
        history = [(0, 0.5, 3), (1, 0.05, 0), (2, 0.05, 0), (5, 0.08, 0), (11, 0.02, 0)]
        self.assertTrue(drain_reached(history, threshold=0.1, quiet_s=10))
        self.assertFalse(drain_reached(history[:-1], threshold=0.1, quiet_s=10))

    def test_a_late_spike_restarts_the_quiet_span(self):
        history = [(0, 0.01, 0), (6, 0.2, 0), (8, 0.01, 0), (12, 0.01, 0)]
        self.assertFalse(drain_reached(history, threshold=0.1, quiet_s=10))

    def test_queue_messages_reads_the_management_api(self):
        self.assertEqual(queue_messages({"name": "shipping-task", "messages": 4}), 4)
        self.assertIsNone(queue_messages({"error": "Object Not Found"}))


class GuardTests(unittest.TestCase):
    def test_restart_problems_report_new_restarts_oom_and_replaced_pods(self):
        before = {"ss-a/orders-1": {"restarts": 0, "oom": False}, "jaeger/j-1": {"restarts": 2, "oom": False},
                  "kepler/k-1": {"restarts": 1, "oom": False}}
        after = {"ss-a/orders-1": {"restarts": 1, "oom": True}, "jaeger/j-1": {"restarts": 2, "oom": False},
                 "kepler/k-2": {"restarts": 0, "oom": False}}
        problems = restart_problems(before, after)
        self.assertIn("ss-a/orders-1: restarts 0->1", problems)
        self.assertIn("ss-a/orders-1: OOMKilled", problems)
        self.assertIn("kepler/k-1: gone", problems)
        self.assertNotIn("jaeger/j-1", " ".join(problems))

    def _valid(self):
        return {
            "host": {"n": 180, "on_ac_throughout": True, "no_turbo": [1], "epp": ["performance"],
                     "pkg_temp_max_c": 70.0, "freq_mean_khz": 2590000.0, "pswpin_delta": 0,
                     "pswpout_delta": 0, "mem_available_min_bytes": 2 * 2**30},
            "idle_ref": {"seconds": 60.0, "swap_pages": 1},
            "rabbit_idle_cores": {"A": 0.01, "B": 0.02},
            "standby_ratio": 0.01,
            "drain": {"ok": True},
            "restart_problems": [],
            "missing_pods": [],
            "orders_db": {"active_ok": True, "standby_ok": True},
            "journeys": {"errors_total": 0},
        }

    def test_a_clean_window_has_no_reasons(self):
        self.assertEqual(window_reasons(self._valid(), reference_freq_khz=2600000.0), [])

    def test_every_rule_is_reported(self):
        row = self._valid()
        row["host"].update(on_ac_throughout=False, no_turbo=[0, 1], epp=["balance_power"], pkg_temp_max_c=91.0,
                           freq_mean_khz=2400000.0, pswpin_delta=200, mem_available_min_bytes=2**29)
        row["rabbit_idle_cores"]["B"] = 0.2
        row["standby_ratio"] = 0.08
        row["drain"]["ok"] = False
        row["restart_problems"] = ["ss-b/user-1: OOMKilled"]
        row["orders_db"]["standby_ok"] = False
        row["journeys"]["errors_total"] = 2
        reasons = window_reasons(row, reference_freq_khz=2600000.0)
        for key in ("charger", "no_turbo", "epp", "temperature", "frequency", "swap", "mem_available",
                    "rabbitmq_idle", "standby", "drain", "restart", "orders_db", "errors"):
            self.assertTrue(any(r.startswith(key) for r in reasons), key)

    def test_background_swap_at_the_idle_rate_keeps_the_window_valid(self):
        row = self._valid()
        row["host"].update(pswpin_delta=3, pswpout_delta=60)
        self.assertEqual(window_reasons(row, reference_freq_khz=None), [])
        row["idle_ref"]["swap_pages"] = 60
        row["host"].update(pswpin_delta=40, pswpout_delta=500)
        self.assertEqual(window_reasons(row, reference_freq_khz=None), [])

    def test_swap_above_three_times_the_idle_rate_invalidates(self):
        row = self._valid()
        row["idle_ref"]["swap_pages"] = 60
        row["host"].update(pswpin_delta=41, pswpout_delta=500)
        reasons = window_reasons(row, reference_freq_khz=None)
        self.assertEqual(len(reasons), 1)
        self.assertTrue(reasons[0].startswith("swap"), reasons)

    def test_swap_above_the_fixed_cap_invalidates_even_with_a_busy_idle(self):
        row = self._valid()
        row["idle_ref"]["swap_pages"] = 60000
        row["host"].update(pswpin_delta=0, pswpout_delta=25601)
        self.assertTrue(window_reasons(row, reference_freq_khz=None)[0].startswith("swap"))

    def test_without_an_idle_reference_only_the_floor_applies(self):
        row = self._valid()
        del row["idle_ref"]
        row["host"].update(pswpin_delta=0, pswpout_delta=90)
        self.assertEqual(window_reasons(row, reference_freq_khz=None), [])
        row["host"]["pswpout_delta"] = 91
        self.assertTrue(window_reasons(row, reference_freq_khz=None)[0].startswith("swap"))

    def test_frequency_rule_waits_for_a_reference(self):
        row = self._valid()
        row["host"]["freq_mean_khz"] = 1000000.0
        self.assertEqual(window_reasons(row, reference_freq_khz=None), [])


if __name__ == "__main__":
    unittest.main()
