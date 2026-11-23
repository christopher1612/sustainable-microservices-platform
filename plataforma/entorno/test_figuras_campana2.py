import json
import tempfile
import unittest
from pathlib import Path

if __package__:
    from .figuras_campana2 import RAW, RECORD, main, number
else:
    from figuras_campana2 import RAW, RECORD, main, number


class NumberTests(unittest.TestCase):
    def test_spanish_decimal_comma_and_true_minus_sign(self):
        self.assertEqual(number(-19.6087, sign=True), "−19,6")
        self.assertEqual(number(16.0956, sign=True), "+16,1")
        self.assertEqual(number(5.8116, 2), "5,81")


@unittest.skipUnless(RAW.exists() and RECORD.exists(), "Campaign 2 records not present")
class FiguresFromTheRecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_main_writes_both_figures_with_the_recorded_estimates(self):
        self.assertEqual(main([str(RAW), str(RECORD), str(self.out)]), 0)
        bars = (self.out / "cpu_por_pedido_r2_campana2.svg").read_text()
        effects = (self.out / "efectos_r2_bloques_campana2.svg").read_text()
        record = json.loads(RECORD.read_text())["analisis"]["levels"]["10"]
        pair = record["cpu_pair"]
        expected = f"{number(pair['relative'] * 100, sign=True)} % [{number(pair['relative_ci95'][0] * 100, sign=True)}; {number(pair['relative_ci95'][1] * 100, sign=True)}]"
        for svg in (bars, effects):
            self.assertIn('width="159mm"', svg)
            self.assertIn(expected, svg)
        self.assertIn("5,81 ms · referencia", bars)
        self.assertEqual(effects.count("<circle"), 8 * 8)

    def test_main_leaves_the_manuscript_figures_to_campaign_3(self):
        main([str(RAW), str(RECORD), str(self.out)])
        written = sorted(path.name for path in self.out.iterdir())
        self.assertEqual(written, ["cpu_por_pedido_r2_campana2.svg", "efectos_r2_bloques_campana2.svg"])


if __name__ == "__main__":
    unittest.main()
