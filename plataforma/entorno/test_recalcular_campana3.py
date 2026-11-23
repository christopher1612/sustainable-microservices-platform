import json
import tempfile
import unittest
from pathlib import Path

if __package__:
    from .recalcular_campana3 import comparar, escribir, main
else:
    from recalcular_campana3 import comparar, escribir, main


class CompararTests(unittest.TestCase):
    def test_equal_records_have_no_differences(self):
        record = {"primary": {"10": {"p": 0.0078125, "hl_ci95": [0.1, 0.2]}}, "alpha": None}
        self.assertEqual(comparar(record, json.loads(json.dumps(record))), [])

    def test_float_noise_below_the_tolerance_is_accepted(self):
        self.assertEqual(comparar({"x": 1.0}, {"x": 1.0 + 1e-12}), [])

    def test_a_changed_value_is_reported_with_its_path(self):
        diffs = comparar({"primary": {"10": {"p": 0.0078}}}, {"primary": {"10": {"p": 0.0156}}})
        self.assertEqual(diffs, ["primary.10.p: 0.0078 != 0.0156"])

    def test_missing_keys_and_list_lengths_are_reported(self):
        diffs = comparar({"a": [1, 2], "b": 1}, {"a": [1], "c": 1})
        self.assertIn("a: length 2 != 1", diffs)
        self.assertIn("b: missing in the recomputation", diffs)
        self.assertIn("c: not in the record", diffs)


class MainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.raw = self.dir / "campana2.json"
        self.raw.write_text(json.dumps({"meta": {}, "steps": {}}))
        self.record = self.dir / "campana2Resultados.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_record_written_from_the_raw_data_recomputes_to_exit_0(self):
        escribir(self.raw, self.record, replicas=50, seed=7)
        saved = json.loads(self.record.read_text())
        self.assertEqual(saved["parametros"], {"replicas": 50, "seed": 7})
        self.assertEqual(main([str(self.raw), str(self.record)]), 0)

    def test_a_tampered_record_exits_1(self):
        escribir(self.raw, self.record, replicas=50, seed=7)
        saved = json.loads(self.record.read_text())
        saved["analisis"]["primary"] = {"10": {"p": 0.5}}
        self.record.write_text(json.dumps(saved))
        self.assertEqual(main([str(self.raw), str(self.record)]), 1)

    def test_check_mode_is_explicit_and_the_default(self):
        escribir(self.raw, self.record, replicas=50, seed=7)
        self.assertEqual(main(["--check", str(self.raw), str(self.record)]), 0)

    def test_usage_and_input_errors_exit_2_not_1(self):
        escribir(self.raw, self.record, replicas=50, seed=7)
        with self.assertRaises(SystemExit) as ctx:
            main(["--comprobar", str(self.raw), str(self.record)])
        self.assertEqual(ctx.exception.code, 2)
        self.assertEqual(main(["--check", str(self.dir / "no-existe.json"), str(self.record)]), 2)


if __name__ == "__main__":
    unittest.main()
