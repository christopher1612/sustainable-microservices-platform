import copy
import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

if __package__:
    from . import sensibilidad_k as sk
else:
    import sensibilidad_k as sk

from motor import evaluar as engine


def edge(target, calls, bytes_=None, source="orders"):
    return {"source": source, "target": target, "calls": calls, "bytes": bytes_, "origen": "jaeger"}


# Sock Shop reference: orders -> user carries three calls per order.
STAR = [edge("carts", 150), edge("payment", 150), edge("shipping", 150), edge("user", 450)]
# Sock Shop after R2: every edge ties at 150 calls; bytes as recorded.
POST_R2 = [
    edge("carts", 150, 16950),
    edge("payment", 150, 63150),
    edge("shipping", 150, 23700),
    edge("user", 150, 91050),
]
UNIFORM = [edge("a", 100), edge("b", 100), edge("c", 100)]
# Two edges reach k = 2 together (Online Boutique shape).
TWO_HEAVY = [edge("p", 45), edge("q", 40), edge("r", 5), edge("s", 5), edge("t", 5)]


def by_edge(window):
    return {row["edge"]: row for row in window["edges"]}


def sweep_at(window, k):
    return next(step for step in window["sweep"] if step["k"] == k)


def agreement_at(window, k):
    return next(row for row in window["agreement"] if row["k"] == k)


class GridTest(unittest.TestCase):
    def test_default_grid_covers_one_to_ten_by_quarters_and_inscribed_k(self):
        grid = sk.make_grid()
        self.assertEqual(len(grid), 37)
        self.assertEqual((grid[0], grid[-1]), (1.0, 10.0))
        self.assertTrue({2, 4, 8} <= set(grid))
        self.assertEqual(list(grid), sorted(grid))


class AnalyzeWindowTest(unittest.TestCase):
    def test_star_fires_only_the_heavy_edge_up_to_its_critical_k(self):
        window = sk.analyze_window(STAR)
        self.assertEqual((window["n"], window["total_calls"]), (4, 900))
        user = by_edge(window)["orders->user"]
        self.assertEqual(user["p"], 0.5)
        self.assertEqual(user["k_critical"], 2.0)
        self.assertEqual(user["nearest_inscribed_k"], 2)
        self.assertEqual(user["margin"], 0.0)
        self.assertEqual(user["inscribed_fired"], [2])
        self.assertEqual(user["max_grid_k_fired"], 2.0)
        self.assertEqual(by_edge(window)["orders->carts"]["k_critical"], 0.6667)
        self.assertIsNone(by_edge(window)["orders->carts"]["max_grid_k_fired"])
        self.assertEqual(sweep_at(window, 1.0)["r1_r2"], ["orders->user"])
        self.assertEqual(sweep_at(window, 2.0)["r1_r2_count"], 1)
        self.assertEqual(sweep_at(window, 2.25)["r1_r2"], [])
        self.assertIsNone(sweep_at(window, 2.0)["r4"])

    def test_inscribed_firing_matches_the_unmodified_engine(self):
        window = sk.analyze_window(TWO_HEAVY)
        verdict = engine.evaluar({"aristas": TWO_HEAVY, "completo": True})
        expected = {
            f"{item['source']}->{item['target']}": item["k_superados"]
            for item in verdict["recomendaciones"]
            if item["regla"] == "R1"
        }
        got = {row["edge"]: row["inscribed_fired"] for row in window["edges"] if row["inscribed_fired"]}
        self.assertEqual(got, expected)
        self.assertEqual(engine.INSCRIBED_K, (2, 4, 8))

    def test_post_r2_ties_fire_only_at_k_one_and_r4_uses_bytes(self):
        window = sk.analyze_window(POST_R2)
        self.assertEqual({row["k_critical"] for row in window["edges"]}, {1.0})
        self.assertEqual(sweep_at(window, 1.0)["r1_r2_count"], 4)
        self.assertEqual(sweep_at(window, 1.25)["r1_r2"], [])
        user = by_edge(window)["orders->user"]
        self.assertEqual(user["k_critical_bytes"], 1.8691)
        self.assertEqual(user["inscribed_fired_bytes"], [])
        self.assertEqual(sweep_at(window, 1.75)["r4"], ["orders->user"])
        self.assertEqual(sweep_at(window, 2.0)["r4"], [])

    def test_margin_is_signed_distance_to_nearest_inscribed_k(self):
        window = sk.analyze_window(TWO_HEAVY)
        p = by_edge(window)["orders->p"]
        self.assertEqual((p["k_critical"], p["nearest_inscribed_k"], p["margin"]), (2.25, 2, 0.25))
        r = by_edge(window)["orders->r"]
        self.assertEqual((r["k_critical"], r["nearest_inscribed_k"], r["margin"]), (0.25, 2, -1.75))


class NaiveBaselineTest(unittest.TestCase):
    def test_naive_rule_picks_the_heaviest_edge(self):
        self.assertEqual(sk.naive_choice(STAR), {"candidates": ["orders->user"], "unique": True, "calls": 450})

    def test_naive_rule_has_no_unique_choice_when_edges_tie(self):
        naive = sk.naive_choice(POST_R2)
        self.assertFalse(naive["unique"])
        self.assertEqual(len(naive["candidates"]), 4)

    def test_agreement_labels_at_inscribed_k(self):
        star = sk.analyze_window(STAR)
        self.assertEqual(agreement_at(star, 2)["label"], "agree")
        self.assertEqual(agreement_at(star, 4)["label"], "engine_abstains")
        heavy = sk.analyze_window(TWO_HEAVY)
        self.assertEqual(agreement_at(heavy, 2)["label"], "naive_within_engine")
        self.assertEqual(agreement_at(heavy, 2)["engine"], ["orders->p", "orders->q"])
        uniform = sk.analyze_window(UNIFORM)
        self.assertEqual(agreement_at(uniform, 2)["label"], "engine_abstains")
        self.assertFalse(agreement_at(uniform, 2)["naive_unique"])

    def test_engine_never_abstains_at_k_one_while_naive_never_abstains(self):
        for graph in (STAR, POST_R2, UNIFORM, TWO_HEAVY):
            window = sk.analyze_window(graph)
            self.assertGreater(sweep_at(window, 1.0)["r1_r2_count"], 0)
            self.assertEqual(window["agreement_over_grid"]["naive_abstains"], 0)

    def test_label_disagree_when_engine_fires_other_edges(self):
        self.assertEqual(sk.compare_with_naive(["a->b"], ["a->c"]), "disagree")
        self.assertEqual(sk.compare_with_naive(["a->b", "a->c"], ["a->b", "a->c"]), "agree_on_tie")


class StabilityTest(unittest.TestCase):
    def test_same_graph_shape_is_stable_and_different_shape_is_not(self):
        doubled = [dict(row, calls=row["calls"] * 2) for row in STAR]
        stable = sk.stability({"w1": sk.analyze_window(STAR), "w2": sk.analyze_window(doubled)})
        self.assertTrue(stable["same_fired_set_at_every_k"])
        self.assertEqual(stable["unstable_k"], [])
        mixed = sk.stability({"w1": sk.analyze_window(STAR), "w2": sk.analyze_window(POST_R2)})
        self.assertFalse(mixed["same_fired_set_at_every_k"])
        self.assertIn(2.0, mixed["unstable_k"])
        self.assertEqual(next(r for r in mixed["inscribed"] if r["k"] == 2)["same_set"], False)
        user = next(r for r in mixed["edges"] if r["edge"] == "orders->user")
        self.assertEqual((user["k_critical_min"], user["k_critical_max"]), (1.0, 2.0))


class CompareReportsTest(unittest.TestCase):
    def test_equal_reports_have_no_differences(self):
        report = {"a": [1, {"b": 2.0}], "c": None}
        self.assertEqual(sk.compare_reports(report, copy.deepcopy(report)), [])

    def test_differences_are_reported_by_path(self):
        stored = {"a": [1, {"b": 2.0}], "c": None}
        recomputed = {"a": [1, {"b": 2.5}], "c": None, "d": 1}
        self.assertEqual(sk.compare_reports(stored, recomputed), ["$.a[1].b", "$.d"])


REAL_DATA = [sk.COVERAGE, sk.COVERAGE_SPANS, sk.CENSUS, sk.BOUTIQUE, sk.BOUTIQUE_SPANS, sk.OUTPUT]


@unittest.skipUnless(all(path.exists() for path in REAL_DATA), "recorded traces not available")
class RecordedTracesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = sk.build_report()

    def window(self, system, group, name):
        sys_ = next(s for s in self.report["systems"] if s["system"] == system)
        grp = next(g for g in sys_["groups"] if g["group"] == group)
        return grp["windows"][name]

    def test_sock_shop_reference_fires_orders_user_only_at_k_two(self):
        window = self.window("sock_shop", "original", "10")
        self.assertEqual(window["n"], 4)
        user = by_edge(window)["orders->user"]
        self.assertEqual((user["p"], user["inscribed_fired"]), (0.5, [2]))
        self.assertTrue(window["record_check"]["rules_equal"])

    def test_sock_shop_after_r2_engine_abstains_but_naive_ties(self):
        window = self.window("sock_shop", "r2", "1")
        self.assertEqual(agreement_at(window, 2)["label"], "engine_abstains")
        self.assertFalse(window["naive"]["unique"])

    def test_boutique_fires_catalog_at_two_and_four_and_nothing_at_eight(self):
        sys_ = next(s for s in self.report["systems"] if s["system"] == "online_boutique")
        windows = sys_["groups"][0]["windows"]
        self.assertEqual(len(windows), 5)
        for window in windows.values():
            self.assertEqual(window["n"], 14)
            rows = by_edge(window)
            catalog = rows["frontend->productcatalogservice"]
            self.assertTrue(0.406 <= catalog["p"] <= 0.427)
            self.assertEqual(catalog["inscribed_fired"], [2, 4])
            self.assertEqual(rows["frontend->currencyservice"]["inscribed_fired"], [2])
            self.assertEqual(agreement_at(window, 8)["engine"], [])
            self.assertTrue(window["record_check"]["rules_equal"])
        self.assertEqual(sys_["excluded"][0]["window"], "1/1")

    def test_check_mode_exits_zero_on_stored_report_and_one_on_tampered_copy(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(sk.main(["--check"]), 0)
        scratch = Path(tempfile.mkdtemp())
        try:
            tampered = scratch / "sensibilidadK.json"
            data = json.loads(sk.OUTPUT.read_text())
            data["inscribed_k"] = [2, 4]
            tampered.write_text(json.dumps(data))
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(sk.main(["--check", "--output", str(tampered)]), 1)
            self.assertIn("$.inscribed_k", out.getvalue())
        finally:
            shutil.rmtree(scratch)


if __name__ == "__main__":
    unittest.main()
