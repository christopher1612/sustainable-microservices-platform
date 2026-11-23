import unittest
from pathlib import Path


class DryGateSourceTests(unittest.TestCase):
    def test_runner_does_not_read_energy(self):
        text = Path(__file__).with_name("puerta_seca.py").read_text(encoding="utf-8").lower()
        self.assertNotIn("kepler", text)
        self.assertNotIn("prometheus", text)
        self.assertNotIn("joules", text)
        self.assertNotIn("19090", text)


if __name__ == "__main__":
    unittest.main()
