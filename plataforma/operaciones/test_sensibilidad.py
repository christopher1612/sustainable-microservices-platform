"""Sensibilidad a las rejillas del catálogo (02 §2.9): conjunto de emisiones por valor, pares y línea base k/n."""

import unittest

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo.tipos import ErrorDeValidacion
else:
    from catalogo import cargar_catalogo
    from modelo.tipos import ErrorDeValidacion

from .apoyo_pruebas import Llamada, Sintetica
from .sensibilidad import recorrer, tabla

R2 = "R2|POST /orders|orders->user"


def _observacion(veces=3):
    s = Sintetica()
    for _ in range(30):
        s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}", veces=veces), Llamada("payment", "POST /pay")])])
    return s.leida()


class SensibilidadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resultado = recorrer(_observacion(), cargar_catalogo(), solo=["m_min", "phi_rep", "N_min"], pares=[("m_min", "N_min")])

    def test_valores_de_la_rejilla_y_cambios(self):
        r = self.resultado
        self.assertEqual(r["inscrito"]["emitidas"], [R2])
        m_min = next(p for p in r["parametros"] if p["id"] == "m_min")
        self.assertEqual([v["valor"] for v in m_min["valores"]], ["2", "3", "4"])
        inscrito, tres, cuatro = m_min["valores"]
        self.assertTrue(inscrito["inscrito"])
        self.assertEqual((inscrito["cambios"], tres["emitidas"]), ([], [R2]))
        self.assertEqual(cuatro["desaparecen"], [R2])
        self.assertIn({"id": R2, "de": "emitida", "a": "no_emitida"}, cuatro["cambios"])
        n_min = next(p for p in r["parametros"] if p["id"] == "N_min")
        cien = next(v for v in n_min["valores"] if v["valor"] == "100")
        self.assertEqual(cien["desaparecen"], [R2])
        self.assertIn({"id": R2, "de": "emitida", "a": "abstenida"}, cien["cambios"])

    def test_pares_sin_las_celdas_con_un_valor_inscrito(self):
        par = self.resultado["pares"][0]
        self.assertEqual(par["parametros"], ["m_min", "N_min"])
        self.assertEqual(len(par["celdas"]), 4)  # {3, 4} × {10, 100}
        celda = next(c for c in par["celdas"] if c["valores"] == {"m_min": "3", "N_min": "10"})
        self.assertEqual(celda["emitidas"], [R2])

    def test_linea_base_k_y_sin_sugerencias(self):
        base = self.resultado["linea_base_k"]
        self.assertEqual(base["inscrito"], ["2", "4", "8"])
        self.assertEqual(len(base["por_k"]), 37)
        por_k = {f["k"]: f["aristas"] for f in base["por_k"]}
        self.assertIn("orders->user", por_k["1"])
        self.assertEqual(por_k["10"], [])
        texto = tabla(self.resultado)
        self.assertIn("no sugiere valores", texto)
        self.assertNotIn("recomend", str(self.resultado).lower())

    def test_parametro_sin_rejilla(self):
        with self.assertRaises(ErrorDeValidacion):
            recorrer(_observacion(), cargar_catalogo(), solo=["D_s_min"])


if __name__ == "__main__":
    unittest.main()
