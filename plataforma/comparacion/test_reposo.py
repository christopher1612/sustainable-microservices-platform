"""Efecto de R3 en reposo en ``comparar`` (02 §2.3, 04 §4.5, enmienda E17): pareja, registro y plan de S4."""

import json
import os
import tempfile
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo.comparacion import comparacion_desde_json
    from ..modelo.tipos import ErrorDeValidacion, a_json
else:
    from modelo.comparacion import comparacion_desde_json
    from modelo.tipos import ErrorDeValidacion, a_json

from .apoyo_pruebas import R3_ID, SERVICIOS_REPOSO, lado_r3, registro, registro_plan
from .comparar import comparar
from .registro import Registro

PLAN_S4 = Path(__file__).resolve().parents[1] / "entorno" / "campana" / "s4.json"
DECLARADAS = {"sin_politicas_operacionales": "sin HPA", "asignacion_fija": "nodeSelector", "anfitrion_fijo": "perfil fijo"}
ALPHA = {"w_por_nucleo": 12.5, "intervalo": [11.0, 14.0], "r2": 0.99, "ventanas_calibracion": ["cal-1", "cal-2"], "origen": "medida"}
# Después de R3: el consumidor deja de sondear y el proveedor deja de responder; el intermediario sube un poco.
MENOS = {"seguimiento": 0.2, "envios": 0.3, "rabbitmq": 1.02}


def _comparar(a, b, **opciones):
    comparacion = comparar(a.leida(), b.leida(), commit=None, **opciones)
    comparacion_desde_json(a_json(comparacion))  # el documento es válido para el modelo
    return comparacion


def _metrica(c, id_, nivel=None):
    return next(m for m in c.efecto.metricas if m.id == id_ and (nivel is None or m.nivel == nivel))


def _reposo(factores=None):
    return {s: n * (factores or {}).get(s, 1.0) for s, n in SERVICIOS_REPOSO.items()}


class ReposoParejaTests(unittest.TestCase):
    """Una sola pareja de observaciones: descriptivo, en las ventanas de silencio."""

    def test_r3_emitida_y_su_efecto_en_reposo_descriptivo(self):
        antes, despues = lado_r3(reposo=_reposo()), lado_r3(posterior=True, reposo=_reposo(MENOS))
        c = _comparar(antes, despues, declaraciones=DECLARADAS)
        self.assertEqual(c.entradas.tratadas, [R3_ID])
        self.assertTrue(c.postcondiciones[0].cumplida)
        self.assertEqual((c.efecto.fuente, c.efecto.marcas, c.efecto.metrica_principal), ("observaciones", ["sin_replicas"], "cpu_reposo_namespace"))
        self.assertEqual(c.entradas.intervencion["metrica_principal"], "cpu_reposo_namespace")
        u = _metrica(c, "cpu_reposo_u")
        self.assertAlmostEqual(u.antes, 0.005, places=9)
        self.assertAlmostEqual(u.relativo, -0.8, places=6)
        self.assertEqual((u.nivel, u.unidad, u.clase, u.sentido), ("reposo", "núcleos (s·núcleo/s)", "medida", "descriptivo"))
        self.assertAlmostEqual(_metrica(c, "cpu_reposo_v").relativo, -0.7, places=6)
        total_antes = sum(SERVICIOS_REPOSO.values())
        total_despues = sum(_reposo(MENOS).values())
        self.assertAlmostEqual(_metrica(c, "cpu_reposo_namespace").relativo, total_despues / total_antes - 1, places=6)
        balance = [b for b in c.efecto.balance if b.nivel == "reposo"][0]
        self.assertEqual(balance.clasificacion, "optimizacion_neta")
        self.assertEqual(c.veredictos[0].efecto, "descriptivo")
        self.assertTrue(any("cpu_reposo_namespace (reposo)" in x for x in c.veredictos[0].explicacion))
        # Sin α declarado, la energía en reposo se abstiene y nunca aparece como medida.
        self.assertFalse(any(m.id.startswith("energia_reposo") for m in c.efecto.metricas))
        self.assertTrue(any(m.startswith("energia_reposo_abstenida (sin α") for m in c.efecto.motivos))

    def test_energia_en_reposo_modelada_con_alpha(self):
        antes, despues = lado_r3(reposo=_reposo()), lado_r3(posterior=True, reposo=_reposo(MENOS))
        for s in (antes, despues):
            s.declarar(alpha=dict(ALPHA))
        c = _comparar(antes, despues, declaraciones=DECLARADAS)
        e = _metrica(c, "energia_reposo_modelada")
        ns = _metrica(c, "cpu_reposo_namespace")
        self.assertEqual((e.clase, e.unidad), ("modelada", "W"))
        self.assertAlmostEqual(e.antes, 12.5 * ns.antes)
        self.assertAlmostEqual(e.relativo, ns.relativo)
        self.assertEqual(e.detalle["alpha"]["w_por_nucleo"], 12.5)
        # α calibrado en las mismas ventanas o distinto en los dos lados: abstenida.
        despues.documento["declaraciones"]["alpha"]["ventanas_calibracion"] = ["silencio"]
        c = _comparar(antes, despues, declaraciones=DECLARADAS)
        self.assertTrue(any("calibracion_en_muestra: silencio" in m for m in c.efecto.motivos))
        despues.documento["declaraciones"]["alpha"] = dict(ALPHA, w_por_nucleo=10.0)
        c = _comparar(antes, despues, declaraciones=DECLARADAS)
        self.assertTrue(any("α distinto" in m for m in c.efecto.motivos))

    def test_sin_ventanas_sin_carga_r3_queda_sin_datos(self):
        c = _comparar(lado_r3(reposo=_reposo()), lado_r3(posterior=True), declaraciones=DECLARADAS)
        self.assertEqual(c.veredictos[0].efecto, "sin_datos")
        self.assertTrue(any("después" in x and "R3" in x for x in c.veredictos[0].explicacion))

    def test_bajo_carga_el_cpu_por_unidad_funcional_es_compromiso(self):
        antes, despues = lado_r3(reposo=_reposo()), lado_r3(posterior=True, reposo=_reposo(MENOS))
        for s, cpu in ((antes, 3_000_000), (despues, 3_300_000)):
            for servicio, valor in (("front", 5_000_000), ("orders", cpu), ("user", 1_000_000), ("seguimiento", 400_000), ("envios", 300_000)):
                s.metrica("meseta", servicio, valor)
        c = _comparar(antes, despues, declaraciones=DECLARADAS)
        carga = _metrica(c, "cpu_namespace")
        self.assertEqual((carga.rol, carga.nivel), ("compromiso", None))
        self.assertGreater(carga.relativo, 0)  # sube bajo carga sin cambiar el veredicto en reposo
        self.assertEqual(_metrica(c, "cpu_reposo_namespace").rol, "efecto")
        self.assertEqual(c.veredictos[0].efecto, "descriptivo")

    def test_la_energia_no_puede_ser_la_metrica_principal_de_r3(self):
        antes, despues = lado_r3(reposo=_reposo()), lado_r3(posterior=True, reposo=_reposo(MENOS))
        with self.assertRaises(ErrorDeValidacion) as ctx:
            comparar(antes.leida(), despues.leida(), commit=None, declaraciones=DECLARADAS, metrica_principal="rapl_package")
        self.assertEqual(ctx.exception.categoria, "dato")
        c = _comparar(antes, despues, declaraciones=DECLARADAS, metrica_principal="cpu_par")
        self.assertEqual(c.efecto.metrica_principal, "cpu_reposo_par")

    def test_sin_declaraciones_de_control_no_es_atribuible(self):
        c = _comparar(lado_r3(reposo=_reposo()), lado_r3(posterior=True, reposo=_reposo(MENOS)))
        self.assertEqual(c.veredictos[0].efecto, "no_atribuible")
        self.assertTrue(any(i.startswith("anfitrion:") for i in c.veredictos[0].impedido_por))


class ReposoRegistroTests(unittest.TestCase):
    """Registro de campaña con niveles sin carga: análisis inscrito por bloque."""

    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.plan = json.loads(PLAN_S4.read_text(encoding="utf-8"))
        self.antes, self.despues = lado_r3(), lado_r3(posterior=True)
        for s in (self.antes, self.despues):
            s.documento["unidad_funcional"]["operacion"]["servicio_entrada"] = "front-end"

    def tearDown(self):
        self.carpeta.cleanup()

    def _registro(self, **opciones):
        ruta = os.path.join(self.carpeta.name, "s4.json")
        return Registro(registro_plan(ruta, self.plan, "s1000", "aviso", **opciones), "s1000", "aviso")

    def test_plan_de_s4_una_ventana_por_brazo_y_niveles_sin_carga(self):
        r = self._registro(reposo_despues=MENOS)
        self.assertEqual(r.por_brazo, 1)
        self.assertEqual(r.niveles(sin_carga=True), ["reposo"])
        self.assertEqual(r.niveles(sin_carga=False), ["L40"])
        self.assertEqual(len(r.ventanas("aviso")), 16)  # 8 bloques x 2 niveles

    def test_corroborado_en_reposo_con_el_plan_de_s4(self):
        c = _comparar(self.antes, self.despues, registro=self._registro(reposo_despues=MENOS, carga_despues={"rabbitmq": 1.05}), declaraciones=DECLARADAS)
        self.assertEqual((c.efecto.fuente, c.efecto.metrica_principal), ("registro", "cpu_reposo_namespace"))
        ns = _metrica(c, "cpu_reposo_namespace")
        self.assertEqual((ns.nivel, ns.n, ns.sentido), ("reposo", 8, "baja"))
        self.assertAlmostEqual(ns.p, 2 / 2**8)
        self.assertEqual(ns.p_holm, ns.p)  # un solo nivel sin carga
        self.assertAlmostEqual(_metrica(c, "cpu_reposo_u").relativo, -0.8, places=2)  # el ruido depende de la posición
        carga = _metrica(c, "cpu_namespace", "L40")
        self.assertEqual((carga.rol, carga.p_holm), ("compromiso", None))
        self.assertEqual(carga.sentido, "sube")
        reposo = [b for b in c.efecto.balance if b.nivel == "reposo"][0]
        self.assertEqual(reposo.clasificacion, "optimizacion_neta")
        self.assertEqual(c.veredictos[0].efecto, "corroborado")

    def test_contrario_y_no_detectado_en_reposo(self):
        c = _comparar(self.antes, self.despues, registro=self._registro(reposo_despues={"seguimiento": 1.5}), declaraciones=DECLARADAS)
        self.assertEqual(c.veredictos[0].efecto, "contrario")
        c = _comparar(self.antes, self.despues, registro=self._registro(), declaraciones=DECLARADAS)
        self.assertEqual(_metrica(c, "cpu_reposo_namespace").sentido, "sin_cambio_detectado")
        self.assertEqual(c.veredictos[0].efecto, "no_detectado")

    def test_energia_en_reposo_modelada_desde_el_registro(self):
        for s in (self.antes, self.despues):
            s.declarar(alpha=dict(ALPHA))
        c = _comparar(self.antes, self.despues, registro=self._registro(reposo_despues=MENOS), declaraciones=DECLARADAS)
        e, ns = _metrica(c, "energia_reposo_modelada"), _metrica(c, "cpu_reposo_namespace")
        self.assertEqual(e.clase, "modelada")
        self.assertAlmostEqual(e.antes, 12.5 * ns.antes)
        self.assertIsNone(e.p_holm)

    def test_registro_sin_niveles_sin_carga_deja_r3_sin_datos(self):
        ruta = registro(os.path.join(self.carpeta.name, "abba.json"))
        c = _comparar(self.antes, self.despues, registro=Registro(ruta), declaraciones=DECLARADAS)
        self.assertEqual(c.veredictos[0].efecto, "sin_datos")
        self.assertTrue(any("niveles sin carga" in m for m in c.efecto.motivos))

    def test_diseno_abba_sigue_con_dos_ventanas_por_brazo(self):
        r = Registro(registro(os.path.join(self.carpeta.name, "abba.json")))
        self.assertEqual((r.por_brazo, r.niveles(sin_carga=True), r.niveles()), (2, [], [10]))


if __name__ == "__main__":
    unittest.main()
