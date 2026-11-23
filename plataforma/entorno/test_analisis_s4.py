import gzip
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_s4 as s

DURACION = 180.0
PEDIDOS = 3240
ALFA = 3.0
F = {"aviso": 0, "s1000": 1, "s200": 5, "s50": 20}
POSICION = {"aviso": 1, "s1000": 2, "s200": 3, "s50": 4}
CUBETA = {"aviso": "1", "s1000": "500", "s200": "100", "s50": "50"}


def fila(nivel, bloque, brazo, valida=True, retry_of=None, ruido=0.0):
    f = F[brazo]
    if nivel == "reposo":
        par = (0.0005 + 0.0007 * f) * DURACION  # 0,7 CPU-ms por sondeo
        rabbit = 0.030 * DURACION
        resto = (0.010 + ruido) * DURACION
        pedidos, cambios, retraso = 0, 0, 0
    else:
        par = (0.040 if brazo == "aviso" else 0.035 + 0.0007 * f) * DURACION
        rabbit = (0.060 if brazo == "aviso" else 0.040) * DURACION
        resto = (1.0 + ruido) * DURACION
        pedidos, cambios = PEDIDOS, PEDIDOS
        retraso = 1.0 if brazo == "aviso" else 1000 / f / 2
    total = par + rabbit + resto
    delta = {"cambios_aplicados": cambios, "retraso_suma_ms": retraso * cambios, "sondeos": f * DURACION, "sondeos_sin_cambio": f * DURACION,
             f"retraso_hist.{CUBETA[brazo]}": cambios}
    return {"level": nivel, "block": bloque, "arm": brazo, "position": POSICION[brazo], "namespace": "ss-x", "valid": valida, "retry_of": retry_of,
            "idle_level": nivel == "reposo", "reasons": [] if valida else ["regla de prueba"],
            "counters": {"duration_s": DURACION, "rapl_j": {"package": (20 + ALFA * total / DURACION) * DURACION},
                         "cpu": {"ss-x": {"_total": {"cpu_s": total}, "seguimiento": {"cpu_s": par * 0.6}, "envios": {"cpu_s": par * 0.4},
                                          "rabbitmq": {"cpu_s": rabbit}}}},
            "journeys": {"orders_in_window": pedidos}, "generator": {"rate_achieved_per_s": pedidos / DURACION},
            "structural": {"diferencias": {"seguimiento": {"delta": delta, "por_pedido": {k: v / pedidos for k, v in delta.items()} if pedidos else None,
                                                           "por_segundo": {k: v / DURACION for k, v in delta.items()}},
                                           "envios": {"delta": {"consultas": f * DURACION}, "por_pedido": None, "por_segundo": {"consultas": f}}}}}


def paso(*intentos):
    return {"type": "window", "attempts": list(intentos), "final": True, "valid": intentos[-1]["valid"]}


def registro(bloques=8, invalida=None):
    pasos = {"pre": {"type": "preconditions"}}
    for b in range(1, bloques + 1):
        for nivel in s.NIVELES:
            for brazo in s.BRAZOS:
                valida = (nivel, b, brazo) != invalida
                pasos[f"p-{nivel}-b{b}-{brazo}"] = paso(fila(nivel, b, brazo, valida, ruido=0.001 * ((b * 7) % 5)))
    if invalida:
        nivel, b, _ = invalida
        for brazo in s.BRAZOS:
            pasos[f"p-{nivel}-b{bloques + 1}-{brazo}"] = paso(fila(nivel, bloques + 1, brazo, retry_of=b))
    pasos["cal"] = {"type": "calibration", "final": True,
                    "points": [{"synthetic_cores": c, "host_cores": 0.3 + c, "package_w": 20 + ALFA * (0.3 + c)} for c in (0, 1, 2, 4)]}
    return {"meta": {"plan_sha256": "x", "precondiciones": [{"valores": {"kernel": "k"}}]}, "steps": pasos}


class Funciones(unittest.TestCase):
    def test_ultimo_intento_valido(self):
        a, b = fila("L40", 1, "aviso"), fila("L40", 1, "aviso", valida=False)
        self.assertIs(s.ventanas({"steps": {"x": paso(a, b)}})[0], a)

    def test_repeticion_sustituye_a_la_unidad_incompleta(self):
        completas, descartadas = s.unidades(registro(3, invalida=("L40", 2, "s200")))
        self.assertEqual(sorted((u["nivel"], u["original"]) for u in completas), sorted((n, b) for n in s.NIVELES for b in (1, 2, 3)))
        self.assertEqual([(d["nivel"], d["bloque"], d["sustituida"]) for d in descartadas], [("L40", 2, True)])

    def test_pendiente_por_unidad(self):
        completas, _ = s.unidades(registro(1))
        u = s.de_nivel(completas, "reposo")[0]
        self.assertAlmostEqual(s.pendiente_unidad(u, "cpu_par"), 0.0007)


class Analisis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        (Path(cls.dir.name) / s.REGISTRO).write_bytes(gzip.compress(json.dumps(registro(8, invalida=("reposo", 3, "s50"))).encode()))
        cls.r = s.analizar(cls.dir.name, replicas=100, contraste=None)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_hipotesis(self):
        h = self.r["hipotesis"]
        self.assertEqual(self.r["unidades"]["por_nivel"], {"reposo": 8, "L40": 8})
        self.assertTrue(h["H1"]["metricas"]["cpu_namespace"]["rechaza"])
        self.assertAlmostEqual(h["H1"]["metricas"]["cpu_par"]["hl"], 0.7, places=6)
        self.assertTrue(h["H2"]["metricas"]["cpu_namespace"]["rechaza"])
        self.assertGreater(h["H3"]["metricas"]["cpu_namespace"]["hl_relativo"], 0)
        self.assertAlmostEqual(self.r["p_principal"]["H1"], 1 / 256, places=5)

    def test_energia_y_cruce(self):
        self.assertAlmostEqual(self.r["alfa"]["w_por_nucleo"], ALFA)
        self.assertAlmostEqual(self.r["energia_reposo_modelada"]["par"]["s1000_vs_aviso"]["delta_p_mw"], ALFA * 0.7, places=2)
        cruce = self.r["punto_de_cruce"]
        c_aviso = ((0.040 + 0.060) - (0.0005 + 0.030)) / (PEDIDOS / DURACION)
        self.assertAlmostEqual(cruce["c_aviso_cpu_ms_por_cambio"], c_aviso * 1000, places=4)
        self.assertAlmostEqual(cruce["por_frecuencia"]["s1000"]["lambda_estrella_por_s"], 0.0007 / c_aviso, places=3)
        self.assertEqual(self.r["alfa_contraste"]["e1"]["w_por_nucleo"], None)

    def test_obsolescencia(self):
        o = self.r["obsolescencia_L40"]
        self.assertAlmostEqual(o["s1000"]["retraso_medio_ms_mediana"], 500.0)
        self.assertAlmostEqual(o["aviso"]["retraso_medio_ms_mediana"], 1.0)
        self.assertEqual(o["s200"]["cubeta_p50_ms"], "100")

    def test_main_y_check(self):
        salida = Path(self.dir.name) / "r.json"
        args = ["--registros", self.dir.name, "--salida", str(salida), "--replicas", "50", "--contraste", self.dir.name]
        self.assertEqual(s.main(args), 0)
        self.assertEqual(s.main(args + ["--check"]), 0)


@unittest.skipUnless((s.SOLUCION / s.REGISTRO).is_file(), "falta el registro versionado de S4")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(s.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
