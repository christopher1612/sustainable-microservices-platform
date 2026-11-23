import unittest

if __package__:
    from .kepler import pod_energy_rows
else:
    from kepler import pod_energy_rows


QUERY = {
    "status": "success",
    "data": {
        "result": [
            {
                "metric": {
                    "pod_namespace": "sock-shop",
                    "pod_name": "orders-abc",
                    "node_name": "worker",
                    "zone": "core",
                },
                "value": [10, "10.5"],
            },
            {
                "metric": {
                    "pod_namespace": "sock-shop",
                    "pod_name": "orders-abc",
                    "node_name": "worker",
                    "zone": "package",
                },
                "value": [10, "12.0"],
            },
            {
                "metric": {
                    "pod_namespace": "sock-shop",
                    "pod_name": "orders-abc",
                    "node_name": "worker-2",
                    "zone": "core",
                },
                "value": [10, "3.0"],
            },
        ]
    },
}


class KeplerTests(unittest.TestCase):
    def test_zones_stay_separate_and_are_not_an_edge(self):
        rows = pod_energy_rows(QUERY)
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(row["origen"] == "kepler" for row in rows))
        self.assertTrue(all(row["clase"] == "estimacion" for row in rows))
        self.assertTrue(all("target" not in row for row in rows))
        package = [row for row in rows if row["zone"] == "package"][0]
        self.assertEqual(package["joules_total"], 12.0)

    def test_same_pod_on_two_nodes_is_not_collapsed(self):
        rows = pod_energy_rows(QUERY)
        cores = [row for row in rows if row["zone"] == "core"]
        self.assertEqual(len(cores), 2)
        self.assertEqual({row["node"] for row in cores}, {"worker", "worker-2"})

    def test_missing_query_is_empty_not_zero(self):
        self.assertEqual(pod_energy_rows({"status": "success", "data": {"result": []}}), [])


class KeplerFormatTests(unittest.TestCase):
    def test_a_sample_without_value_is_invalid_data(self):
        query = {"status": "success", "data": {"result": [{"metric": {"pod_name": "orders-abc", "zone": "package"}}]}}
        with self.assertRaisesRegex(ValueError, "orders-abc"):
            pod_energy_rows(query)

    def test_a_failed_query_is_reported(self):
        with self.assertRaisesRegex(ValueError, "timeout"):
            pod_energy_rows({"status": "error", "errorType": "timeout", "error": "query timed out"})

    def test_a_non_finite_counter_is_rejected(self):
        query = {"status": "success", "data": {"result": [{"metric": {"pod_name": "x", "zone": "dram"}, "value": [1, "NaN"]}]}}
        with self.assertRaises(ValueError):
            pod_energy_rows(query)


if __name__ == "__main__":
    unittest.main()
