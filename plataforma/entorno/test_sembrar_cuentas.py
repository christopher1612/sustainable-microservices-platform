import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import sembrar_cuentas as s


class Sembrar(unittest.TestCase):
    def test_numero_de_cuentas(self):
        self.assertEqual(s.numero_de_cuentas({"niveles": [{"nombre": "L40", "tasa": 18}, {"nombre": "L75", "tasa": 34}]}), 68)
        self.assertEqual(s.numero_de_cuentas({"niveles": [{"nombre": "S0", "sin_carga": True}]}), 40)
        self.assertEqual(s.numero_de_cuentas({"cuentas": 12, "niveles": []}, 30), 30)

    def test_registra_en_la_copia_del_plan(self):
        plan = {"copias": {"ss-x": {"nodeport": 30103}}, "niveles": [{"nombre": "L40", "tasa": 18}]}
        with tempfile.TemporaryDirectory() as d:
            ruta = Path(d) / "p.json"
            ruta.write_text(json.dumps(plan))
            with mock.patch.object(s.c, "asegurar_cuentas") as asegurar, mock.patch.object(s.c, "frente", lambda p, ns: "http://n:30103"), \
                    mock.patch.object(s.c.c2, "redis_writes") as redis:
                self.assertEqual(s.main(["--plan", str(ruta), "--copia", "ss-x"]), 0)
            asegurar.assert_called_once_with(plan, "ss-x", 40)
            redis.assert_called_once_with("ss-x")
            with self.assertRaises(SystemExit):
                s.main(["--plan", str(ruta), "--copia", "ss-a"])


if __name__ == "__main__":
    unittest.main()
