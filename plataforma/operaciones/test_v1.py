"""Tabla de estados esperados de V1 (07 §7.1) como observaciones sintéticas mínimas.

Cada fila de la tabla inscrita es una inyección con su dosis y el estado esperado del candidato
inyectado, calculado desde la especificación antes de capturar. Las perturbaciones fuera de línea
(spans descartados, duplicados, orden, muestreo de cola, propagación rota en un punto) cierran la
sección. Las filas de control (sistema sin inyección, par ajeno) las cubren ``test_relectura`` y
``test_propiedades`` (P1).
"""

import random
import unittest
from collections import defaultdict
from fractions import Fraction

from .apoyo_pruebas import Llamada, Sintetica
from .diagnostico import diagnosticar

SIN_POLITICAS = {"sin_politicas_operacionales": True, "origen": "operador"}


def resultados(s, **opciones):
    return {r.id: r for r in diagnosticar(s.leida(**opciones), commit=None).resultados}


def operacion(llamadas_a_v, n=40, resolucion=None, ramas=None):
    """n transacciones GET /a: front llama a u, que hace las llamadas dadas a v (o, en la rama, una sola)."""
    s = Sintetica(resolucion=resolucion)
    for i in range(n):
        llamadas = llamadas_a_v if ramas is None or ramas(i) else [Llamada("v", "GET /v/{id}")]
        s.transaccion("GET /a", [Llamada("u", "GET /u", list(llamadas))])
    return s


class RepeticionTests(unittest.TestCase):
    def test_bucle_de_lectura_secuencial(self):
        for j in (2, 3, 6):
            with self.subTest(j=j):
                r2 = resultados(operacion([Llamada("v", "GET /v/{id}", veces=j)]))["R2|GET /a|u->v"]
                self.assertEqual((r2.estado, r2.calificadores["variante"]), ("emitida", "lote"))
                self.assertEqual(r2.calificadores["clase_temporal"]["predominante"], "secuencial")

    def test_bucle_en_paralelo_con_resolucion(self):
        for j in (2, 6):
            with self.subTest(j=j, resolucion="1 µs"):
                r2 = resultados(operacion([Llamada("v", "GET /v/{id}", veces=j, paralelo=True)]))["R2|GET /a|u->v"]
                self.assertEqual((r2.estado, r2.calificadores["clase_temporal"]["predominante"]), ("emitida", "paralela"))
            with self.subTest(j=j, resolucion="1 ms"):
                s = operacion([Llamada("v", "GET /v/{id}", veces=j, paralelo=True, duracion=500)], resolucion={"u": 1000})
                r2 = resultados(s)["R2|GET /a|u->v"]
                self.assertEqual((r2.estado, r2.calificadores["clase_temporal"]["predominante"]), ("emitida", "indeterminada"))

    def test_composicion(self):
        for j in (2, 3):
            with self.subTest(j=j):
                llamadas = [Llamada("v", f"GET /v{k}/{{id}}") for k in range(j)]
                r2 = resultados(operacion(llamadas))["R2|GET /a|u->v"]
                self.assertEqual((r2.estado, r2.calificadores["variante"]), ("emitida", "composicion"))

    def test_repeticion_en_una_rama(self):
        for p, estado in ((Fraction(1, 4), "no_emitida"), (Fraction(1, 2), "emitida"), (Fraction(3, 4), "emitida")):
            with self.subTest(p=p):
                s = operacion([Llamada("v", "GET /v/{id}", veces=3)], ramas=lambda i, p=p: i < p * 40)
                r2 = resultados(s)["R2|GET /a|u->v"]
                self.assertEqual(r2.estado, estado)
                self.assertEqual(r2.terminos[0].valor, str(p))

    def test_repeticion_entre_activaciones(self):
        s = Sintetica()
        for _ in range(40):
            s.transaccion("GET /a", [Llamada("w", "GET /w", [Llamada("u", "GET /u/{id}", [Llamada("v", "GET /v")], veces=3)])])
        r = resultados(s)
        self.assertEqual(r["R2|GET /a|u->v"].estado, "no_emitida")
        self.assertEqual(r["R2|GET /a|u->v"].estadisticos["distribucion_M_t"], {"1": 40})
        self.assertEqual(r["R2|GET /a|w->u"].estado, "emitida")
        r1 = r["R1|u->v"]
        self.assertTrue(r1.terminos[0].verdad)  # R_t = 3 en toda transacción
        self.assertEqual(r1.estado, "abstenida")  # exclusivo, pero sin cpu.stat ni evidencia operacional
        for servicio in ("u", "v"):
            s.metrica("meseta", servicio, 1000, limite=1000)
        s.declarar(operacional=SIN_POLITICAS)
        self.assertEqual(resultados(s)["R1|u->v"].estado, "emitida")

    def test_proveedor_exclusivo_con_y_sin_saturacion(self):
        for estrangulados, estado in (((0, 0), "emitida"), ((0, 10), "bloqueada")):
            with self.subTest(estado=estado):
                s = operacion([Llamada("v", "GET /v/{id}", veces=2)])
                s.metrica("meseta", "u", 1000, limite=1000)
                s.metrica("meseta", "v", 1000, limite=1000, estrangulados=estrangulados)
                s.declarar(operacional=SIN_POLITICAS)
                r1 = resultados(s)["R1|u->v"]
                self.assertEqual((r1.estado, r1.calificadores["variante"]), (estado, "fusion"))


class SondeoTests(unittest.TestCase):
    def r3(self, periodo_s, declarar):
        s = Sintetica()
        s.sondeo("panel", "estado", "GET /estado", periodo_s * 1_000_000, 2_000_000, 600_000_000)
        s.sondeo("panel", "estado", "GET /estado", periodo_s * 1_000_000, 611_000_000, 671_000_000)
        if declarar:
            s.declarar(operacional=SIN_POLITICAS)
        return resultados(s)["R3|panel->estado|GET /estado"]

    def test_sondeo_ocioso_por_periodo(self):
        for periodo, satisfecho in ((1, True), (5, True), (20, True), (60, False), (120, False)):
            with self.subTest(periodo=periodo):
                sin_evidencia = self.r3(periodo, False)
                con_evidencia = self.r3(periodo, True)
                if satisfecho:
                    self.assertEqual((sin_evidencia.estado, sin_evidencia.requisitos_faltantes), ("abstenida", ["evidencia_operacional"]))
                    self.assertEqual(con_evidencia.estado, "emitida")
                else:
                    self.assertEqual((sin_evidencia.estado, con_evidencia.estado), ("no_emitida", "no_emitida"))
                    self.assertEqual(con_evidencia.terminos[0].verdad, False)

    def test_sondeo_de_salud_no_es_candidato(self):
        s = Sintetica()
        s.sondeo("kubelet", "orders", "GET /health", 1_000_000, 2_000_000, 671_000_000)
        self.assertEqual([r for r in resultados(s) if r.startswith("R3")], [])

    def test_sondeo_sobre_una_arista_con_trabajo_util(self):
        s = Sintetica()
        for i in range(2000):
            s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("shipping", "POST /shipping")])], inicio=2_000_000 + i * 299_000)
        s.sondeo("orders", "shipping", "GET /estado", 1_000_000, 2_100_000, 600_000_000)
        s.sondeo("orders", "shipping", "GET /estado", 1_000_000, 611_000_000, 671_000_000)
        s.declarar(operacional=SIN_POLITICAS)
        r = resultados(s)
        self.assertEqual(r["R3|orders->shipping|GET /estado"].estado, "emitida")
        self.assertEqual(r["R3|orders->shipping|POST /shipping"].estado, "no_emitida")


class BytesTests(unittest.TestCase):
    def test_relleno_en_un_campo_no_usado(self):
        for kib, estado in ((0, "no_emitida"), (1, "no_emitida"), (4, "emitida"), (16, "emitida"), (64, "emitida")):
            with self.subTest(kib=kib):
                s = Sintetica()
                for _ in range(40):
                    s.transaccion("GET /a", [Llamada("user", "GET /customers/{id}", respuesta=300 + 1024 * kib, peticion=0)])
                s.declarar(proyecciones=[{"consumidor": "front", "proveedor": "user", "punto_de_acceso": "GET /customers/{id}", "direccion": "respuesta", "bytes_usados": 300, "metodo": "respuesta sin relleno", "origen": "medida"}])
                self.assertEqual(resultados(s)["R4|front->user|GET /customers/{id}|respuesta"].estado, estado)


def h_inter_esperada(lecturas, tau):
    """Simulación de referencia escrita aparte: [(inicio, fin, traza, clave)] de una instancia."""
    vigentes = {}
    inter = 0
    for inicio, fin, traza, clave in sorted(lecturas):
        if clave in vigentes and inicio < vigentes[clave][0]:
            inter += vigentes[clave][1] != traza
        else:
            vigentes[clave] = (fin + tau, traza)
    return inter / len(lecturas)


class CacheTests(unittest.TestCase):
    TOLERANCIA = [{"proveedor": "cat", "punto_de_acceso": "GET /cat", "tolerancia_s": 60.0, "clave_completa": True, "origen": "operador"}]

    def lecturas(self, cardinalidad, escrituras=False, tolerancia=None):
        s = Sintetica()
        calendario = []
        for i in range(590):  # todas dentro de la meseta
            inicio = 2_000_000 + i * 1_000_000
            traza = s.transaccion("GET /a", [Llamada("cat", "GET /cat", clave=f"k{i % cardinalidad}", huella="h")], inicio=inicio, instancia="front-0")
            calendario.append((inicio + 10, inicio + 10 + 1000, traza, f"k{i % cardinalidad}"))
        if escrituras:
            for minuto in range(10):
                s.transaccion("POST /a", [Llamada("cat", "POST /cat/{id}")], inicio=2_500_000 + minuto * 60_000_000)
        s.declarar(tolerancia_obsolescencia=tolerancia or self.TOLERANCIA, operacional=SIN_POLITICAS)
        return resultados(s)["R5|front->cat|GET /cat"], calendario

    def test_estado_segun_la_tasa_calculada_de_antemano(self):
        for cardinalidad in (10, 100, 1000):
            with self.subTest(cardinalidad=cardinalidad):
                r5, calendario = self.lecturas(cardinalidad)
                esperada = h_inter_esperada(calendario, 60_000_000)
                self.assertAlmostEqual(float(Fraction(r5.terminos[0].valor)), esperada, places=9)
                self.assertEqual(r5.estado, "emitida" if esperada >= 0.5 else "no_emitida")

    def test_escrituras_al_recurso(self):
        r5, _ = self.lecturas(10, escrituras=True)
        self.assertEqual(r5.estado, "no_emitida")
        self.assertEqual(r5.terminos[2].valor, "10")

    def test_g5_no_tolera(self):
        r5, _ = self.lecturas(10, tolerancia=[{"proveedor": "cat", "punto_de_acceso": "GET /cat", "no_tolera": True, "origen": "operador"}])
        self.assertEqual((r5.estado, r5.guarda.id), ("bloqueada", "G5"))


class PerturbacionesTests(unittest.TestCase):
    def base(self, n=100):
        s = Sintetica()
        for _ in range(n):
            s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}", veces=3), Llamada("currency", "GET /convert")])])
        return s

    def sin_servidor_de_orders(self, s, fraccion):
        trazas = sorted({x["traza"] for x in s.spans})[: int(len({x["traza"] for x in s.spans}) * fraccion)]
        quitar = set(trazas)
        return [x for x in s.spans if not (x["traza"] in quitar and x["servicio"] == "orders" and x["tipo"] == "server")]

    def test_spans_descartados(self):
        for fraccion, estado in ((0.01, "emitida"), (0.05, "emitida"), (0.10, "abstenida")):
            with self.subTest(fraccion=fraccion):
                s = self.base()
                r2 = resultados(s, spans=self.sin_servidor_de_orders(s, fraccion))["R2|POST /orders|orders->user"]
                self.assertEqual(r2.estado, estado)
                if estado == "abstenida":
                    self.assertTrue(r2.requisitos_faltantes[0].startswith("calidad_de_trazas (inc_o = 1/10"))

    def test_muestreo_de_cola(self):
        s = self.base()
        s.documento["trazado"]["muestreo"] = {"politica": "otra", "tasa": None}
        self.assertEqual(resultados(s)["R2|POST /orders|orders->user"].requisitos_faltantes, ["muestreo_no_admisible"])

    def test_duplicados_y_orden(self):
        s = self.base(40)
        barajados = list(s.spans)
        random.Random(7).shuffle(barajados)
        uno = {k: r.estado for k, r in resultados(s).items()}
        self.assertEqual({k: r.estado for k, r in resultados(s, spans=barajados).items()}, uno)

    def test_propagacion_rota_en_un_punto_de_llamada(self):
        """La llamada orders → currency y su subárbol pasan a una traza nueva sin raíz: abstención solo en esa arista."""
        s = self.base(40)
        por_traza = defaultdict(list)
        for x in s.spans:
            por_traza[x["traza"]].append(x)
        for traza, spans in por_traza.items():
            cliente = next(x for x in spans if x["tipo"] == "client" and x["servicio"] == "orders" and "convert" in x["nombre"])
            hijos = {cliente["span"]}
            for x in spans:
                if x["padre"] in hijos:
                    hijos.add(x["span"])
            for x in spans:
                if x["span"] in hijos:
                    x["traza"] = traza + "-rota"
            cliente["padre"] = None
        r = resultados(s)
        self.assertTrue(r["R2|-|orders->currency"].requisitos_faltantes[0].startswith("propagacion_rota (orf = 1"))
        self.assertEqual(r["R2|POST /orders|orders->user"].estado, "emitida")


if __name__ == "__main__":
    unittest.main()
