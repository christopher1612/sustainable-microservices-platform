"""Pruebas sin clúster del generador de Online Boutique (viaje_boutique.py)."""

import contextlib
import gzip
import io
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from entorno import viaje_boutique as vb

PAGINA_PEDIDO = """<main><h3>
                        Your order is complete!
                    </h3>
            <div class="row"><div class="col-6 pl-md-0">
                    Confirmation #
                </div>
                <div class="col-6 pr-md-0 text-right">
                    0f1e2d3c-0000-11ef-8000-000000000001
                </div></div>
            <div class="row"><div class="col-6 pl-md-0">
                    Total Paid
                </div>
                <div class="col-6 pr-md-0 text-right">
                    &euro;123.45
                </div></div></main>"""


class FrontendFalso(BaseHTTPRequestHandler):
    """Imita las rutas del viaje y anota cada petición (método, ruta, cookies, formulario)."""

    peticiones = []
    falla_pedido = set()  # sesiones cuyo pedido devuelve 500

    def log_message(self, *args):
        pass

    def _galletas(self):
        out = {}
        for parte in (self.headers.get("Cookie") or "").split(";"):
            if "=" in parte:
                k, v = parte.strip().split("=", 1)
                out[k] = v
        return out

    def _responder(self, codigo, cuerpo=b"", cabeceras=()):
        self.send_response(codigo)
        for k, v in cabeceras:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        FrontendFalso.peticiones.append(("GET", self.path, self._galletas(), None))
        self._responder(200, b"<html>pagina</html>")

    def do_POST(self):
        largo = int(self.headers.get("Content-Length") or 0)
        form = parse_qs(self.rfile.read(largo).decode())
        galletas = self._galletas()
        FrontendFalso.peticiones.append(("POST", self.path, galletas, form))
        if self.path == "/cart":
            self._responder(302, cabeceras=(("Location", "/cart"),))
        elif self.path == "/cart/empty":
            self._responder(302, cabeceras=(("Location", "/"),))
        elif galletas.get("shop_session-id") in FrontendFalso.falla_pedido:
            self._responder(500, b"error")
        else:
            self._responder(200, PAGINA_PEDIDO.encode())


class ConServidor(unittest.TestCase):
    def setUp(self):
        FrontendFalso.peticiones = []
        FrontendFalso.falla_pedido = set()
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), FrontendFalso)
        self.hilo = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.hilo.start()
        self.puerto = self.srv.server_address[1]

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.hilo.join()


class Viaje(ConServidor):
    def test_pasos_cookies_y_formularios(self):
        pasos = vb.viaje("127.0.0.1", self.puerto, vb.sesion(3), "0PUK6V6EV0", "1YMWWN1N4O", "EUR")
        self.assertEqual([p["paso"] for p in pasos],
                         ["GET /", "GET /product/{id}", "POST /cart", "GET /cart", "GET /product/{id}", "POST /cart",
                          "GET /cart", "POST /cart/checkout"])
        self.assertEqual([p["estado"] for p in pasos], [200, 200, 302, 200, 200, 302, 200, 200])
        self.assertTrue(vb.admitido(pasos))
        pedido = pasos[-1]
        self.assertEqual(pedido["confirmacion"], "0f1e2d3c-0000-11ef-8000-000000000001")
        self.assertEqual(pedido["total"], "&euro;123.45")
        rutas = [(m, r) for m, r, _, _ in FrontendFalso.peticiones]
        self.assertEqual(rutas[1], ("GET", "/product/0PUK6V6EV0"))
        self.assertEqual(rutas[4], ("GET", "/product/1YMWWN1N4O"))
        for _, _, galletas, _ in FrontendFalso.peticiones:
            self.assertEqual(galletas, {"shop_session-id": "00000000-0000-4000-8000-000000000003", "shop_currency": "EUR"})
        self.assertEqual(FrontendFalso.peticiones[2][3], {"product_id": ["0PUK6V6EV0"], "quantity": ["1"]})
        self.assertEqual(FrontendFalso.peticiones[7][3]["credit_card_number"], ["4432801561520454"])

    def test_limpieza_antepone_vaciar_el_carrito(self):
        pasos = vb.viaje("127.0.0.1", self.puerto, vb.sesion(0), "0PUK6V6EV0", "1YMWWN1N4O", "USD", limpiar=True)
        self.assertEqual(pasos[0]["paso"], "limpieza")
        self.assertEqual(FrontendFalso.peticiones[0][1], "/cart/empty")
        self.assertEqual(len(pasos), 9)

    def test_generador_completo_y_resumen(self):
        FrontendFalso.falla_pedido = {vb.sesion(1)}
        with tempfile.TemporaryDirectory() as d:
            registro, resumen = Path(d) / "v.jsonl.gz", Path(d) / "r.json"
            with contextlib.redirect_stdout(io.StringIO()):
                codigo = vb.main(["--base", f"http://127.0.0.1:{self.puerto}", "--tasa", "20", "--duracion", "1",
                                  "--semilla", "5", "--proceso", "uniforme", "--sesiones", "4", "--registro", str(registro),
                                  "--resumen", str(resumen)])
            self.assertEqual(codigo, 0)
            r = json.loads(resumen.read_text())
            with gzip.open(registro, "rt") as f:
                filas = [json.loads(x) for x in f]
        self.assertEqual(r["arrivals"], len(filas))
        self.assertEqual(r["system"], "online-boutique")
        malos = [f for f in filas if not f["admitido"]]
        self.assertTrue(malos and all(f["sesion"] == 1 for f in malos))
        # Tras un fallo, el viaje siguiente de la sesión 1 empieza con la limpieza.
        sesion1 = [f for f in filas if f["sesion"] == 1]
        self.assertTrue(all(f.get("limpieza") for f in sesion1[1:]))
        self.assertFalse(any(f.get("limpieza") for f in filas if f["sesion"] != 1))
        self.assertEqual(r["orders_201_total"], len(filas) - len(malos))
        self.assertEqual(r["errors_total"], len(malos))
        self.assertIn("GET /cart", r["latencia_por_paso"])
        for clave in ("rate_ratio", "sustained", "orders_in_window", "journey_latency_p95_s", "schedule_sha256", "keys"):
            self.assertIn(clave, r)
        self.assertEqual(filas[0]["productos"], ["0PUK6V6EV0", "1YMWWN1N4O"])


class Claves(unittest.TestCase):
    def test_rotacion_por_omision(self):
        pares, divisas, sesiones, res = vb.asignar_claves(None, 20, 4)
        self.assertEqual(pares[0], (vb.PRODUCTOS[0], vb.PRODUCTOS[1]))
        self.assertEqual(pares[8], (vb.PRODUCTOS[8], vb.PRODUCTOS[0]))
        self.assertTrue(all(a != b for a, b in pares))
        self.assertEqual(set(divisas), {"EUR"})
        self.assertEqual(sesiones[:5], [0, 1, 2, 3, 0])
        self.assertEqual(res["productos_distintos"], 9)

    def test_sorteos_deterministas_y_distintos(self):
        spec = {"productos": {"distribucion": "zipf", "s": 1.0},
                "divisas": {"distribucion": "uniforme", "valores": ["EUR", "JPY"]}, "semilla": 3}
        a = vb.asignar_claves(spec, 500, 40)
        b = vb.asignar_claves(spec, 500, 40)
        self.assertEqual(a[3]["asignacion_sha256"], b[3]["asignacion_sha256"])
        self.assertTrue(all(x != y for x, y in a[0]))
        self.assertEqual(set(a[1]), {"EUR", "JPY"})
        c = vb.asignar_claves(dict(spec, semilla=4), 500, 40)
        self.assertNotEqual(a[3]["asignacion_sha256"], c[3]["asignacion_sha256"])

    def test_rechaza_divisa_fuera_de_la_lista_blanca(self):
        with self.assertRaises(ValueError):
            vb.asignar_claves({"divisas": {"distribucion": "fija", "valor": "XXX"}}, 1, 1)
        with self.assertRaises(ValueError):
            vb.asignar_claves({"productos": {"distribucion": "otra"}}, 1, 1)


class Pedido(unittest.TestCase):
    def test_leer_pedido(self):
        self.assertEqual(vb.leer_pedido(PAGINA_PEDIDO), ("0f1e2d3c-0000-11ef-8000-000000000001", "&euro;123.45"))
        self.assertEqual(vb.leer_pedido("<html>error</html>"), (None, None))

    def test_admision(self):
        base = [{"paso": "GET /", "estado": 200}, {"paso": vb.PASO_PEDIDO, "estado": 200, "confirmacion": "x"}]
        self.assertTrue(vb.admitido(base))
        self.assertFalse(vb.admitido([dict(base[0], estado=500), base[1]]))
        self.assertFalse(vb.admitido([base[0], dict(base[1], confirmacion=None)]))
        self.assertFalse(vb.admitido(base[:1]))

    def test_sesiones(self):
        self.assertEqual(vb.sesiones_para(10), 40)
        self.assertEqual(vb.sesiones_para(30.5), 61)
        self.assertEqual(vb.sesion(12), "00000000-0000-4000-8000-000000000012")


if __name__ == "__main__":
    unittest.main()
