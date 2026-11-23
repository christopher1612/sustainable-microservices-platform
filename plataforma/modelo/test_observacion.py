import json
import random
import tempfile
import unittest
from pathlib import Path

from . import archivos
from .apoyo_pruebas import observacion_minima, span
from .observacion import (
    MetricaServicio,
    RegistroEnergia,
    Span,
    escribir_observacion,
    evaluabilidad,
    leer_observacion,
    no_registrado,
    observacion_desde_json,
)
from .tipos import ErrorDeValidacion, a_json, desde_json


def _a_dict(registro):
    return a_json(registro)


def _spans(*registros):
    return [desde_json(Span, registro) for registro in registros]


def _metrica(ventana="meseta"):
    bordes = {"inicio": 0, "fin": 10}
    return desde_json(
        MetricaServicio,
        {
            "ventana": ventana,
            "servicio": "orders",
            "pod": "orders-1",
            "contenedor": "orders",
            "cgroup": "/kubepods/x",
            "cpu": {k: bordes for k in ("usage_usec", "nr_periods", "nr_throttled", "throttled_usec")},
            "memoria": {
                "current_muestras": [1, 2],
                **{
                    k: bordes
                    for k in (
                        "pgfault",
                        "pgmajfault",
                        "workingset_refault_anon",
                        "workingset_refault_file",
                        "pswpin",
                        "pswpout",
                        "psi_some_total_us",
                        "psi_full_total_us",
                    )
                },
            },
            "perf": None,
            "red": None,
            "limite_cpu_milinucleos": None,
            "reiniciado": False,
        },
    )


class TemporalTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def escribir(self, documento=None, spans=(), **tablas):
        datos = documento if documento is not None else observacion_minima()
        return escribir_observacion(self.dir, observacion_desde_json(datos), spans, **tablas)


class LecturaEscrituraTests(TemporalTest):
    def test_ida_y_vuelta_con_tablas(self):
        spans = _spans(span(), span(ident="s2", tipo="client", servicio="front", inicio=1200, padre="s1"))
        energia = [
            desde_json(
                RegistroEnergia,
                {
                    "ventana": "meseta",
                    "dominio": "package",
                    "energia_uj_inicio": 1,
                    "energia_uj_fin": 5,
                    "max_energy_range_uj": 100,
                    "desbordes": 0,
                },
            )
        ]
        leida = self.escribir(spans=spans, metricas=[_metrica()], energia=energia)
        self.assertEqual(len(leida.spans), 2)
        self.assertEqual(leida.documento.tablas.spans.registros, 2)
        self.assertEqual(leida.documento.tablas.spans.archivo, "spans.jsonl.gz")
        self.assertEqual(leida.metricas[0].servicio, "orders")
        self.assertEqual(leida.energia[0].energia_uj_fin, 5)
        self.assertEqual(leida.sha256, archivos.sha256_de_archivo(self.dir / "observacion.json"))

    def test_escritura_determinista_e_invariante_al_orden_de_los_spans(self):
        registros = [span(ident=f"s{i}", inicio=1000 + (i * 37) % 900) for i in range(40)]
        primera = self.escribir(spans=_spans(*registros))
        bytes_primera = (self.dir / "spans.jsonl.gz").read_bytes()
        random.Random(7).shuffle(registros)
        segunda = self.escribir(spans=_spans(*registros))
        self.assertEqual((self.dir / "spans.jsonl.gz").read_bytes(), bytes_primera)
        self.assertEqual(primera.sha256, segunda.sha256)

    def test_una_tabla_alterada_no_coincide_con_su_huella(self):
        self.escribir(spans=_spans(span()))
        tabla = self.dir / "spans.jsonl.gz"
        archivos.escribir_jsonl(tabla, [span(), span(ident="intruso")])
        with self.assertRaises(ErrorDeValidacion) as ctx:
            leer_observacion(self.dir / "observacion.json")
        self.assertEqual(ctx.exception.categoria, "huella")
        self.assertIn("spans.jsonl.gz", str(ctx.exception))

    def test_un_registro_invalido_nombra_archivo_linea_y_campo(self):
        self.escribir(spans=_spans(span(), span(ident="s2", inicio=1500)))
        tabla = self.dir / "spans.jsonl.gz"
        malos = [span(), span(ident="s2", inicio=1500, duracion_us=-1)]
        sha, cuantos = archivos.escribir_jsonl(tabla, malos)
        documento = json.loads((self.dir / "observacion.json").read_text())
        documento["tablas"]["spans"]["sha256"] = sha
        (self.dir / "observacion.json").write_text(json.dumps(documento))
        with self.assertRaises(ErrorDeValidacion) as ctx:
            leer_observacion(self.dir / "observacion.json")
        self.assertEqual((ctx.exception.linea, ctx.exception.campo), (2, "duracion_us"))
        self.assertTrue(ctx.exception.archivo.endswith("spans.jsonl.gz"))


class ValidacionTests(TemporalTest):
    def _rechazo(self, documento=None, spans=()):
        with self.assertRaises(ErrorDeValidacion) as ctx:
            self.escribir(documento, spans=_spans(*spans))
        return ctx.exception

    def test_ventanas_solapadas_o_vacias(self):
        documento = observacion_minima()
        documento["ventanas"][1]["inicio_us"] = 1500
        self.assertIn("solapa", self._rechazo(documento).mensaje)
        documento = observacion_minima()
        documento["ventanas"][0]["fin_us"] = 1000
        self.assertEqual(self._rechazo(documento).campo, "ventanas[0].fin_us")

    def test_identidad_repetida_con_contenido_distinto_es_inconsistencia(self):
        error = self._rechazo(spans=[span(), span(nombre="otro")])
        self.assertEqual(error.categoria, "identidad")

    def test_el_mismo_id_con_otro_tipo_es_otro_span(self):
        leida = self.escribir(spans=_spans(span(), span(tipo="client")))
        self.assertEqual(len(leida.spans), 2)

    def test_referencias_de_ventana(self):
        self.assertIn("inexistente", self._rechazo(spans=[span(ventana="reposo")]).mensaje)
        self.assertIn("fuera de la ventana", self._rechazo(spans=[span(inicio=2500)]).mensaje)
        self.assertIn("no la nombra", self._rechazo(spans=[span(ventana=None)]).mensaje)
        self.escribir(spans=_spans(span(inicio=5000, ventana=None)))

    def test_estructura_arbol_exige_spans_server(self):
        self.assertIn("server", self._rechazo(spans=[span(tipo="client")]).mensaje)

    def test_carga_abierta_sin_tasa(self):
        documento = observacion_minima()
        documento["carga"]["modelo"] = "abierto"
        self.assertEqual(self._rechazo(documento).campo, "carga.tasa")

    def test_booleano_estricto_en_la_cabecera(self):
        documento = observacion_minima()
        documento["fuentes"][0]["truncada"] = "false"
        error = self._rechazo(documento)
        self.assertEqual(error.campo, "fuentes[0].truncada")

    def test_conteo_negativo(self):
        documento = observacion_minima()
        documento["fuentes"][0]["descartes"] = {"duplicados": -1}
        self.assertEqual(self._rechazo(documento).campo, "fuentes[0].descartes.duplicados")

    def test_metricas_en_una_ventana_inexistente(self):
        with self.assertRaises(ErrorDeValidacion):
            self.escribir(metricas=[_metrica("reposo")])


class VersionTests(TemporalTest):
    def _documento(self, **cambios):
        datos = observacion_minima() | cambios
        ruta = self.dir / "o.json"
        ruta.write_text(json.dumps(datos))
        return ruta

    def test_mayor_desconocido_se_rechaza_con_error(self):
        with self.assertRaises(ErrorDeValidacion) as ctx:
            leer_observacion(self._documento(version="2.0.0"))
        self.assertEqual(ctx.exception.categoria, "version")
        self.assertEqual(ctx.exception.campo, "version")

    def test_menor_posterior_se_lee_con_aviso(self):
        from .observacion import VERSION

        mayor, menor, _ = VERSION.split(".")
        posterior = f"{mayor}.{int(menor) + 1}.0"  # un MENOR posterior al que conoce el lector
        leida = leer_observacion(self._documento(version=posterior, campo_futuro={"x": 1}))
        self.assertEqual(len(leida.avisos), 2)
        self.assertIn("posterior", leida.avisos[0])
        self.assertIn("campo_futuro", leida.avisos[1])

    def test_una_observacion_1_0_0_se_lee_sin_avisos(self):
        leida = leer_observacion(self._documento())
        self.assertEqual((leida.documento.version, leida.avisos), ("1.0.0", ()))

    def test_campos_de_1_1_0_lectura_y_asignaciones(self):
        datos = observacion_minima() | {"version": "1.1.0"}
        datos["manifiestos"] = {
            "archivo": "m.json", "sha256": "0" * 64, "objetos_autoescalado": [], "despliegues": [], "nodos": [],
            "asignaciones": [{"pod": "orders-1", "servicio": "orders", "nodo": "worker", "ventanas": ["meseta"]}],
        }
        metrica = desde_json(MetricaServicio, {**_a_dict(_metrica()), "lectura": {"nivel": "servicio", "bordes": "diferencia", "no_registrados": ["cpu.nr_periods"]}})
        leida = self.escribir(datos, metricas=[metrica])
        self.assertEqual(leida.documento.manifiestos.asignaciones[0].nodo, "worker")
        self.assertTrue(no_registrado(leida.metricas[0], "cpu.nr_periods"))
        self.assertFalse(no_registrado(leida.metricas[0], "cpu.usage_usec"))
        datos["manifiestos"]["asignaciones"][0]["ventanas"] = ["otra"]
        with self.assertRaises(ErrorDeValidacion) as ctx:
            observacion_desde_json(datos)
        self.assertIn("asignaciones", ctx.exception.campo)

    def test_campo_desconocido_en_la_misma_version_es_error(self):
        with self.assertRaises(ErrorDeValidacion) as ctx:
            leer_observacion(self._documento(campo_futuro=1))
        self.assertEqual(ctx.exception.campo, "campo_futuro")

    def test_otro_documento_o_json_invalido(self):
        for contenido, categoria in (("[]", "formato"), ('{"esquema": "plataforma/informe"}', "formato"), ("{", "formato")):
            with self.subTest(contenido=contenido):
                ruta = self.dir / "x.json"
                ruta.write_text(contenido)
                with self.assertRaises(ErrorDeValidacion) as ctx:
                    leer_observacion(ruta)
                self.assertEqual(ctx.exception.categoria, categoria)
                self.assertEqual(ctx.exception.archivo, str(ruta))


class EvaluabilidadTests(unittest.TestCase):
    def test_una_fuente_truncada_deja_la_observacion_no_evaluable(self):
        documento = observacion_minima()
        documento["fuentes"][0]["truncada"] = True
        from .observacion import ObservacionLeida

        leida = ObservacionLeida(observacion_desde_json(documento), (), (), (), None)
        self.assertEqual(evaluabilidad(leida).motivos, ("fuente_truncada:trazas",))
        self.assertFalse(evaluabilidad(leida).valor)


if __name__ == "__main__":
    unittest.main()
