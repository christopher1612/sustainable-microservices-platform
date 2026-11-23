"""Admisión de los datos y estructura de las trazas (01 §1.1–§1.3)."""

import unittest
from fractions import Fraction

if __package__ and "." in __package__:
    from ..modelo.observacion import PlantillaRuta
else:
    from modelo.observacion import PlantillaRuta

from .apoyo_pruebas import Llamada, Sintetica
from .magnitudes import Medidas, clase_de_activacion, presentacion
from .trazas import admitir, clave_http, plantilla

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo.observacion import Span
    from ..modelo.tipos import desde_json
else:
    from catalogo import cargar_catalogo
    from modelo.observacion import Span
    from modelo.tipos import desde_json

PRESENTACION = presentacion(cargar_catalogo())


def medidas(leida):
    return Medidas(leida.documento, admitir(leida), PRESENTACION)


class NormalizacionTests(unittest.TestCase):
    def test_plantilla_por_defecto(self):
        self.assertEqual(plantilla("/customers/6aef4389ad017f0012c693b0"), "/customers/{id}")
        self.assertEqual(plantilla("/orders/12?x=1"), "/orders/{id}")
        self.assertEqual(plantilla("/a/0f8fad5b-d9cb-469f-a165-70867728950e/b"), "/a/{id}/b")
        self.assertEqual(plantilla("/product/0PUK6V6EV0"), "/product/0PUK6V6EV0")

    def test_plantilla_declarada_gana_la_primera(self):
        declaradas = [PlantillaRuta(regex=r"/product/[^/]+", plantilla="/product/{id}"), PlantillaRuta(regex=r".*", plantilla="/x")]
        self.assertEqual(plantilla("/product/0PUK6V6EV0", declaradas), "/product/{id}")

    def test_clave_de_lectura_http_ordena_la_consulta(self):
        span = desde_json(
            Span,
            {
                "traza": "t", "span": "s", "padre": None, "servicio": "a", "instancia": None, "tipo": "client", "nombre": "x",
                "inicio_us": 0, "duracion_us": 1, "ventana": None, "estado": {"error": False, "http": 200, "rpc": None},
                "http": {"metodo": "GET", "url": "http://b/items?z=1&a=2", "ruta": "/items", "ruta_plantilla": None},
            },
        )
        self.assertEqual(clave_http(span), "/items?a=2&z=1")


class ArbolTests(unittest.TestCase):
    def test_raiz_funcional_operacion_completa_y_nominal(self):
        s = Sintetica()
        s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}")])])
        admision = admitir(s.leida())
        (traza,) = admision.trazas.values()
        self.assertEqual((traza.estado, traza.operacion, traza.completa, traza.nominal), ("funcional", "POST /orders", True, True))
        self.assertEqual(sorted((ll.u, ll.v, ll.destino_por) for ll in traza.llamadas), [("front", "orders", "hijo_servidor"), ("orders", "user", "hijo_servidor")])

    def test_error_en_un_hijo_hace_la_traza_no_nominal(self):
        s = Sintetica()
        s.transaccion("POST /orders", [Llamada("orders", "POST /orders", error=True)])
        (traza,) = admitir(s.leida()).trazas.values()
        self.assertFalse(traza.nominal)

    def test_dos_raices_del_servicio_de_entrada_es_ambigua(self):
        s = Sintetica()
        traza = s.transaccion("GET /a")
        s.transaccion("GET /b", traza=traza)
        self.assertEqual(admitir(s.leida()).trazas[traza].estado, "ambigua")

    def test_sin_raiz_de_entrada_es_huerfana(self):
        s = Sintetica()
        traza = s.transaccion("GET /a", [Llamada("orders", "GET /x", [Llamada("user", "GET /y")])])
        spans = [x for x in s.spans if not (x["servicio"] == "front" and x["tipo"] == "server")]
        self.assertEqual(admitir(s.leida(spans)).trazas[traza].estado, "huerfana")

    def test_raiz_extra_de_un_servicio_hoja_se_tolera(self):
        s = Sintetica()
        traza = s.transaccion("GET /a", [Llamada("orders", "GET /x")])
        servidor = next(x for x in s.spans if x["servicio"] == "orders" and x["tipo"] == "server")
        servidor["padre"] = None  # el servicio hoja no propagó el padre (Node en Online Boutique)
        admision = admitir(s.leida())
        self.assertEqual((admision.trazas[traza].completa, admision.trazas[traza].raices_extra_hoja), (True, 1))

    def test_span_con_marca_de_truncado_hace_la_traza_incompleta(self):
        """C3 (01 §1.2.3): el atributo plataforma.truncado de cualquier span deja la traza incompleta."""
        s = Sintetica()
        traza = s.transaccion("POST /orders", [Llamada("orders", "GET /x")])
        cliente = next(x for x in s.spans if x["traza"] == traza and x["tipo"] == "client")
        cliente["atributos"] = {"plataforma.truncado": {"origen": "otlp", "elementos": {"atributos": 3, "eventos": 0, "enlaces": 0}, "limite": None}}
        self.assertFalse(admitir(s.leida()).trazas[traza].completa)

    def test_raiz_extra_con_llamadas_hace_la_traza_incompleta(self):
        s = Sintetica()
        traza = s.transaccion("GET /a", [Llamada("orders", "GET /x", [Llamada("user", "GET /y")])])
        servidor = next(x for x in s.spans if x["servicio"] == "orders" and x["tipo"] == "server")
        servidor["padre"] = None
        self.assertFalse(admitir(s.leida()).trazas[traza].completa)

    def test_actividad_propia(self):
        s = Sintetica()
        s.sondeo("orders", "shipping", "GET /status", 1_000_000, 2_000_000, 4_000_000)
        estados = {t.estado for t in admitir(s.leida()).trazas.values()}
        self.assertEqual(estados, {"propia"})

    def test_traza_de_salud_se_descarta(self):
        s = Sintetica()
        s.transaccion("GET /health", [Llamada("orders", "GET /x")])
        admision = admitir(s.leida())
        self.assertEqual((admision.trazas, admision.descartes["trazas_salud"]), ({}, 1))

    def test_modelo_b3_cliente_y_servidor_comparten_id(self):
        s = Sintetica()
        s.transaccion("GET /a", [Llamada("orders", "GET /x", [Llamada("user", "GET /y")])])
        cliente = next(x for x in s.spans if x["servicio"] == "front" and x["tipo"] == "client")
        servidor = next(x for x in s.spans if x["servicio"] == "orders" and x["tipo"] == "server")
        hijo = next(x for x in s.spans if x["servicio"] == "orders" and x["tipo"] == "client")
        servidor["span"] = cliente["span"]
        servidor["padre"] = cliente["padre"]
        hijo["padre"] = cliente["span"]
        (traza,) = admitir(s.leida()).trazas.values()
        self.assertTrue(traza.completa)
        self.assertEqual({(ll.u, ll.v, ll.destino_por) for ll in traza.llamadas}, {("front", "orders", "hijo_servidor"), ("orders", "user", "hijo_servidor")})
        self.assertEqual(traza.activaciones["orders"], 1)

    def test_almacen_es_acceso_y_no_llamada(self):
        s = Sintetica()
        s.transaccion("GET /a", [Llamada("orders", "GET /x", [Llamada("orders-db", "GET /q")])])
        admision = admitir(s.leida())
        self.assertEqual(admision.accesos["orders"], {"orders-db"})
        self.assertNotIn(("orders", "orders-db"), {(ll.u, ll.v) for ll in admision.llamadas})


class ActivacionesTests(unittest.TestCase):
    def test_repeticion_entre_activaciones_no_es_multiplicidad_por_activacion(self):
        """w llama 3 veces a u y cada activación de u llama una vez a v: M_t = 1, R_t = 3 (01 §1.3.3)."""
        s = Sintetica()
        for _ in range(30):
            s.transaccion("GET /a", [Llamada("u", "GET /u/{id}", [Llamada("v", "GET /v")], veces=3)])
        m = medidas(s.leida())
        multiplicidad = m.multiplicidad("GET /a", "u", "v")
        self.assertEqual((set(multiplicidad.M), set(multiplicidad.R)), ({1}, {3}))
        self.assertEqual(set(m.multiplicidad("GET /a", "front", "u").M), {3})

    def test_plana_sin_activacion_unica_no_observa_activaciones(self):
        s = Sintetica()
        for _ in range(3):
            s.transaccion("GET /a", [Llamada("u", "GET /u/{id}", veces=2)])
        s.declarar(operacion_por_firma={"firmas": [{"secuencia": ["front: GET /u/{id}"], "operacion": "GET /a"}], "origen": "operador"})
        m = medidas(s.plana())
        self.assertIsNone(m.multiplicidad("GET /a", "front", "u").M)
        self.assertEqual(m.multiplicidad("GET /a", "front", "u").R, [2, 2, 2])

    def test_firma_en_orden_y_con_consumidor(self):
        s = Sintetica()
        s.transaccion("GET /a", [Llamada("u", "GET /p"), Llamada("v", "GET /q")])
        s.transaccion("GET /b", [Llamada("v", "GET /q"), Llamada("u", "GET /p")])
        firmas = [
            {"secuencia": ["front: GET /p", "GET /q"], "operacion": "primero p"},
            {"secuencia": ["otro: GET /q"], "operacion": "nunca"},
            {"secuencia": ["GET /q"], "operacion": "solo q"},
        ]
        s.declarar(operacion_por_firma={"firmas": firmas, "origen": "operador"})
        operaciones = sorted(t.operacion for t in admitir(s.plana()).trazas.values())
        self.assertEqual(operaciones, ["primero p", "solo q"])


class TemporalTests(unittest.TestCase):
    def test_resolucion_inferida_y_declarada(self):
        s = Sintetica(resolucion={"orders": 1000})
        s.transaccion("GET /a", [Llamada("orders", "GET /x")])
        resolucion = admitir(s.leida()).resolucion
        self.assertEqual(resolucion["orders"], (1000, "declarada"))
        self.assertEqual(resolucion["front"][1], "inferida")

    def test_clase_temporal_usa_el_maximo_de_los_fines(self):
        """Un abanico con una llamada larga abierta no es secuencial aunque una corta termine antes (01 §1.3.2)."""

        class L:
            def __init__(self, inicio, fin, id_):
                self.inicio, self.fin, self.id = inicio, fin, id_

        abanico = [L(0, 100, "a"), L(10, 20, "b"), L(30, 40, "c")]
        self.assertEqual(clase_de_activacion(abanico, 1), ("paralela", 2))
        secuencia = [L(0, 10, "a"), L(20, 30, "b")]
        self.assertEqual(clase_de_activacion(secuencia, 1)[0], "secuencial")
        self.assertEqual(clase_de_activacion(secuencia, 1000)[0], "indeterminada")


class CalidadTests(unittest.TestCase):
    def test_orf_es_local_a_la_arista(self):
        s = Sintetica()
        for _ in range(10):
            s.transaccion("GET /a", [Llamada("u", "GET /x", [Llamada("v", "GET /y")])])
        traza = s.transaccion("GET /a", [Llamada("u", "GET /x", [Llamada("w", "GET /z")])])
        s.spans = [x for x in s.spans if not (x["traza"] == traza and x["servicio"] == "front")]
        m = medidas(s.leida())
        self.assertEqual(m.orf("u", "w"), Fraction(1))
        self.assertEqual(m.orf("u", "v"), Fraction(0))


if __name__ == "__main__":
    unittest.main()
