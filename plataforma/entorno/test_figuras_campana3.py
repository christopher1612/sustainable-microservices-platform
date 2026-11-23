import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from .figuras_campana2 import RAW as RAW2, RECORD as RECORD2, number
    from .figuras_campana3 import CPU_METRICS, EFFECTS, LEVELS, RAW as RAW3, RECORD as RECORD3, main
else:
    from figuras_campana2 import RAW as RAW2, RECORD as RECORD2, number
    from figuras_campana3 import CPU_METRICS, EFFECTS, LEVELS, RAW as RAW3, RECORD as RECORD3, main

SVG = "{http://www.w3.org/2000/svg}"


def interval_text(row):
    low, high = row["relative_ci95"]
    return f"{number(row['relative'] * 100, sign=True)} % [{number(low * 100, sign=True)}; {number(high * 100, sign=True)}]"


@unittest.skipUnless(all(p.exists() for p in (RAW2, RECORD2, RAW3, RECORD3)), "Campaign 2 and 3 records not present")
class FiguresFromTheRecordsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        out = Path(cls.tmp.name)
        cls.status = main([str(RAW3), str(RECORD3), str(RAW2), str(RECORD2), str(out)])
        cls.bars = (out / "cpu_por_pedido_r2.svg").read_text()
        cls.effects = (out / "efectos_r2_bloques.svg").read_text()
        cls.record3 = json.loads(RECORD3.read_text())["analisis"]
        cls.record2 = json.loads(RECORD2.read_text())["analisis"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_main_writes_two_valid_svg_at_text_width(self):
        self.assertEqual(self.status, 0)
        for svg in (self.bars, self.effects):
            root = ET.fromstring(svg)
            self.assertEqual(root.get("width"), "159mm")

    def test_bars_compare_reference_proxy_and_native_with_their_intervals(self):
        for label in ("Referencia", "R2 con proxy", "R2 nativo", "orders + user"):
            self.assertIn(label, self.bars)
        native, proxy = self.record3["levels"]["10"], self.record2["levels"]["10"]
        self.assertIn("−19,1 % [−19,8; −18,5]", self.bars)
        self.assertIn("+16,1 % [+15,4; +16,5]", self.bars)
        for metric in ("cpu_orders", "cpu_user", "cpu_pair"):
            self.assertIn(interval_text(native[metric]), self.bars)
            self.assertIn(interval_text(proxy[metric]), self.bars)
        self.assertIn("10,78 ms", self.bars)
        self.assertIn("8,77 ms", self.bars)
        self.assertIn("12,53 ms", self.bars)

    def test_bars_state_that_both_references_coincide(self):
        self.assertIn("la de la campaña 2 difiere a lo sumo un 0,1 %", self.bars)

    def test_effects_draw_one_bar_from_zero_per_metric_and_level_without_block_dots(self):
        root = ET.fromstring(self.effects)
        self.assertEqual(list(root.iter(f"{SVG}circle")), [])
        zero = float(next(e for e in root.iter(f"{SVG}line") if e.get("id") == "zero").get("x1"))
        bars = [e for e in root.iter(f"{SVG}rect") if e.get("data-series")]
        self.assertEqual(len(bars), len(EFFECTS) * len(LEVELS))
        for bar in bars:
            right = float(bar.get("x")) + float(bar.get("width"))
            self.assertAlmostEqual(right, zero, delta=0.2, msg=bar.get("data-series"))

    def test_every_estimate_and_interval_of_native_r2_is_left_of_zero(self):
        root = ET.fromstring(self.effects)
        zero = float(next(e for e in root.iter(f"{SVG}line") if e.get("id") == "zero").get("x1"))
        marks = [e for e in root.iter() if e.get("data-series")]
        self.assertTrue(any(e.get("data-series") == "cpu_pair 10" for e in marks))
        for element in marks:
            if element.tag == f"{SVG}rect":
                self.assertLess(float(element.get("x")), zero, element.get("data-series"))
            elif element.tag == f"{SVG}line":
                self.assertLess(max(float(element.get("x1")), float(element.get("x2"))), zero, element.get("data-series"))

    def test_effects_axis_has_numeric_ticks_and_metric_groups(self):
        for tick in ("−25 %", "−20 %", "−15 %", "−10 %", "−5 %", "0 %"):
            self.assertIn(f">{tick}<", self.effects)
        for group in ("Tiempo de CPU", "Energía RAPL", "Latencia de POST /orders"):
            self.assertIn(group, self.effects)

    def test_effects_label_every_level_estimate_and_the_proxy_pair(self):
        for metric, _ in EFFECTS:
            for level in LEVELS:
                self.assertIn(interval_text(self.record3["levels"][str(level)][metric]), self.effects)
        self.assertIn("−18,8 % [−19,6; −17,9]", self.effects)
        self.assertIn("+16,1 % [+15,4; +16,5]", self.effects)
        for label in ("CPU de user-db", "RAPL package", "Latencia p95 de pedido"):
            self.assertIn(label, self.effects)


if __name__ == "__main__":
    unittest.main()
