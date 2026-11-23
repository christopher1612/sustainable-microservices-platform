import copy
import json
import random
import re
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo.archivos import sha256_de_archivo, texto_json
    from ..modelo.informe import ParametroEfectivo
    from ..modelo.magnitudes import PROHIBIDAS_EN_PREDICADOS, VOCABULARIO
    from ..modelo.tipos import ErrorDeValidacion, a_json
else:
    from modelo.archivos import sha256_de_archivo, texto_json
    from modelo.informe import ParametroEfectivo
    from modelo.magnitudes import PROHIBIDAS_EN_PREDICADOS, VOCABULARIO
    from modelo.tipos import ErrorDeValidacion, a_json
from .cargador import RUTA, ErrorDeCatalogo, cargar_catalogo, cargar_catalogo_sin_cache, terminos

ESPECIFICACION = Path(__file__).resolve().parents[2] / "documentacion" / "mejora" / "especificacion" / "02-catalogo.md"

# Símbolo de la tabla 02 §2.9 -> identificador en el catálogo.
SIMBOLOS = {
    "m_min": "m_min",
    "φ_rep": "phi_rep",
    "N_min": "N_min",
    "ε_cal": "eps_cal",
    "ε_cob": "eps_cob",
    "θ_sat": "theta_sat",
    "D_s,min": "D_s_min",
    "n_s,min": "n_s_min",
    "q_min": "q_min",
    "N_min,5": "N_min_5",
    "h_min": "h_min",
    "ε_var": "eps_var",
    "β_min": "beta_min",
    "u_min": "u_min",
    "S_min": "S_min",
    "δ_post": "delta_post",
    "k": "k",
    "q": "q",
}


def tabla_inscrita():
    """{id: (valor, sensibilidad)} leída de la tabla de parámetros de la especificación."""
    texto = ESPECIFICACION.read_text(encoding="utf-8")
    seccion = texto[texto.index("## 2.9 Parámetros") : texto.index("## 2.10")]
    filas = {}
    for linea in seccion.splitlines():
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) != 5 or not celdas[0].startswith("`"):
            continue
        simbolo = re.match(r"`([^`]+)`", celdas[0]).group(1)
        filas[SIMBOLOS[simbolo]] = (celdas[1], celdas[4])
    return filas


def _numeros(texto):
    """Racionales que aparecen en una celda («30 trazas», «{1/4, 1/2, 1}», «16 384»)."""
    return [Fraction(n.replace(" ", "")) for n in re.findall(r"\d+(?: \d{3})*(?:/\d+)?", texto)]


class CatalogoInscritoTests(unittest.TestCase):
    catalogo = cargar_catalogo()

    def test_cinco_reglas_con_sus_cuatro_componentes(self):
        self.assertEqual([r.id for r in self.catalogo.reglas], ["R1", "R2", "R3", "R4", "R5"])
        for regla in self.catalogo.reglas:
            with self.subTest(regla.id):
                self.assertTrue(regla.transformacion.descripcion)
                self.assertTrue(terminos(regla.predicado))
                self.assertTrue(regla.compromisos)
                self.assertTrue(regla.alcance_metrologico)

    def test_los_valores_inscritos_son_los_de_la_especificacion(self):
        inscrita = tabla_inscrita()
        self.assertEqual(sorted(inscrita), sorted(p.id for p in self.catalogo.documento.parametros))
        for parametro in self.catalogo.documento.parametros:
            valor, sensibilidad = inscrita[parametro.id]
            with self.subTest(parametro.id):
                valores = parametro.valor if isinstance(parametro.valor, list) else [parametro.valor]
                self.assertEqual([Fraction(v) for v in valores], _numeros(valor))
                rejilla = parametro.sensibilidad
                if rejilla is None:
                    self.assertEqual(sensibilidad, "—")
                elif isinstance(rejilla, list):
                    self.assertEqual([Fraction(v) for v in rejilla], _numeros(sensibilidad.split("y `h`")[0]))
                else:
                    self.assertEqual(
                        [Fraction(rejilla.desde), Fraction(rejilla.hasta), Fraction(rejilla.paso)],
                        _numeros(sensibilidad)[:3],
                    )

    def test_las_guardas_de_comparar_estan_en_el_catalogo(self):
        import typing

        if __package__ and "." in __package__:
            from ..modelo.comparacion import Control
        else:
            from modelo.comparacion import Control
        de_comparar = {g.id for g in self.catalogo.documento.guardas if g.ambito == "comparar"}
        self.assertEqual(set(typing.get_args(typing.get_type_hints(Control)["id"])) - {"G4"}, de_comparar)
        anfitrion = self.catalogo.guarda("anfitrion")
        self.assertEqual((anfitrion.ambito, anfitrion.aplica_a, anfitrion.condicion), ("comparar", [], None))
        self.assertEqual(self.catalogo.version, "1.1.0")

    def test_enmiendas_registradas(self):
        self.assertEqual(self.catalogo.enmiendas_aplicadas(), [f"E{i}" for i in range(1, 24)])

    def test_las_enmiendas_son_las_de_la_especificacion(self):
        texto = ESPECIFICACION.read_text(encoding="utf-8")
        seccion = texto[texto.index("## 2.11 Registro de enmiendas") :]
        tabla = re.findall(r"^\| (E\d+) \| ", seccion, flags=re.MULTILINE)
        self.assertEqual(sorted(tabla, key=lambda e: int(e[1:])), self.catalogo.enmiendas_aplicadas())

    def test_la_huella_es_la_del_archivo(self):
        self.assertEqual(self.catalogo.sha256, sha256_de_archivo(RUTA))
        self.assertEqual(self.catalogo.guarda_g1a().evidencia, [f"catálogo 1.1.0 sha256 {self.catalogo.sha256}"])

    def test_el_archivo_esta_en_forma_canonica(self):
        self.assertEqual(RUTA.read_text(encoding="utf-8"), texto_json(a_json(self.catalogo.documento)))

    def test_ninguna_regla_dispara_por_recursos(self):
        for regla in self.catalogo.reglas:
            for termino in terminos(regla.predicado):
                self.assertNotIn(VOCABULARIO[termino.magnitud].clase, PROHIBIDAS_EN_PREDICADOS)

    def test_lineas_base_y_motor_heredado(self):
        self.assertEqual([l.id for l in self.catalogo.documento.lineas_base], ["k_n", "ingenua", "r3_por_arista"])
        self.assertTrue(self.catalogo.linea_base("ingenua").nunca_se_abstiene)
        self.assertEqual(sorted(self.catalogo.documento.motor_heredado.fichas), ["R1", "R2", "R3", "R4"])


class ComprobacionesDeCargaTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.datos = json.loads(RUTA.read_text(encoding="utf-8"))

    def tearDown(self):
        self._tmp.cleanup()

    def _regla(self, id_):
        return next(r for r in self.datos["reglas"] if r["id"] == id_)

    def _cargar(self, datos=None):
        ruta = Path(self._tmp.name) / "catalogo.json"
        ruta.write_text(json.dumps(datos or self.datos, ensure_ascii=False), encoding="utf-8")
        return cargar_catalogo_sin_cache(ruta)

    def _rechazo(self, clase=ErrorDeCatalogo):
        with self.assertRaises(clase) as ctx:
            self._cargar()
        self.assertTrue(ctx.exception.archivo.endswith("catalogo.json"))
        return ctx.exception

    def test_g1a_rechaza_cada_clase_de_recurso_en_un_predicado(self):
        for magnitud in (m for m in VOCABULARIO.values() if m.clase in PROHIBIDAS_EN_PREDICADOS):
            with self.subTest(magnitud.id):
                self.datos = json.loads(RUTA.read_text(encoding="utf-8"))
                self._regla("R2")["predicado"] = {
                    "todos": [self._regla("R2")["predicado"], {"magnitud": magnitud.id, "comparador": "<=", "umbral": {"constante": "1"}}]
                }
                error = self._rechazo()
                self.assertIn("G1a", error.mensaje)
                self.assertEqual(error.campo, "reglas[1] (R2).predicado.todos[1].magnitud")

    def test_g1a_tambien_en_un_requisito_y_en_una_linea_base(self):
        self._regla("R4")["requisitos"][0]["terminos"] = [
            {"magnitud": "cpu_uf", "comparador": ">=", "umbral": {"constante": "0"}}
        ]
        self.assertIn("G1a", self._rechazo().mensaje)
        self.datos = json.loads(RUTA.read_text(encoding="utf-8"))
        self.datos["lineas_base"][0]["predicado"] = {"magnitud": "energia_paquete", "comparador": ">=", "umbral": {"parametro": "k"}}
        self.assertIn("G1a", self._rechazo().mensaje)

    def test_una_guarda_si_puede_usar_el_cpu(self):
        guarda = next(g for g in self.datos["guardas"] if g["id"] == "G1b")
        self.assertEqual(guarda["condicion"]["magnitud"], "theta")
        self._cargar()

    def test_delimitacion_ninguna_regla_cambia_el_estilo(self):
        self._regla("R3")["clase"] = "cambio_de_estilo"
        error = self._rechazo()
        self.assertEqual(error.campo, "reglas[2] (R3).clase")
        self.assertIn("G2", error.mensaje)

    def test_parametro_referido_inexistente(self):
        self._regla("R2")["predicado"]["umbral"] = {"parametro": "phi_otro"}
        self.assertIn("phi_otro", self._rechazo().mensaje)
        self.datos = json.loads(RUTA.read_text(encoding="utf-8"))
        self._regla("R4")["postcondicion"]["parametros"] = ["delta_otra"]
        self.assertIn("delta_otra", self._rechazo().mensaje)

    def test_componente_vacio_o_ausente(self):
        self._regla("R5")["compromisos"] = []
        self.assertEqual(self._rechazo().campo, "reglas[4] (R5).compromisos")
        self.datos = json.loads(RUTA.read_text(encoding="utf-8"))
        del self._regla("R5")["alcance_metrologico"]
        self.assertEqual(self._rechazo(ErrorDeValidacion).mensaje, "campo obligatorio ausente")

    def test_magnitud_fuera_del_vocabulario_o_argumentos_incorrectos(self):
        self._regla("R2")["predicado"]["magnitud"] = "llamadas_por_minuto"
        self._rechazo(ErrorDeValidacion)
        self.datos = json.loads(RUTA.read_text(encoding="utf-8"))
        del self._regla("R2")["predicado"]["argumentos"]
        self.assertIn("argumentos", self._rechazo().campo)

    def test_guardas_coherentes_con_las_reglas(self):
        self._regla("R2")["guardas"] = ["G4"]
        self.assertIn("G4", self._rechazo().mensaje)
        self.datos = json.loads(RUTA.read_text(encoding="utf-8"))
        self._regla("R5")["guardas"] = ["G4"]
        self.assertIn("G5", self._rechazo().mensaje)

    def test_variante_no_declarada(self):
        self._regla("R1")["predicado"]["todos"][1]["alguno"][0]["variante"] = "otra"
        self.assertIn("variante", self._rechazo().mensaje)

    def test_valor_inscrito_fuera_de_su_rejilla(self):
        parametro = next(p for p in self.datos["parametros"] if p["id"] == "m_min")
        parametro["sensibilidad"] = ["3", "4"]
        self.assertIn("rejilla", self._rechazo().mensaje)

    def test_declaracion_inexistente(self):
        self._regla("R4")["requisitos"][1]["declaracion"] = "proyeccion"
        self.assertIn("proyeccion", self._rechazo().mensaje)

    def test_la_huella_cambia_con_el_archivo(self):
        primera = self._cargar().sha256
        self._regla("R1")["compromisos"].append("Otro compromiso.")
        self.assertNotEqual(self._cargar().sha256, primera)

    def test_mayor_desconocido(self):
        self.datos["version"] = "2.0.0"
        self.assertEqual(self._rechazo(ErrorDeValidacion).categoria, "version")


class ParametrosEfectivosTests(unittest.TestCase):
    catalogo = cargar_catalogo()

    def test_por_defecto_ninguno_se_desvia(self):
        efectivos = self.catalogo.parametros_efectivos()
        self.assertEqual(efectivos.desviados(), ())
        self.assertEqual(efectivos["phi_rep"], Fraction(1, 2))
        self.assertEqual(efectivos["k"], (2, 4, 8))
        informe = efectivos.para_informe()
        self.assertEqual(len(informe), 18)
        self.assertEqual(informe["k"], ParametroEfectivo(valor=["2", "4", "8"], inscrito=["2", "4", "8"], desviado=False, en_rejilla=True))
        self.assertIsNone(informe["D_s_min"].en_rejilla)

    def test_una_sustitucion_queda_marcada_sin_tocar_el_catalogo(self):
        efectivos = self.catalogo.parametros_efectivos({"m_min": 3, "beta_min": "1000", "k": ["9/4"]})
        self.assertEqual(efectivos.desviados(), ("m_min", "beta_min", "k"))
        informe = efectivos.para_informe()
        self.assertEqual((informe["m_min"].valor, informe["m_min"].inscrito, informe["m_min"].desviado), ("3", "2", True))
        self.assertFalse(informe["beta_min"].en_rejilla)
        self.assertTrue(informe["k"].en_rejilla)
        self.assertEqual(self.catalogo.parametros_efectivos()["m_min"], 2)

    def test_sustituciones_invalidas(self):
        for sustitucion in ({"m_nuevo": 2}, {"phi_rep": 0.5}, {"k": 2}, {"k": "2"}, {"phi_rep": "medio"}):
            with self.subTest(sustitucion=sustitucion):
                with self.assertRaises(ErrorDeValidacion):
                    self.catalogo.parametros_efectivos(sustitucion)

    def test_rejillas_de_sensibilidad(self):
        azar = random.Random(3)
        for parametro in self.catalogo.documento.parametros:
            rejilla = parametro.sensibilidad
            if not isinstance(rejilla, list) or isinstance(parametro.valor, list):
                continue
            for _ in range(5):
                punto = azar.choice(rejilla)
                self.assertTrue(self.catalogo.parametros_efectivos({parametro.id: punto}).en_rejilla(parametro.id))
            fuera = max(Fraction(v) for v in rejilla) + 1
            self.assertFalse(self.catalogo.parametros_efectivos({parametro.id: fuera}).en_rejilla(parametro.id))

    def test_rejilla_de_k(self):
        efectivos = self.catalogo.parametros_efectivos({"k": ["1", "10", "37/4"]})
        self.assertTrue(efectivos.en_rejilla("k"))
        self.assertFalse(self.catalogo.parametros_efectivos({"k": ["21/2"]}).en_rejilla("k"))
        self.assertFalse(self.catalogo.parametros_efectivos({"k": ["17/8"]}).en_rejilla("k"))


if __name__ == "__main__":
    unittest.main()
