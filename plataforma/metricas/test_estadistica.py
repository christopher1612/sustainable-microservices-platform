import unittest

if __package__:
    from .estadistica import (
        bootstrap_joint,
        cliff_delta,
        hodges_lehmann,
        holm,
        linear_fit,
        magnitud_cliff,
        mann_whitney,
        normal_quantile,
        quadratic_fit,
        resumen,
        wilcoxon_signed_rank,
    )
else:
    from estadistica import (
        bootstrap_joint,
        cliff_delta,
        hodges_lehmann,
        holm,
        linear_fit,
        magnitud_cliff,
        mann_whitney,
        normal_quantile,
        quadratic_fit,
        resumen,
        wilcoxon_signed_rank,
    )


class StatisticsTests(unittest.TestCase):
    def test_resumen_quartiles_on_ten_sorted_values(self):
        row = resumen([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        self.assertEqual(row["n"], 10)
        self.assertEqual(row["mediana"], 5.5)
        self.assertEqual(row["q1"], 3)
        self.assertEqual(row["q3"], 8)
        self.assertEqual(row["iqr"], 5)
        self.assertEqual(row["min"], 1)
        self.assertEqual(row["max"], 10)

    def test_identical_samples_have_null_effect(self):
        sample = [2.0, 2.0, 3.0, 4.0, 5.0, 5.0, 6.0, 7.0, 8.0, 9.0]
        delta = cliff_delta(sample, sample)
        u, p = mann_whitney(sample, sample)
        self.assertEqual(delta, 0.0)
        self.assertEqual(magnitud_cliff(delta), "despreciable")
        self.assertEqual(u, 50.0)
        self.assertGreater(p, 0.9)

    def test_complete_separation_is_a_large_negative_delta(self):
        original = [10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
        r2 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        delta = cliff_delta(original, r2)
        u, p = mann_whitney(original, r2)
        self.assertEqual(delta, 1.0)
        self.assertEqual(magnitud_cliff(delta), "grande")
        self.assertEqual(u, 100.0)
        self.assertLess(p, 0.001)

    def test_romano_thresholds(self):
        self.assertEqual(magnitud_cliff(0.10), "despreciable")
        self.assertEqual(magnitud_cliff(0.20), "pequeno")
        self.assertEqual(magnitud_cliff(0.40), "mediano")
        self.assertEqual(magnitud_cliff(-0.50), "grande")



class PairedTests(unittest.TestCase):
    # Hollander and Wolfe depression data; R documents V = 40 and the exact p.
    X = [1.83, 0.50, 1.62, 2.48, 1.68, 1.88, 1.55, 3.06, 1.30]
    Y = [0.878, 0.647, 0.598, 2.05, 1.06, 1.29, 1.06, 3.14, 1.29]

    def test_wilcoxon_textbook_example_is_exact(self):
        diffs = [x - y for x, y in zip(self.X, self.Y)]
        row = wilcoxon_signed_rank(diffs)
        self.assertEqual(row["n"], 9)
        self.assertEqual(row["w_plus"], 40)
        # 10 of 512 sign patterns reach W+ >= 40; two-sided doubles it.
        self.assertAlmostEqual(row["p"], 20 / 512, places=12)

    def test_wilcoxon_all_positive_ten_blocks(self):
        row = wilcoxon_signed_rank([float(i) for i in range(1, 11)])
        self.assertAlmostEqual(row["p"], 2 / 1024, places=12)

    def test_wilcoxon_drops_zero_differences(self):
        row = wilcoxon_signed_rank([0.0, 1.0, 2.0])
        self.assertEqual(row["n"], 2)
        self.assertEqual(row["zeros"], 1)
        self.assertAlmostEqual(row["p"], 0.5, places=12)

    def test_wilcoxon_ties_use_the_exact_conditional_distribution(self):
        # Ranks 1.5, 1.5, 3, 4; W+ = 6; 6 of 16 patterns reach W+ >= 6.
        row = wilcoxon_signed_rank([1.0, 1.0, 2.0, -3.0])
        self.assertEqual(row["w_plus"], 6)
        self.assertAlmostEqual(row["p"], 0.75, places=12)

    def test_wilcoxon_without_nonzero_differences_is_not_evidence(self):
        row = wilcoxon_signed_rank([0.0, 0.0])
        self.assertEqual(row["n"], 0)
        self.assertEqual(row["p"], 1.0)

    def test_wilcoxon_is_symmetric_in_sign(self):
        diffs = [0.3, -1.2, 2.5, 0.7, 1.1, -0.4]
        self.assertAlmostEqual(
            wilcoxon_signed_rank(diffs)["p"],
            wilcoxon_signed_rank([-d for d in diffs])["p"],
            places=12,
        )

    def test_hodges_lehmann_small_walsh_median(self):
        # Walsh averages of 1, 2, 3: 1, 1.5, 2, 2, 2.5, 3.
        row = hodges_lehmann([1.0, 2.0, 3.0])
        self.assertEqual(row["estimate"], 2.0)

    def test_hodges_lehmann_interval_for_ten_blocks(self):
        # n = 10: P(T+ <= 8) = 25/1024, so the bounds are the 9th and 47th
        # of the 55 Walsh averages: sums 6 and 16, averages 3 and 8.
        row = hodges_lehmann([float(i) for i in range(1, 11)])
        self.assertEqual(row["estimate"], 5.5)
        self.assertEqual(row["ci"], [3.0, 8.0])
        self.assertAlmostEqual(row["confidence"], 1 - 50 / 1024, places=12)

    def test_hodges_lehmann_has_no_95_interval_with_five_blocks(self):
        row = hodges_lehmann([1.0, 2.0, 3.0, 4.0, 5.0])
        self.assertIsNone(row["ci"])

    def test_holm_adjusts_and_keeps_order(self):
        adjusted = holm([0.01, 0.04, 0.03])
        for got, want in zip(adjusted, [0.03, 0.06, 0.06]):
            self.assertAlmostEqual(got, want, places=12)

    def test_holm_caps_at_one(self):
        self.assertEqual(holm([0.6, 0.9]), [1.0, 1.0])

    def test_linear_fit_exact_line(self):
        row = linear_fit([0, 1, 2, 3], [1, 3, 5, 7])
        self.assertAlmostEqual(row["intercept"], 1.0)
        self.assertAlmostEqual(row["slope"], 2.0)
        self.assertAlmostEqual(row["r2"], 1.0)

    def test_linear_fit_hand_computed(self):
        row = linear_fit([1, 2, 3, 4], [2, 4, 5, 4])
        self.assertAlmostEqual(row["slope"], 0.7)
        self.assertAlmostEqual(row["intercept"], 2.0)
        self.assertAlmostEqual(row["r2"], 1 - 2.3 / 4.75)
        for got, want in zip(row["residuals"], [-0.7, 0.6, 0.9, -0.8]):
            self.assertAlmostEqual(got, want)

    def test_quadratic_fit_recovers_curvature(self):
        row = quadratic_fit([0, 1, 2, 3], [1, 2, 5, 10])
        self.assertAlmostEqual(row["a"], 1.0)
        self.assertAlmostEqual(row["b"], 0.0)
        self.assertAlmostEqual(row["c"], 1.0)

    def test_normal_quantile(self):
        self.assertAlmostEqual(normal_quantile(0.975), 1.959964, places=5)
        self.assertAlmostEqual(normal_quantile(0.8), 0.841621, places=5)
        self.assertAlmostEqual(normal_quantile(0.5), 0.0, places=9)

    def test_bootstrap_keeps_pairs_together(self):
        pairs = [(1.0, 1.0), (2.0, 2.0), (7.0, 7.0)]
        row = bootstrap_joint(
            [pairs], lambda rows: sum(a - b for a, b in rows) / len(rows), replicas=500, seed=3
        )
        self.assertEqual(row["ci"], [0.0, 0.0])

    def test_bootstrap_joint_resamples_groups_independently_and_is_seeded(self):
        blocks = [1.0, 2.0, 3.0, 4.0]
        points = [10.0, 11.0, 12.0]

        def statistic(first, second):
            return (sum(first) / len(first)) * (sum(second) / len(second))

        one = bootstrap_joint([blocks, points], statistic, replicas=2000, seed=7)
        two = bootstrap_joint([blocks, points], statistic, replicas=2000, seed=7)
        self.assertEqual(one, two)
        self.assertAlmostEqual(one["estimate"], 2.5 * 11.0)
        self.assertLess(one["ci"][0], one["estimate"])
        self.assertGreater(one["ci"][1], one["estimate"])
        self.assertGreaterEqual(one["ci"][0], 1.0 * 10.0)
        self.assertLessEqual(one["ci"][1], 4.0 * 12.0)

    def test_bootstrap_skips_degenerate_resamples(self):
        row = bootstrap_joint(
            [[1.0, 2.0, 3.0]], lambda rows: None if len(set(rows)) < 2 else max(rows), replicas=400, seed=1
        )
        self.assertGreater(row["skipped"], 0)
        self.assertGreaterEqual(row["ci"][0], 2.0)


if __name__ == "__main__":
    unittest.main()
