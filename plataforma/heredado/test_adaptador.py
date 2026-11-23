"""El adaptador v0 lleva cada observación grabada a 1.x plana y vuelve con la misma salida, byte a byte.

La referencia son las instantáneas del motor (plataforma/instantaneas): las celdas de cobertura de
Sock Shop, las de Online Boutique, los grafos del censo y las dos celdas de R3. Cada observación se
escribe en disco, se vuelve a leer y solo entonces se le aplica el motor actual.
"""

import gzip
import json
import tempfile
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger, tasas_silencio
    from ..dependencias.lectura import lectura_corrida
    from ..dependencias.ventanas import payload_de_filas
    from ..modelo.observacion import escribir_observacion, evaluabilidad, leer_observacion
    from ..modelo.tipos import ErrorDeValidacion
    from ..motor.recomendacion import informar
else:
    from dependencias.aristas import edges_from_jaeger, tasas_silencio
    from dependencias.lectura import lectura_corrida
    from dependencias.ventanas import payload_de_filas
    from modelo.observacion import escribir_observacion, evaluabilidad, leer_observacion
    from modelo.tipos import ErrorDeValidacion
    from motor.recomendacion import informar
from .adaptador import ErrorDeAdaptacion, observacion_de_v0, observacion_v0, salida_heredada

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
INSTANTANEAS = RAIZ / "plataforma" / "instantaneas"
# Grafo Java acotado de Sock Shop (entorno/admision.py, JAVA).
JAVA = ("orders", "carts", "payment", "shipping", "user")


def _filas(ruta, clave):
    abrir = gzip.open if ruta.suffix == ".gz" else open
    filas = {}
    with abrir(ruta, "rt", encoding="utf-8") as archivo:
        for linea in archivo:
            if linea.strip():
                fila = json.loads(linea)
                filas.setdefault(clave(fila), []).append(fila)
    return filas


def _aristas(filas, tramo):
    return edges_from_jaeger(payload_de_filas([f for f in filas if f["tramo"] == tramo]))


def _instantanea(nombre):
    return json.loads((INSTANTANEAS / f"{nombre}.json").read_text(encoding="utf-8"))


def _texto(valor):
    return json.dumps(valor, indent=1, ensure_ascii=False)


class IdaYVueltaTest(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self._tmp.cleanup()

    def comprobar(self, nombre, v0, esperado, **opciones):
        """Adapta, escribe, relee y compara la salida del motor con la instantánea."""
        documento, spans = observacion_de_v0(v0, raiz=RAIZ, **opciones)
        leida = escribir_observacion(Path(self._tmp.name) / nombre, documento, spans)
        self.assertEqual(leida.documento.trazado.estructura, "plana")
        self.assertEqual(_texto(salida_heredada(leida.documento, leida.spans)), _texto(esperado))
        self.assertEqual(_texto(informar(v0)), _texto(esperado))
        return leida


class InstantaneasTests(IdaYVueltaTest):
    def test_cobertura_sock_shop(self):
        registro = SOLUCION / "coberturaR1R4.json"
        spans = SOLUCION / "coberturaSpans.jsonl"
        celdas = json.loads(registro.read_text(encoding="utf-8"))["celdas"]
        filas = _filas(spans, lambda f: (f["condicion"], f["usuarios"]))
        instantanea = _instantanea("cobertura_sock_shop")
        for celda in celdas:
            clave = f"{celda['condicion']}/{celda['usuarios']}"
            with self.subTest(celda=clave):
                cell = filas[(celda["condicion"], celda["usuarios"])]
                aristas = [
                    {**a, "origen": "jaeger"} for a in _aristas(cell, "meseta") if a["source"] in JAVA and a["target"] in JAVA
                ]
                tasas = tasas_silencio(aristas, _aristas(cell, "silencio"), celda["duracion_meseta_s"], celda["duracion_silencio_s"])
                v0 = {"aristas": aristas, "completo": bool(celda["censo"]), "silencio_por_arista": tasas}
                leida = self.comprobar(
                    clave.replace("/", "-"),
                    v0,
                    instantanea[clave]["recomendacion"],
                    filas=cell,
                    tramos_us=celda["tramos_us"],
                    fuente_spans={"archivo": spans, "limite": None, "truncada": celda["jaeger_truncado"]},
                    registro={"archivo": registro, "celda": {"condicion": celda["condicion"], "usuarios": celda["usuarios"]}},
                    sistema="sock-shop",
                    celda={"condicion": celda["condicion"], "nivel_carga": celda["usuarios"]},
                    servicios_acotados=JAVA,
                    duraciones_silencio=celda,
                )
                self.assertEqual(len(leida.spans), len(cell))
                self.assertEqual(leida.documento.fuentes[0].archivo, "documentacion/solucion/coberturaSpans.jsonl")

    def _por_informe(self, registro, spans, clave_filas, clave_celda, instantanea, sistema, truncada, limite):
        celdas = json.loads(registro.read_text(encoding="utf-8"))["celdas"]
        filas = _filas(spans, clave_filas)
        esperado = _instantanea(instantanea)
        for celda in celdas:
            clave = clave_celda(celda)
            with self.subTest(celda=clave):
                cell = filas.get(clave_filas(celda), [])
                meseta = _aristas(cell, "meseta")
                completo = celda["completitud"]["completo"] if "completitud" in celda else celda["completo"]
                v0 = {
                    "aristas": lectura_corrida(meseta, []),
                    "completo": bool(completo),
                    "silencio_por_arista": tasas_silencio(
                        meseta, _aristas(cell, "silencio"), celda["duracion_meseta_s"], celda["duracion_silencio_s"]
                    ),
                }
                leida = self.comprobar(
                    clave.replace("/", "-"),
                    v0,
                    esperado[clave]["recomendacion"],
                    filas=cell,
                    tramos_us=celda["tramos_us"],
                    fuente_spans={"archivo": spans, "limite": limite(celda), "truncada": truncada(celda)},
                    registro={"archivo": registro, "celda": {"clave": clave}},
                    sistema=sistema,
                    duraciones_silencio=celda,
                )
                fuera = sum(1 for f in cell if f["tramo"] is None)
                self.assertEqual(sum(1 for s in leida.spans if s.ventana is None), fuera)

    def test_online_boutique(self):
        self._por_informe(
            SOLUCION / "segundoSistema.json",
            SOLUCION / "segundoSistemaSpans.jsonl.gz",
            lambda f: (f["nivel"], f["repeticion"]),
            lambda c: f"{c['nivel']}/{c['repeticion']}",
            "online_boutique",
            "online-boutique",
            lambda c: bool(c["jaeger_truncado"]),
            lambda c: c["jaeger_limite"],
        )

    def test_verificacion_r3(self):
        self._por_informe(
            SOLUCION / "verificacionR3.json",
            SOLUCION / "verificacionR3Spans.jsonl",
            lambda f: f["modo"],
            lambda c: c["modo"],
            "verificacion_r3",
            "componente-r3",
            lambda c: False,
            lambda c: None,
        )

    def test_censo_sin_spans(self):
        puntos = json.loads((SOLUCION / "aristasCenso.json").read_text(encoding="utf-8"))["puntos"]
        esperado = _instantanea("censo_sock_shop")
        for punto in puntos:
            grafo = punto["grafo"]
            jaeger = [{**fila, "origen": "jaeger"} for fila in grafo["aristas"]]
            front = [{**fila, "origen": "registro-front"} for fila in grafo.get("front") or []]
            for caso, aristas in (("jaeger", jaeger), ("jaeger_y_front", jaeger + front)):
                with self.subTest(usuarios=punto["usuarios"], caso=caso):
                    leida = self.comprobar(
                        f"censo-{punto['usuarios']}-{caso}",
                        {"aristas": aristas, "completo": bool(grafo.get("completo"))},
                        esperado[str(punto["usuarios"])][caso],
                        sistema="sock-shop",
                    )
                    self.assertEqual(leida.spans, ())
                    self.assertFalse(any(a.desde_spans for a in leida.documento.heredado.aristas))


def _fila(span, inicio, url="http://user/x", tramo="meseta", **etiquetas):
    tags = {"span.kind": "client", "http.url": url, "http.request.size": "0", "http.response.size": "10", **etiquetas}
    return {"trace": f"t{span}", "span": span, "inicio_us": inicio, "duracion_us": 5, "servicio": "orders", "operacion": "get", "tags": tags, "tramo": tramo}


class CasosTests(IdaYVueltaTest):
    TRAMOS = {"meseta": [0, 100], "silencio": [100, 200]}

    def _fuente(self):
        ruta = Path(self._tmp.name) / "spans.jsonl"
        ruta.write_text("{}\n", encoding="utf-8")
        return {"archivo": ruta, "limite": 10, "truncada": False}

    def _v0(self, filas, **extra):
        meseta = _aristas(filas, "meseta")
        return {"aristas": lectura_corrida(meseta, []), "completo": True, **extra}

    def test_declaraciones_de_guardas_y_descartes_visibles(self):
        filas = [_fila("a", 1), _fila("b", 2), _fila("c", 3, url="http://orders-db/x"), _fila("d", 4, url="http://10.0.0.1/")]
        v0 = self._v0(filas, operacional="keda", senal_principal="joules", joules=True)
        documento, spans = observacion_de_v0(v0, filas, tramos_us=self.TRAMOS, fuente_spans=self._fuente())
        self.assertEqual(documento.fuentes[0].descartes, {"destino_no_resuelto": 1, "infraestructura": 1})
        self.assertEqual(documento.heredado.declaraciones, {"joules": True, "operacional": "keda", "senal_principal": "joules"})
        self.assertEqual(documento.clasificacion_servicios.clases, {"orders-db": "almacen"})
        self.assertEqual([s.destino for s in spans][3], None)
        self.assertEqual(salida_heredada(documento, spans), informar(v0))

    def test_un_registro_cuyos_spans_no_reproducen_sus_aristas_se_rechaza(self):
        filas = [_fila("a", 1), _fila("b", 2)]
        v0 = self._v0(filas)
        v0["aristas"][0]["calls"] = 3
        with self.assertRaises(ErrorDeAdaptacion) as ctx:
            observacion_de_v0(v0, filas, tramos_us=self.TRAMOS, fuente_spans=self._fuente())
        self.assertIn("aristas", ctx.exception.mensaje)

    def test_tramo_de_la_fila_distinto_del_de_su_inicio(self):
        filas = [_fila("a", 150, tramo="meseta")]
        with self.assertRaises(ErrorDeAdaptacion):
            observacion_de_v0({"aristas": [], "completo": True}, filas, tramos_us=self.TRAMOS, fuente_spans=self._fuente())

    def test_identidad_repetida_con_otro_contenido(self):
        filas = [_fila("a", 1), {**_fila("a", 1), "duracion_us": 9}]
        with self.assertRaises(ErrorDeValidacion) as ctx:
            observacion_de_v0(self._v0(filas[:1]), filas, tramos_us=self.TRAMOS, fuente_spans=self._fuente())
        self.assertEqual(ctx.exception.categoria, "identidad")

    def test_duplicado_identico_se_reduce_y_se_cuenta(self):
        filas = [_fila("a", 1), _fila("a", 1)]
        documento, spans = observacion_de_v0(self._v0(filas), filas, tramos_us=self.TRAMOS, fuente_spans=self._fuente())
        self.assertEqual(len(spans), 1)
        self.assertEqual(documento.fuentes[0].descartes, {"duplicados": 1})

    def test_campo_v0_sin_lugar(self):
        with self.assertRaises(ErrorDeAdaptacion) as ctx:
            observacion_de_v0({"aristas": [], "completo": True, "otra_cosa": 1})
        self.assertEqual(ctx.exception.campo, "otra_cosa")

    def test_fuente_truncada_no_evaluable_para_el_motor_nuevo(self):
        filas = [_fila("a", 1)]
        fuente = {**self._fuente(), "truncada": True}
        documento, spans = observacion_de_v0(self._v0(filas), filas, tramos_us=self.TRAMOS, fuente_spans=fuente)
        leida = escribir_observacion(Path(self._tmp.name) / "o", documento, spans)
        self.assertFalse(evaluabilidad(leida).valor)
        self.assertEqual(salida_heredada(leida.documento, leida.spans), informar(self._v0(filas)))

    def test_sin_heredado_no_hay_salida_heredada(self):
        filas = [_fila("a", 1)]
        documento, spans = observacion_de_v0(self._v0(filas), filas, tramos_us=self.TRAMOS, fuente_spans=self._fuente())
        from dataclasses import replace

        with self.assertRaises(ErrorDeAdaptacion):
            observacion_v0(replace(documento, heredado=None), spans)

    def test_la_observacion_releida_es_la_misma(self):
        filas = [_fila("b", 2), _fila("a", 1), _fila("s", 150, tramo="silencio")]
        v0 = self._v0(filas)
        v0["silencio_por_arista"] = tasas_silencio(_aristas(filas, "meseta"), _aristas(filas, "silencio"), 60, 60)
        documento, spans = observacion_de_v0(
            v0, filas, tramos_us=self.TRAMOS, fuente_spans=self._fuente(), duraciones_silencio={"duracion_meseta_s": 60, "duracion_silencio_s": 60}
        )
        primera = escribir_observacion(Path(self._tmp.name) / "o", documento, spans)
        segunda = leer_observacion(Path(self._tmp.name) / "o" / "observacion.json")
        self.assertEqual(primera.documento, segunda.documento)
        self.assertEqual(observacion_v0(segunda.documento, segunda.spans), v0)


if __name__ == "__main__":
    unittest.main()
