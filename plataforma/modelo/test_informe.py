import tempfile
import unittest
from pathlib import Path

from .apoyo_pruebas import informe_minimo, resultado
from .informe import escribir_informe, informe_desde_json, leer_informe
from .tipos import ErrorDeValidacion, a_json


class InformeTests(unittest.TestCase):
    def _rechazo(self, datos):
        with self.assertRaises(ErrorDeValidacion) as ctx:
            informe_desde_json(datos)
        return ctx.exception

    def test_informe_sin_candidatos_es_valido_y_se_escribe_igual(self):
        informe = informe_desde_json(informe_minimo())
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "informe.json"
            primera = escribir_informe(ruta, informe)
            self.assertEqual(escribir_informe(ruta, leer_informe(ruta)), primera)
        self.assertEqual(a_json(informe), informe_minimo())

    def test_escribir_valida_lo_construido_a_mano(self):
        from dataclasses import replace

        informe = informe_desde_json(informe_minimo())
        roto = replace(informe, calidad=None)
        with tempfile.TemporaryDirectory() as carpeta:
            with self.assertRaises(ErrorDeValidacion):
                escribir_informe(Path(carpeta) / "informe.json", roto)
            self.assertFalse((Path(carpeta) / "informe.json").exists())

    def test_no_evaluable_no_lleva_resultados(self):
        informe_desde_json(informe_minimo(evaluable=False))
        datos = informe_minimo(evaluable=False) | {"resultados": []}
        self.assertEqual(self._rechazo(datos).campo, "resultados")

    def test_no_evaluable_dice_por_que(self):
        datos = informe_minimo(evaluable=False)
        datos["evaluable"]["motivos"] = []
        self.assertEqual(self._rechazo(datos).campo, "evaluable.motivos")

    def test_evaluable_declara_sus_conteos(self):
        datos = informe_minimo()
        del datos["calidad"]
        self.assertEqual(self._rechazo(datos).campo, "calidad")

    def test_estados_de_un_resultado(self):
        casos = {
            "no_emitida sin término falso": resultado("no_emitida"),
            "no_emitida con margen no negativo": resultado(
                "no_emitida", terminos=[{"nombre": "x", "valor": "1/4", "umbral": "1/2", "margen": "0", "verdad": False}]
            ),
            "abstenida sin requisito": resultado("abstenida"),
            "bloqueada sin guarda": resultado("bloqueada"),
            "emitida con guarda": resultado("emitida", guarda={"id": "G4", "origen": "declarada", "evidencia": []}),
        }
        for nombre, caso in casos.items():
            with self.subTest(nombre):
                datos = informe_minimo()
                datos["resultados"] = [caso]
                self.assertTrue(self._rechazo(datos).campo.startswith("resultados[0]"))

    def test_estados_validos(self):
        datos = informe_minimo()
        datos["resultados"] = [
            resultado(),
            resultado(
                "no_emitida",
                id="b",
                terminos=[{"nombre": "x", "valor": "1/4", "umbral": "1/2", "margen": "-1/4", "verdad": False}],
            ),
            resultado("abstenida", id="c", requisitos_faltantes=["tamanos_incompletos (12 de 450)"]),
            resultado("bloqueada", id="d", guarda={"id": "G1b", "origen": "evidenciada", "evidencia": ["theta=1/10"]}),
            resultado(
                "abstenida",
                id="e",
                terminos=[{"nombre": "x", "valor": None, "umbral": "1/2", "verdad": None}],
                requisitos_faltantes=["referencia_al_padre"],
            ),
        ]
        informe_desde_json(datos)

    def test_identificadores_unicos(self):
        datos = informe_minimo()
        datos["resultados"] = [resultado(), resultado()]
        self.assertEqual(self._rechazo(datos).campo, "resultados[1].id")

    def test_un_parametro_desviado_debe_decirlo(self):
        datos = informe_minimo()
        datos["entradas"]["parametros"]["m_min"]["valor"] = "3"
        self.assertEqual(self._rechazo(datos).campo, "entradas.parametros.m_min.desviado")
        datos["entradas"]["parametros"]["m_min"]["desviado"] = True
        informe_desde_json(datos)

    def test_racionales_exactos(self):
        datos = informe_minimo()
        datos["resultados"] = [
            resultado(terminos=[{"nombre": "x", "valor": "0.5", "umbral": "1/2", "verdad": True}])
        ]
        self.assertEqual(self._rechazo(datos).campo, "resultados[0].terminos[0].valor")


if __name__ == "__main__":
    unittest.main()
