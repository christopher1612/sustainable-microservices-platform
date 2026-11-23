import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from refactor.s5 import prueba as p

METRICS = """# TYPE request_duration_seconds histogram
request_duration_seconds_count{isWS="false",method="GET",route="catalogue",status_code="200"} 10
request_duration_seconds_count{isWS="false",method="GET",route="catalogue_id",status_code="200"} 7
request_duration_seconds_count{isWS="false",method="GET",route="health",status_code="200"} 99
"""


def registro(filas, instancia="fe-1"):
    return {"instancia": instancia, "lecturas": filas}


def lectura(t_s, clave="GET http://catalogue/catalogue", huella="h1", canonica="c1", acierto=False):
    t = int(t_s * 1_000_000)
    return {"t0_us": t, "t1_us": t + 2000, "clave": clave, "huella": huella, "huella_canonica": canonica, "acierto": acierto}


class Puras(unittest.TestCase):
    def test_brazo_en_formato_del_arnes(self):
        b = p.brazo_cache({"cache": True, "tau_s": 60})
        self.assertEqual(b["banderas"][0]["servicio"], "front-end")
        self.assertEqual(b["banderas"][0]["puerto"], 8090)
        self.assertEqual(b["banderas"][0]["cuerpo"], {"cache": True, "tau_s": 60})

    def test_lecturas_de_catalogue_sin_salud(self):
        self.assertEqual(p.lecturas_catalogue(METRICS), {"GET catalogue": 10.0, "GET catalogue_id": 7.0})

    def test_delta_omite_ceros(self):
        self.assertEqual(p.delta({"a": 1, "b": 2}, {"a": 1, "b": 5, "c": 1}), {"b": 3, "c": 1})

    def test_simulacion_de_la_especificacion(self):
        # Una clave leída cada segundo durante 10 s con τ = 4 s: fallos en 0, 4,002 → t=5 y 9,004 → t=10.
        filas = [lectura(t) for t in range(11)]
        r = p.simular(registro(filas), 4)
        self.assertEqual(r["lecturas"], 11)
        self.assertEqual(r["aciertos"], 8)
        self.assertAlmostEqual(r["h"], 8 / 11)
        self.assertEqual(r["delta"], 0.0)
        self.assertEqual(r["delta_canonica"], 0.0)

    def test_delta_distingue_la_huella_tal_cual_de_la_canonica(self):
        filas = [lectura(0, huella="a"), lectura(1, huella="b"), lectura(2, huella="a")]
        r = p.simular(registro(filas), 60)
        self.assertAlmostEqual(r["delta"], 0.5)
        self.assertEqual(r["delta_canonica"], 0.0)

    def test_los_aciertos_registrados_no_entran_en_la_simulacion(self):
        filas = [lectura(0), lectura(1, acierto=True), lectura(2)]
        self.assertEqual(len(p.lecturas_para_simular(registro(filas))), 2)

    def test_acierto_analitico(self):
        # Dos claves, 20 lecturas/s, τ = 60 s, 60 s: unos dos fallos de 1200.
        self.assertAlmostEqual(p.acierto_analitico(2, 20, 60, 60), 1 - 2 / 1200, places=4)
        self.assertIsNone(p.acierto_analitico(2, 0, 60, 60))
        self.assertLess(p.acierto_analitico(9, 20, 5, 60), p.acierto_analitico(2, 20, 5, 60))

    def test_cardinalidad(self):
        filas = [lectura(0), lectura(1), lectura(2, clave="GET http://catalogue/catalogue/x")]
        c = p.cardinalidad(registro(filas))
        self.assertEqual(c["claves_distintas"], 2)
        self.assertEqual(list(c["lecturas_por_clave"].values()), [2, 1])

    def test_manipulacion_por_viaje(self):
        medido = {"por_viaje": [{"catalogue_total": 1.0, "cache": {"aciertos": 1.0}},
                                {"catalogue_total": 0.0, "cache": {"aciertos": 2.0}},
                                {"catalogue_total": 0.0, "cache": {"aciertos": 2.0}}]}
        self.assertEqual(p.comprobar_manipulacion({"desde_viaje": 1, "catalogue_por_viaje": 0.0, "cache.aciertos": 2.0}, medido), [])
        fallos = p.comprobar_manipulacion({"catalogue_por_viaje": 0.0}, medido)
        self.assertEqual(len(fallos), 1)
        self.assertIn("catalogue_por_viaje", fallos[0])


if __name__ == "__main__":
    unittest.main()
