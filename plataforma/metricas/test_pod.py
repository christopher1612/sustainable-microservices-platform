import unittest

if __package__:
    from .pod import pod_rows
else:
    from pod import pod_rows


CPU = {
    "status": "success",
    "data": {
        "resultType": "vector",
        "result": [
            {
                "metric": {"namespace": "sock-shop", "pod": "orders-abc", "container": "orders"},
                "value": [10, "0.15"],
            },
            {
                "metric": {"namespace": "sock-shop", "pod": "orders-abc", "container": "POD"},
                "value": [10, "0.01"],
            },
        ],
    },
}

NET = {
    "status": "success",
    "data": {
        "resultType": "vector",
        "result": [
            {
                "metric": {"namespace": "sock-shop", "pod": "orders-abc"},
                "value": [10, "400"],
            }
        ],
    },
}


class PodMetricTests(unittest.TestCase):
    def test_cpu_rate_becomes_millicores_and_drops_the_pause_container(self):
        rows = pod_rows(CPU, {"status": "success", "data": {"result": []}})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["cpu_millicores"], 150)
        self.assertEqual(rows[0]["origen"], "prometheus")
        self.assertIsNone(rows[0]["network_bytes_per_s"])

    def test_network_stays_on_the_pod_and_is_not_an_edge_share(self):
        rows = pod_rows(CPU, NET)
        self.assertEqual(rows[0]["network_bytes_per_s"], 400)
        self.assertNotIn("target", rows[0])
        self.assertNotIn("edge", rows[0])

    def test_missing_series_is_not_zero(self):
        rows = pod_rows({"status": "success", "data": {"result": []}}, NET)
        self.assertIsNone(rows[0]["cpu_millicores"])
        self.assertEqual(rows[0]["network_bytes_per_s"], 400)


class PrometheusFormatTests(unittest.TestCase):
    def test_a_failed_query_is_not_zero_rows(self):
        error = {"status": "error", "errorType": "bad_data", "error": "parse error"}
        with self.assertRaisesRegex(ValueError, "parse error"):
            pod_rows(error, None)

    def test_a_non_finite_value_is_rejected_with_its_pod(self):
        nan = {"status": "success", "data": {"result": [{"metric": {"namespace": "n", "pod": "p"}, "value": [1, "NaN"]}]}}
        with self.assertRaisesRegex(ValueError, "p"):
            pod_rows(nan, None)

    def test_a_range_query_is_not_an_instant_vector(self):
        matrix = {"status": "success", "data": {"resultType": "matrix", "result": [{"metric": {}, "values": [[1, "1"]]}]}}
        with self.assertRaisesRegex(ValueError, "value"):
            pod_rows(None, matrix)

    def test_an_unrelated_document_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Prometheus"):
            pod_rows({"data": []}, None)


class ContainerTests(unittest.TestCase):
    def _cpu(self, *series):
        return {
            "status": "success",
            "data": {
                "result": [
                    {"metric": {"namespace": "ns", "pod": "orders-a", **labels}, "value": [1, value]}
                    for labels, value in series
                ]
            },
        }

    def test_containers_of_one_pod_add_up(self):
        rows = pod_rows(self._cpu(({"container": "orders"}, "0.200"), ({"container": "istio-proxy"}, "0.050")), None)
        self.assertEqual(rows[0]["cpu_millicores"], 250)

    def test_the_pod_level_series_is_the_total_and_is_not_added_twice(self):
        rows = pod_rows(
            self._cpu(({"container": ""}, "0.300"), ({"container": "orders"}, "0.200"), ({"container": "POD"}, "0.01")),
            None,
        )
        self.assertEqual(rows[0]["cpu_millicores"], 300)

    def test_a_repeated_container_series_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "orders-a"):
            pod_rows(self._cpu(({"container": "orders"}, "0.2"), ({"container": "orders"}, "0.1")), None)

    def test_network_series_of_one_pod_that_disagree_are_rejected(self):
        net = self._cpu(({"interface": "eth0"}, "100"), ({"interface": "eth1"}, "50"))
        with self.assertRaisesRegex(ValueError, "red"):
            pod_rows(None, net)


if __name__ == "__main__":
    unittest.main()
