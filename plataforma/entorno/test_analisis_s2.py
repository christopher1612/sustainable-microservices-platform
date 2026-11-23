import itertools
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_s2 as s


def fuerza_bruta(ds, cola):
    obs = sum(ds)
    sumas = [sum(g * abs(d) for g, d in zip(signos, ds)) for signos in itertools.product((1, -1), repeat=len(ds))]
    if cola == "menor":
        return sum(x <= obs + 1e-12 for x in sumas) / len(sumas)
    if cola == "mayor":
        return sum(x >= obs - 1e-12 for x in sumas) / len(sumas)
    return min(1.0, 2 * min(sum(x <= obs + 1e-12 for x in sumas), sum(x >= obs - 1e-12 for x in sumas)) / len(sumas))


class Estadistica(unittest.TestCase):
    def test_p_signo_exacto_igual_a_la_enumeracion(self):
        ds = [-0.03, -0.01, 0.005, -0.02, -0.04, 0.01, -0.015, -0.025, 0.002]
        for cola in ("menor", "mayor", "bilateral"):
            self.assertAlmostEqual(s.p_signo(ds, cola), fuerza_bruta(ds, cola))
        self.assertAlmostEqual(s.p_signo(ds, "mayor", -0.05), fuerza_bruta([d + 0.05 for d in ds], "mayor"))

    def test_holm(self):
        r = s.holm({"H1": 0.001, "H2": 0.02, "H3": 0.04, "H4": 0.01})
        self.assertEqual(r["H1"], (True, 0.0125))
        self.assertEqual(r["H4"], (True, 0.05 / 3))
        self.assertEqual(r["H2"], (True, 0.025))
        self.assertEqual(r["H3"], (True, 0.05))
        r = s.holm({"H1": 0.001, "H2": 0.04, "H3": 0.03, "H4": 0.002})
        self.assertEqual((r["H3"][0], r["H2"][0]), (False, False))  # tras el primer fallo no se rechaza nada más

    def test_contrastes(self):
        def fila(v):
            return {"namespace": "ss-x", "journeys": {"orders_in_window": 1, "journey_latency_p95_s": 0.3}, "counters": {"cpu": {"ss-x": {"_total": {"cpu_s": v}}}, "rapl_j": {"package": v}},
                    "perf": {"por_pedido": {"_total": {"instructions": v}}, "por_servicio": {}}, "generator": {"rate_achieved_per_s": 1}}
        u = {"brazos": {"ref": fila(1.0), "ld": fila(0.9), "r2": fila(0.8), "r2ld": fila(0.75)}}
        c = s.contrastes(u, "cpu_namespace")
        self.assertAlmostEqual(c["agregacion"], 0.5 * (math.log(0.8) + math.log(0.75 / 0.9)))
        self.assertAlmostEqual(c["interaccion"], math.log(0.75) - math.log(0.8) - math.log(0.9))
        self.assertAlmostEqual(c["simple_agregacion"], math.log(0.8))


@unittest.skipUnless((s.SOLUCION / s.REGISTRO).is_file(), "falta el registro versionado de S2")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(s.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
