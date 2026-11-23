import unittest
from pathlib import Path


class IsolatedLoadSourceTests(unittest.TestCase):
    def test_runner_does_not_read_energy_or_share_the_demo_user(self):
        text = Path(__file__).with_name("carga_aislada.py").read_text(encoding="utf-8")
        lowered = text.lower()
        self.assertNotIn("kepler", lowered)
        self.assertNotIn("prometheus", lowered)
        self.assertNotIn("joules", lowered)
        self.assertNotIn("user:password", text)
        self.assertIn("Turno", text)


if __name__ == "__main__":
    unittest.main()
