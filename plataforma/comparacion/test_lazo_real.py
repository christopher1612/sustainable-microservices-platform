"""Lazo cerrado de R2 en Sock Shop con los datos del repositorio (``comparacion.casos``).

Comprueba que ``comparar`` verifica la postcondición de R2 (de 3 llamadas ``orders → user`` por
activación a 1), que R2 deja de emitirse al rediagnosticar, y que reproduce con las mismas cifras los
efectos publicados: −19,1 % y −18,8 % del CPU del par por pedido con la realización nativa (campaña 3)
y +16,1 % con el adaptador (campaña 2), este con balance de desplazamiento hacia el proveedor. Las cifras
se comparan con igualdad exacta con los registros versionados ``campana2Resultados.json`` y
``campana3Resultados.json``, que ``recalcular_campana2`` y ``recalcular_campana3`` comprueban.
"""

import json
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo.comparacion import comparacion_desde_json
    from ..modelo.tipos import a_json
else:
    from modelo.comparacion import comparacion_desde_json
    from modelo.tipos import a_json

from .casos import CONTROLES, TRATADA, lazo_real

SOLUCION = Path(__file__).resolve().parents[2] / "documentacion" / "solucion"


def _registro(nombre):
    return json.loads((SOLUCION / nombre).read_text(encoding="utf-8"))["analisis"]


def _metricas(comparacion, id_):
    return {m.nivel: m for m in comparacion.efecto.metricas if m.id == id_}


class LazoRealTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c3 = lazo_real("campana3")
        cls.c2 = lazo_real("campana2")
        cls.resultados = {"campana2": _registro("campana2Resultados.json"), "campana3": _registro("campana3Resultados.json")}

    def test_documentos_validos(self):
        for c in (self.c2, self.c3):
            comparacion_desde_json(a_json(c))
            self.assertTrue(c.comparable.valor)

    def test_postcondicion_de_r2_de_tres_a_una_llamada(self):
        p = self.c3.postcondiciones[0]
        self.assertEqual(p.resultado_id, TRATADA)
        self.assertTrue(p.cumplida)
        m_t = p.terminos[0]
        self.assertEqual((m_t.valor, m_t.umbral, m_t.margen), ("1", "1", "0"))
        self.assertEqual(m_t.detalle, "M_t antes {3: 150}, después {1: 150} (150 transacciones)")
        self.assertEqual([t.cumple for t in p.terminos], [True, True, True])

    def test_r2_deja_de_emitirse(self):
        self.assertEqual(self.c3.lazo.deja_de_emitirse, [TRATADA])
        self.assertEqual((self.c3.lazo.sigue, self.c3.lazo.aparece), ([], []))
        transicion = next(t for t in self.c3.lazo.transiciones if t.id == TRATADA)
        self.assertEqual((transicion.antes, transicion.despues), ("emitida", "no_emitida"))

    def test_campana3_reproduce_el_efecto_publicado(self):
        publicado = self.resultados["campana3"]
        par = _metricas(self.c3, "cpu_par")
        for nivel, relativo in (("10", -0.191), ("20", -0.188)):
            fila = publicado["primary"][nivel]
            m = par[nivel]
            self.assertEqual(m.relativo, fila["relative"])
            self.assertEqual(m.ic95_relativo, fila["relative_ci95"])
            self.assertEqual((m.p, m.p_holm, m.n), (fila["p"], fila["p_holm"], fila["n"]))
            self.assertEqual(m.diferencia, fila["hl"])
            self.assertEqual(round(m.relativo, 3), relativo)
            for id_, clave in (("cpu_namespace", "cpu_namespace"), ("rapl_package", "rapl_package"), ("order_latency_p95_s", "order_latency_p95_s")):
                propia = _metricas(self.c3, id_)[nivel]
                self.assertEqual((propia.relativo, propia.p), (publicado["levels"][nivel][clave]["relative"], publicado["levels"][nivel][clave]["p"]))
        self.assertEqual([b.clasificacion for b in self.c3.efecto.balance], ["optimizacion_neta", "optimizacion_neta"])
        veredicto = self.c3.veredictos[0]
        self.assertEqual((veredicto.transformacion, veredicto.efecto), ("verificada", "corroborado"))

    def test_campana2_reproduce_el_desplazamiento_del_adaptador(self):
        publicado = self.resultados["campana2"]
        par = _metricas(self.c2, "cpu_par")
        for nivel in ("10", "20"):
            fila = publicado["primary"][nivel]
            self.assertEqual((par[nivel].relativo, par[nivel].p, par[nivel].p_holm), (fila["relative"], fila["p"], fila["p_holm"]))
        self.assertEqual(round(par["10"].relativo, 3), 0.161)
        self.assertEqual(par["10"].sentido, "sube")
        balance = {b.nivel: b for b in self.c2.efecto.balance}
        for nivel in ("10", "20"):
            self.assertEqual(balance[nivel].clasificacion, "desplazamiento")
            self.assertIn("hacia el proveedor", balance[nivel].detalle)
        self.assertEqual(self.c2.veredictos[0].efecto, "contrario")
        # El veredicto del balance heredado sobre los mismos bloques (registros sumados) dice lo mismo.
        heredado = json.loads((SOLUCION / "balanceCampanas.json").read_text(encoding="utf-8"))
        self.assertEqual(heredado["campana2"]["10"]["veredicto"], "desplazamiento hacia el proveedor")
        self.assertEqual(heredado["campana3"]["10"]["veredicto"], "optimización neta")

    def test_controles_del_registro(self):
        estados = {(c.id, c.aspecto): (c.estado, c.origen) for c in self.c3.controles}
        self.assertEqual(estados[("anfitrion", "turbo")], ("inactiva", "evidenciada"))
        self.assertEqual(estados[("anfitrion", "gobernador")], ("inactiva", "evidenciada"))
        self.assertEqual(estados[("G4", "asignacion")], ("inactiva", "declarada"))
        self.assertEqual(estados[("G3", "factor_emision")], ("inactiva", "evidenciada"))
        sin_declarar = lazo_real("campana3", controles=False)
        veredicto = sin_declarar.veredictos[0]
        self.assertEqual(veredicto.efecto, "no_atribuible")
        self.assertEqual(veredicto.impedido_por, ["G4:autoescalado (no_evaluada)", "G4:replicas (no_evaluada)", "G4:asignacion (no_evaluada)"])
        self.assertEqual(set(CONTROLES), {"sin_politicas_operacionales", "asignacion_fija"})

    def test_carbono_operacional_de_la_campana3(self):
        carbono = self.c3.efecto.carbono
        self.assertEqual((carbono["estado"], carbono["clase_carbono"], carbono["atribuible_al_diseno"]), ("calculado", "modelada", True))
        self.assertEqual(carbono["factor"]["valor_g_kwh"], 161.6)
        fila = carbono["niveles"]["10"]
        self.assertAlmostEqual(fila["delta_operacional_ug_uf"], fila["delta_energia_j_uf"] * 161.6 / 3.6)
        self.assertLess(fila["delta_operacional_ug_uf"], 0)
        self.assertIsNone(carbono["incorporado_ug_uf"])

    def test_razon_logaritmica_da_el_mismo_signo(self):
        c = lazo_real("campana3", estimador="razon_logaritmica")
        par = _metricas(c, "cpu_par")
        for nivel in ("10", "20"):
            self.assertTrue(-0.20 < par[nivel].relativo < -0.18, par[nivel].relativo)
        self.assertEqual(c.veredictos[0].efecto, "corroborado")


if __name__ == "__main__":
    unittest.main()
