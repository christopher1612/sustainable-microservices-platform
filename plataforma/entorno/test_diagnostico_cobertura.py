import unittest

if __package__:
    from .diagnostico_cobertura import CENSO, cobertura
else:
    from diagnostico_cobertura import CENSO, cobertura


class CoberturaTests(unittest.TestCase):
    def test_edge_is_complete_only_when_every_span_has_both_tags(self):
        rows = cobertura(
            [
                {"source": "orders", "target": "user", "calls": 450, "spans_con_tamano": 450},
                {"source": "orders", "target": "carts", "calls": 150, "spans_con_tamano": 149},
            ]
        )
        self.assertEqual([row["completa"] for row in rows], [True, False])
        self.assertEqual(rows[1]["con_ambas_etiquetas"], 149)
        self.assertEqual(rows[1]["spans"], 150)

    def test_r4_keeps_the_original_call_census(self):
        self.assertEqual(CENSO["r4"], "original")
        self.assertEqual(CENSO["r2"], "r2")


if __name__ == "__main__":
    unittest.main()
