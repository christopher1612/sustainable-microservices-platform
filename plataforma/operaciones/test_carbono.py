"""Carbono operacional por unidad funcional (04 §4.3–§4.4) en ``diagnosticar``."""

import unittest

if __package__ and "." in __package__:
    from ..modelo.informe import informe_desde_json
    from ..modelo.observacion import ObservacionLeida, RegistroEnergia
    from ..modelo.tipos import a_json, desde_json
else:
    from modelo.informe import informe_desde_json
    from modelo.observacion import ObservacionLeida, RegistroEnergia
    from modelo.tipos import a_json, desde_json

from . import carbono
from .apoyo_pruebas import MESETA, Llamada, Sintetica
from .diagnostico import diagnosticar
from .texto import informe_legible

FACTOR = {"valor_g_kwh": 161.6, "tipo": "medio", "fuente": "CENACE 2024, p. 10", "anio": 2024, "url": "u", "origen": "operador"}


def energia(ventana, julios, dominio="package", diferencia=False, inicio=1_000_000, desbordes=0, rango=0):
    datos = {
        "ventana": ventana,
        "dominio": dominio,
        "energia_uj_inicio": 0 if diferencia else inicio,
        "energia_uj_fin": int(julios * 1e6) + (0 if diferencia else inicio) - desbordes * rango,
        "max_energy_range_uj": rango,
        "desbordes": desbordes,
    }
    if diferencia:
        datos["lectura"] = {"nivel": "anfitrion", "bordes": "diferencia", "no_registrados": ["desbordes", "max_energy_range_uj"]}
    return desde_json(RegistroEnergia, datos)


INCORPORADO = {"te_kgco2e": 308.0, "vida_util_anios": 4, "fraccion_reservada": 1, "fuente": "huella sustituta del Dell G15 5535 sin la fase de uso", "origen": "operador"}


def _con_tres_mesetas(factor=True, alpha=False, incorporado=None):
    paso = 100_000_000
    ventanas = [{"id": f"m{i}", "tramo": "meseta", "inicio_us": MESETA[0] + i * paso, "fin_us": MESETA[0] + (i + 1) * paso, "trazado": False} for i in range(3)]
    s = Sintetica(ventanas=ventanas)
    for _ in range(30):
        s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}", veces=3)])])
    s.documento["unidad_funcional"]["conteo_externo"] = [{"ventana": v["id"], "conteo": 100, "fuente": "generador"} for v in ventanas]
    for v in ventanas:
        for servicio in ("front", "orders", "user"):
            s.metrica(v["id"], servicio, 2_000_000)
    declaraciones = {}
    if factor:
        declaraciones["factor_emision"] = dict(FACTOR)
    if alpha:
        declaraciones["alpha"] = {"w_por_nucleo": 3.08, "intervalo": [3.0, 3.2], "r2": 0.99, "ventanas_calibracion": ["calibracion"], "origen": "medida"}
    if incorporado:
        declaraciones["carbono_incorporado"] = dict(incorporado)
    if declaraciones:
        s.declarar(**declaraciones)
    return s


def _leida(s, registros):
    base = s.leida()
    return ObservacionLeida(base.documento, base.spans, base.metricas, tuple(registros), None)


class EnergiaTests(unittest.TestCase):
    def test_bordes_desborde_y_diferencia(self):
        self.assertEqual(carbono.energia_de_ventana([energia("m", 10.0)], "m"), (10.0, ["package"]))
        con_dram = [energia("m", 10.0), energia("m", 1.0, dominio="dram"), energia("m", 99.0, dominio="core")]
        self.assertEqual(carbono.energia_de_ventana(con_dram, "m"), (11.0, ["dram", "package"]))
        desborde = energia("m", 10.0, inicio=995_000_000, desbordes=1, rango=1_000_000_000)
        self.assertAlmostEqual(carbono.energia_de_ventana([desborde], "m")[0], 10.0)
        self.assertEqual(carbono.energia_de_ventana([energia("m", 5.0, diferencia=True)], "m"), (5.0, ["package"]))
        self.assertEqual(carbono.energia_de_ventana([energia("m", 1.0, dominio="dram")], "m"), (None, "sin_rapl_package (m)"))

    def test_conversion_y_sensibilidad(self):
        self.assertAlmostEqual(carbono.ug_por_uf(0.4, 161.6), 0.4 * 161.6 / 3.6)
        self.assertIsNone(carbono.ug_por_uf(None, 161.6))
        filas = carbono.sensibilidad(0.4)
        self.assertEqual([f["valor_g_kwh"] for f in filas], [161.6, 335.3, 492.2, 649.2, 203.6])
        self.assertEqual(filas[0]["tipo"], "medio")


class DiagnosticoTests(unittest.TestCase):
    def test_informe_1_1_0_con_carbono(self):
        s = _con_tres_mesetas()
        informe = diagnosticar(_leida(s, [energia(f"m{i}", 40.0) for i in range(3)]), commit=None)
        self.assertEqual(informe.version, "1.1.0")
        c = informe.carbono
        self.assertEqual((c.clase_energia, c.clase_carbono, c.dominios), ("medida", "modelada", ["package"]))
        self.assertEqual(c.energia_j_uf.mediana, 0.4)
        self.assertEqual(c.potencia_w.mediana, 0.4)
        self.assertEqual(c.productividad_uf_s.mediana, 1.0)
        self.assertAlmostEqual(c.operacional_ug_uf.mediana, round(0.4 * 161.6 / 3.6, 6))
        self.assertEqual(c.sci_ug_uf, c.operacional_ug_uf)
        self.assertIsNone(c.incorporado_ug_uf)
        self.assertTrue(any(m.startswith("carbono_incorporado_no_declarado") for m in c.motivos))
        self.assertTrue(any(m.startswith("sin_dram") for m in c.motivos))
        self.assertIn("no es un puntaje SCI conforme", c.frontera)
        informe_desde_json(a_json(informe))
        self.assertIn("Carbono operacional por unidad funcional", informe_legible(informe))

    def test_m_declarado_se_informa_aparte_y_el_sci_con_y_sin_m(self):
        s = _con_tres_mesetas(incorporado=INCORPORADO)
        informe = diagnosticar(_leida(s, [energia(f"m{i}", 40.0) for i in range(3)]), commit=None)
        c = informe.carbono
        # 308 kgCO2e en 4 años: 8,78 gCO2e por hora (04 §4.4); ventanas de 100 s con 100 pedidos.
        m = 308_000 * 100 / (4 * 365.25 * 86400) / 100 * 1e6
        self.assertAlmostEqual(308_000 / (4 * 365.25 * 24), 8.78, places=2)
        self.assertAlmostEqual(c.incorporado_ug_uf, round(m, 6), places=5)
        self.assertAlmostEqual(c.sci_ug_uf.mediana, round(c.operacional_ug_uf.mediana + m, 6), places=5)
        self.assertFalse(any(x.startswith("carbono_incorporado_no_declarado") for x in c.motivos))
        self.assertTrue(any(x.startswith("carbono_incorporado_declarado") for x in c.motivos))
        texto = informe_legible(informe)
        self.assertIn("(declarado)", texto)
        self.assertIn(f"sin M {c.operacional_ug_uf.mediana} ", texto)
        informe_desde_json(a_json(informe))

    def test_m_declarado_sin_factor_no_da_sci(self):
        s = _con_tres_mesetas(factor=False, incorporado=INCORPORADO)
        c = diagnosticar(_leida(s, [energia(f"m{i}", 40.0) for i in range(3)]), commit=None).carbono
        self.assertIsNone(c.operacional_ug_uf)
        self.assertIsNone(c.sci_ug_uf)
        self.assertIsNotNone(c.incorporado_ug_uf)

    def test_declaracion_de_m_invalida(self):
        if __package__ and "." in __package__:
            from ..modelo.observacion import CarbonoIncorporado
            from ..modelo.tipos import ErrorDeValidacion
        else:
            from modelo.observacion import CarbonoIncorporado
            from modelo.tipos import ErrorDeValidacion
        for campo, valor in (("te_kgco2e", 0), ("vida_util_anios", -1), ("fraccion_reservada", 1.5)):
            with self.subTest(campo=campo), self.assertRaises(ErrorDeValidacion):
                desde_json(CarbonoIncorporado, {**INCORPORADO, campo: valor})

    def test_sin_factor_el_carbono_se_abstiene(self):
        s = _con_tres_mesetas(factor=False)
        c = diagnosticar(_leida(s, [energia(f"m{i}", 40.0) for i in range(3)]), commit=None).carbono
        self.assertIsNone(c.operacional_ug_uf)
        self.assertTrue(any(m.startswith("carbono_abstenido") for m in c.motivos))

    def test_sin_energia_el_informe_sigue_en_1_0_0(self):
        informe = diagnosticar(_con_tres_mesetas().leida(), commit=None)
        self.assertEqual(informe.version, "1.0.0")
        self.assertIsNone(informe.carbono)
        self.assertNotIn("carbono", a_json(informe))

    def test_columnas_de_prioridad_con_alpha(self):
        s = _con_tres_mesetas(alpha=True)
        informe = diagnosticar(s.leida(), commit=None)
        fila = informe.prioridad.orden[0]
        self.assertIsNotNone(fila.carbono_ug_uf)
        self.assertAlmostEqual(fila.carbono_ug_uf, round(fila.energia_j_uf * 161.6 / 3.6, 6), places=5)
        self.assertEqual(len(fila.componentes["carbono_por_factor_ug_uf"]), 5)
        self.assertIn("modelada", fila.componentes["clases"]["energia_j_uf"])
        self.assertIn("µgCO2e/UF (modelado)", informe_legible(informe))


if __name__ == "__main__":
    unittest.main()
