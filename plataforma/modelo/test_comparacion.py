import unittest

from .apoyo_pruebas import SHA
from .comparacion import comparacion_desde_json
from .tipos import ErrorDeValidacion


def comparacion(**cambios):
    datos = {
        "esquema": "plataforma/comparacion",
        "version": "1.0.0",
        "entradas": {
            "antes": {"observacion_sha256": SHA, "informe_sha256": None, "ventanas": ["a1"]},
            "despues": {"observacion_sha256": "1" * 64, "informe_sha256": None, "ventanas": ["d1"]},
            "catalogo": {"version": "1.0.0", "sha256": SHA},
            "plataforma": {"version": "0.2.0", "commit": None},
        },
        "comparable": {"valor": True, "motivos": []},
        "postcondiciones": [
            {
                "resultado_id": "R2|POST /orders|orders->user",
                "regla": "R2",
                "descripcion": "M_t(u -> v) <= m_desp en toda transacción nominal de o",
                "cumplida": True,
                "detalle": [],
            }
        ],
        "guardas": [{"id": "G3", "estado": "inactiva", "evidencia": []}],
        "advertencias": [],
    }
    datos.update(cambios)
    return datos


class ComparacionTests(unittest.TestCase):
    def test_comparacion_valida(self):
        self.assertTrue(comparacion_desde_json(comparacion()).postcondiciones[0].cumplida)

    def test_no_comparables_no_comprueban_postcondiciones(self):
        datos = comparacion(comparable={"valor": False, "motivos": ["unidad_funcional_distinta"]})
        with self.assertRaises(ErrorDeValidacion) as ctx:
            comparacion_desde_json(datos)
        self.assertEqual(ctx.exception.campo, "postcondiciones")

    def test_una_ventana_no_puede_estar_en_los_dos_lados(self):
        datos = comparacion()
        datos["entradas"]["despues"]["ventanas"] = ["a1"]
        with self.assertRaises(ErrorDeValidacion):
            comparacion_desde_json(datos)

    def test_un_rechazo_documenta_las_ventanas_solapadas(self):
        datos = comparacion(comparable={"valor": False, "motivos": ["ventanas_solapadas (a1/a1)"]}, postcondiciones=[])
        datos["entradas"]["despues"]["ventanas"] = ["a1"]
        self.assertFalse(comparacion_desde_json(datos).comparable.valor)

    def test_un_campo_de_una_menor_posterior_se_ignora_con_aviso(self):
        # El veredicto de efecto entró como campos opcionales de 1.1.0. Un campo nuevo de una MENOR
        # posterior se ignora con aviso en lugar de rechazarse; en la propia versión es un error.
        datos = comparacion(version="1.2.0", otro=[{"metrica": "CPU"}])
        avisos = []
        comparacion_desde_json(datos, avisos=avisos)
        self.assertEqual(len(avisos), 2)
        with self.assertRaises(ErrorDeValidacion):
            comparacion_desde_json(comparacion(otro=[]))

    def test_un_documento_1_0_0_sigue_siendo_valido(self):
        self.assertEqual(comparacion_desde_json(comparacion()).version, "1.0.0")

    def test_mismo_identificador_con_intervalos_disjuntos_es_otra_ventana(self):
        datos = comparacion()
        datos["entradas"]["antes"].update(ventanas=["meseta"], intervalos=[{"id": "meseta", "inicio_us": 0, "fin_us": 10}])
        datos["entradas"]["despues"].update(ventanas=["meseta"], intervalos=[{"id": "meseta", "inicio_us": 20, "fin_us": 30}])
        comparacion_desde_json(datos)
        datos["entradas"]["despues"]["intervalos"] = [{"id": "meseta", "inicio_us": 5, "fin_us": 30}]
        with self.assertRaises(ErrorDeValidacion) as ctx:
            comparacion_desde_json(datos)
        self.assertIn("solapa", str(ctx.exception))

    def test_postcondicion_concuerda_con_sus_terminos(self):
        termino = {"nombre": "M_t", "comparador": "<=", "valor": "3", "umbral": "1", "margen": "-2", "cumple": False}
        datos = comparacion()
        datos["postcondiciones"][0]["terminos"] = [termino]
        with self.assertRaises(ErrorDeValidacion):
            comparacion_desde_json(datos)
        datos["postcondiciones"][0]["cumplida"] = False
        self.assertFalse(comparacion_desde_json(datos).postcondiciones[0].cumplida)

    def test_sin_bloques_pareados_no_hay_veredicto_corroborado(self):
        veredicto = {"resultado_id": "R2|POST /orders|orders->user", "regla": "R2", "transformacion": "verificada",
                     "efecto": "corroborado", "impedido_por": [], "balance": [], "explicacion": []}
        efecto = {"fuente": "observaciones", "estimador": "descriptivo", "marcas": ["sin_replicas"], "metrica_principal": "cpu_namespace",
                  "metricas": [], "balance": [], "carbono": None, "motivos": []}
        with self.assertRaises(ErrorDeValidacion):
            comparacion_desde_json(comparacion(version="1.1.0", efecto=efecto, veredictos=[veredicto]))
        veredicto["efecto"] = "descriptivo"
        comparacion_desde_json(comparacion(version="1.1.0", efecto=efecto, veredictos=[veredicto]))

    def test_no_atribuible_nombra_lo_que_lo_impide(self):
        veredicto = {"resultado_id": "R2|POST /orders|orders->user", "regla": "R2", "transformacion": "verificada",
                     "efecto": "no_atribuible", "impedido_por": [], "balance": [], "explicacion": []}
        with self.assertRaises(ErrorDeValidacion):
            comparacion_desde_json(comparacion(version="1.1.0", veredictos=[veredicto]))


if __name__ == "__main__":
    unittest.main()
