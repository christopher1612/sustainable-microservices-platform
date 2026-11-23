"""Archivo de declaraciones: el esquema publicado acepta los archivos versionados y rechaza lo que la clase rechaza."""

import copy
import json
import unittest
from pathlib import Path

from . import esquemas
from .declaraciones import DeclaracionesSistema
from .test_esquemas import acepta
from .tipos import ErrorDeValidacion, desde_json

DECLARACIONES = Path(__file__).resolve().parents[1] / "entorno" / "campana" / "declaraciones"


class DeclaracionesTests(unittest.TestCase):
    def archivos(self):
        return sorted(DECLARACIONES.glob("*.json"))

    def test_el_esquema_publicado_coincide_con_la_clase(self):
        self.assertNotIn("declaraciones", esquemas.diferencias())

    def test_los_archivos_versionados_validan_con_el_esquema_y_la_clase(self):
        self.assertLessEqual({"online-boutique.json", "sock-shop.json"}, {r.name for r in self.archivos()})
        for ruta in self.archivos():
            with self.subTest(archivo=ruta.name):
                datos = json.loads(ruta.read_text(encoding="utf-8"))
                self.assertTrue(acepta("declaraciones", datos))
                desde_json(DeclaracionesSistema, datos)

    def test_huella_canonica_declarada_y_errores_de_forma(self):
        datos = json.loads((DECLARACIONES / "sock-shop.json").read_text(encoding="utf-8"))
        self.assertEqual([(h["proveedor"], h["forma"]) for h in datos["huellas_respuesta"]], [("catalogue", "canonica")])
        for cambio in (lambda d: d["huellas_respuesta"][0].update(forma="otra"), lambda d: d.update(desconocido=1), lambda d: d["huellas_respuesta"][0].pop("evidencia")):
            mal = copy.deepcopy(datos)
            cambio(mal)
            self.assertFalse(acepta("declaraciones", mal))
            with self.assertRaises(ErrorDeValidacion):
                desde_json(DeclaracionesSistema, mal)


if __name__ == "__main__":
    unittest.main()
