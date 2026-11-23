import contextlib
import gzip
import io
import json
import statistics
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import generador_abierto as g
from entorno.admision import viaje_admitido


class TiendaFalsa(BaseHTTPRequestHandler):
    """Responde como el front-end lo justo para un viaje admitido."""

    protocol_version = "HTTP/1.1"
    vistos = []

    def _responder(self, estado, cuerpo=b"", galleta=None):
        self.send_response(estado)
        self.send_header("Content-Length", str(len(cuerpo)))
        if galleta:
            self.send_header("Set-Cookie", galleta)
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        TiendaFalsa.vistos.append(("GET", self.path, self.headers.get("Cookie")))
        if self.path == "/catalogue":
            filas = [{"id": "caro", "price": 99}, {"id": "barato", "price": 7.5}]
            self._responder(200, json.dumps(filas).encode())
        elif self.path == "/login":
            self._responder(200, b"", "logged_in=abc; Path=/")
        else:
            self._responder(200, b"<html></html>")

    def do_DELETE(self):
        TiendaFalsa.vistos.append(("DELETE", self.path, self.headers.get("Cookie")))
        self._responder(202)

    def do_POST(self):
        largo = int(self.headers.get("Content-Length") or 0)
        cuerpo = self.rfile.read(largo)
        TiendaFalsa.vistos.append(("POST", self.path, cuerpo.decode()))
        if self.path == "/orders":
            self._responder(201, b'{"id": "pedido-1"}')
        else:
            self._responder(201)

    def log_message(self, *args):
        pass


class ConServidor(unittest.TestCase):
    def setUp(self):
        TiendaFalsa.vistos = []
        self.servidor = ThreadingHTTPServer(("127.0.0.1", 0), TiendaFalsa)
        self.servidor.daemon_threads = True
        self.hilo = threading.Thread(target=self.servidor.serve_forever, daemon=True)
        self.hilo.start()
        self.base = f"http://127.0.0.1:{self.servidor.server_address[1]}"

    def tearDown(self):
        self.servidor.shutdown()
        self.servidor.server_close()
        self.hilo.join()


class Programa(unittest.TestCase):
    def test_la_semilla_fija_el_programa(self):
        self.assertEqual(g.programa(20, 60, 7), g.programa(20, 60, 7))
        self.assertNotEqual(g.programa(20, 60, 7), g.programa(20, 60, 8))

    def test_poisson_tiene_la_tasa_y_la_dispersion_esperadas(self):
        instantes = g.programa(40, 600, 1)
        self.assertAlmostEqual(len(instantes) / 600, 40, delta=1.0)
        gaps = [b - a for a, b in zip(instantes, instantes[1:])]
        cv = statistics.pstdev(gaps) / statistics.mean(gaps)
        self.assertAlmostEqual(cv, 1.0, delta=0.05)
        self.assertTrue(all(0 <= t < 600 for t in instantes))
        self.assertEqual(instantes, sorted(instantes))

    def test_uniforme_espacia_por_igual(self):
        instantes = g.programa(10, 5, 3, "uniforme")
        self.assertEqual(len(instantes), 50)
        gaps = {round(b - a, 9) for a, b in zip(instantes, instantes[1:])}
        self.assertEqual(gaps, {0.1})

    def test_rechaza_parametros_invalidos(self):
        with self.assertRaises(ValueError):
            g.programa(0, 10, 1)
        with self.assertRaises(ValueError):
            g.programa(10, 10, 1, "rafagas")

    def test_cuentas_por_tasa(self):
        self.assertEqual(g.cuentas_para(10), 40)
        self.assertEqual(g.cuentas_para(36.5), 73)

    def test_huella_cambia_con_el_programa(self):
        self.assertEqual(g.huella_programa([0.1, 0.2]), g.huella_programa([0.1, 0.2]))
        self.assertNotEqual(g.huella_programa([0.1, 0.2]), g.huella_programa([0.1, 0.3]))


class Viaje(unittest.TestCase):
    def test_pasos_son_el_recorrido_inscrito_sin_pausa(self):
        nombres = [f"{m} {r.split('?')[0]}" for m, r, _ in g.pasos_viaje("x")]
        self.assertEqual(nombres, ["GET /catalogue", "GET /", "GET /login", "GET /category.html", "GET /detail.html",
                                   "DELETE /cart", "POST /cart", "GET /basket.html", "POST /orders"])
        self.assertEqual(g.pasos_viaje("x")[6][2], {"id": "x", "quantity": 1})

    def test_recorte_del_pedido_conserva_el_id_de_un_cuerpo_largo(self):
        largo = json.dumps({"id": "p-1", "relleno": "x" * 2000}).encode()
        self.assertEqual(g.recorte_pedido(largo), '{"id": "p-1"}')
        self.assertEqual(g.recorte_pedido(b"error" * 200), ("error" * 200)[:400])

    def test_articulo_es_el_primero_bajo_50(self):
        self.assertEqual(g.articulo([{"id": "a", "price": 60}, {"id": "b", "price": 10}, {"id": "c", "price": 5}]), "b")
        self.assertIsNone(g.articulo([{"id": "a", "price": 60}]))

    def test_admision_coincide_con_la_inscrita(self):
        casos = [
            [("POST /cart", 201, ""), ("POST /orders", 201, '{"id": "1"}')],
            [("POST /cart", 201, ""), ("POST /orders", 406, "")],
            [("POST /cart", 500, "boom"), ("POST /orders", 201, '{"id": "1"}')],
            [("POST /cart", 201, "Cannot find item"), ("POST /orders", 201, '{"id": "1"}')],
            [("POST /cart", 201, ""), ("POST /orders", 201, "no json")],
            [("POST /cart", 201, "")],
        ]
        for caso in casos:
            compactos = [{"paso": p, "estado": e, "cuerpo": c} for p, e, c in caso]
            inscritos = [{"paso": p, "estado": e, "recorte": c, "latencia_s": 0} for p, e, c in caso]
            self.assertEqual(g.admitido(compactos), viaje_admitido(inscritos)["admitido"], caso)


class ViajeReal(ConServidor):
    def test_un_viaje_con_conexion_persistente_y_galletas(self):
        host, puerto = "127.0.0.1", self.servidor.server_address[1]
        pasos = g.viaje(host, puerto, {"username": "carga-01", "password": "p"}, "barato")
        self.assertEqual(len(pasos), 9)
        self.assertTrue(g.admitido(pasos))
        posteriores = [c for m, ruta, c in TiendaFalsa.vistos[3:] if m == "GET"]
        self.assertTrue(all(c == "logged_in=abc" for c in posteriores))
        self.assertIn('"id": "barato"', [c for m, r, c in TiendaFalsa.vistos if r == "/cart" and m == "POST"][0])

    def test_un_servidor_caido_da_un_viaje_no_admitido(self):
        pasos = g.viaje("127.0.0.1", 9, {"username": "carga-01", "password": "p"}, "x")
        self.assertFalse(g.admitido(pasos))
        self.assertTrue(all(p["estado"] is None for p in pasos))


class Resumen(unittest.TestCase):
    def _fila(self, t_prog, retraso, latencia, ok=True):
        return {"t_prog": t_prog, "retraso_s": retraso, "t_fin": t_prog + latencia, "latencia_s": latencia,
                "admitido": ok, "pedido_estado": 201 if ok else 500, "pedido_latencia_s": latencia / 2}

    def test_tasa_lograda_y_latencias_desde_lo_programado(self):
        filas = [self._fila(100 + i * 0.1, 0.001, 0.2) for i in range(100)]
        r = g.resumen_ventana(filas, 100, 110, 10)
        self.assertEqual(r["scheduled_in_window"], 100)
        self.assertEqual(r["orders_in_window"], 99)
        self.assertAlmostEqual(r["rate_ratio"], 0.99)
        self.assertTrue(r["sustained"])
        self.assertAlmostEqual(r["journey_latency_p50_s"], 0.2)
        self.assertEqual(r["latency_origin"], "scheduled")

    def test_retraso_alto_o_tasa_baja_no_sostiene(self):
        lentas = [self._fila(100 + i * 0.1, 0.2, 0.4) for i in range(100)]
        self.assertFalse(g.resumen_ventana(lentas, 100, 110, 10)["sustained"])
        pocas = [self._fila(100 + i * 0.2, 0.0, 0.1) for i in range(50)]
        self.assertFalse(g.resumen_ventana(pocas, 100, 110, 10)["sustained"])

    def test_regla_de_emision_en_paralelo(self):
        """El sorteo da menos llegadas que la media: la vigente invalida, la propuesta no (el generador cumplió)."""
        instantes = [i * 0.1 + 0.05 for i in range(95)]  # 95 llegadas programadas en 10 s a 10/s
        filas = [dict(self._fila(100 + s, 0.001, 0.2), i=i, t_ini=100 + s + 0.001) for i, s in enumerate(instantes)]
        r = g.resumen_ventana(filas, 100, 110, 10, instantes, 100)
        self.assertFalse(r["sustained"])  # 94 pedidos terminados en la ventana / 100 de la tasa nominal
        e = r["regla_emision"]
        self.assertEqual((e["programadas"], e["emitidas"], e["completadas"], e["todas_emitidas"], e["ok"]), (95, 95, 95, True, True))
        self.assertAlmostEqual(e["razon_sorteo"], 0.95)
        self.assertAlmostEqual(e["p_sorteo_menor"], g.probabilidad_poisson_menor(95, 100))
        # Una llegada programada que no se emitió (aborto): la propuesta falla aunque el resto vaya bien.
        r = g.resumen_ventana(filas[:-1], 100, 110, 10, instantes, 100)
        self.assertEqual((r["regla_emision"]["emitidas"], r["regla_emision"]["todas_emitidas"], r["regla_emision"]["ok"]), (94, False, False))
        # Retraso de arranque alto: fallan las dos.
        lentas = [dict(f, retraso_s=0.2) for f in filas]
        r = g.resumen_ventana(lentas, 100, 110, 10, instantes, 100)
        self.assertFalse(r["regla_emision"]["ok"])
        # Viajes no admitidos del mismo conjunto: la razón completadas/programadas baja de 0,97.
        malas = [dict(f, admitido=False) if f["i"] < 5 else f for f in filas]
        self.assertFalse(g.resumen_ventana(malas, 100, 110, 10, instantes, 100)["regla_emision"]["ok"])
        # Sin el programa, las programadas son las que dejaron registro y el sorteo no se informa.
        sin = g.resumen_ventana(filas, 100, 110, 10)["regla_emision"]
        self.assertEqual((sin["programa_conocido"], sin["programadas"], sin["razon_sorteo"], sin["ok"]), (False, 95, None, True))

    def test_probabilidad_de_poisson_exacta(self):
        import math

        self.assertAlmostEqual(g.probabilidad_poisson_menor(0, 2.0), math.exp(-2.0))
        self.assertAlmostEqual(g.probabilidad_poisson_menor(2, 2.0), math.exp(-2.0) * (1 + 2 + 2))
        self.assertEqual(g.probabilidad_poisson_menor(-1, 5.0), 0.0)
        # 180 s a 20 llegadas/s: P(N < 0,97 · 3600) ≈ 3,5 % (regla-generador.md).
        self.assertAlmostEqual(g.probabilidad_poisson_menor(3491, 3600.0), 0.034782, places=5)

    def test_cuenta_errores(self):
        filas = [self._fila(100, 0, 0.1), self._fila(101, 0, 0.1, ok=False)]
        self.assertEqual(g.resumen_ventana(filas, 100, 110, 1)["errors_total"], 1)


class Ejecucion(ConServidor):
    def test_ejecuta_el_programa_y_escribe_el_registro(self):
        gen = g.Generador(self.base, 25, 1.0, 5, inicio=time.time() + 0.2, n_cuentas=4)
        registros = gen.ejecutar()
        self.assertEqual(gen.item, "barato")
        self.assertEqual(len(registros), len(gen.instantes))
        self.assertTrue(all(r["admitido"] for r in registros))
        self.assertTrue(all(r["latencia_s"] >= r["retraso_s"] >= -0.001 for r in registros))
        self.assertEqual([r["cuenta"] for r in registros[:5]], ["carga-01", "carga-02", "carga-03", "carga-04", "carga-01"])
        self.assertEqual(len(registros[0]["pasos"][0]), 5)
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "r.jsonl.gz"
            g.escribir_registro(ruta, registros)
            self.assertEqual(g.leer_registro(ruta), registros)
            with gzip.open(ruta, "rt") as entrada:
                self.assertEqual(len(entrada.readlines()), len(registros))

    def test_aborta_si_no_sostiene_la_tasa(self):
        gen = g.Generador(self.base, 50, 1.0, 1, inicio=time.time() - 5, n_cuentas=2, item="barato", retraso_max_s=1.0)
        gen.ejecutar()
        self.assertIsNotNone(gen.aborto)

    def test_main_imprime_resumen_y_codigo(self):
        with tempfile.TemporaryDirectory() as tmp:
            resumen = Path(tmp) / "r.json"
            with contextlib.redirect_stdout(io.StringIO()):
                codigo = g.main(["--base", self.base, "--tasa", "10", "--duracion", "0.5", "--semilla", "2",
                                 "--inicio", str(time.time() + 0.1), "--cuentas", "2", "--resumen", str(resumen),
                                 "--registro", str(Path(tmp) / "v.jsonl.gz")])
            datos = json.loads(resumen.read_text())
        self.assertEqual(codigo, 0)
        self.assertEqual(datos["emitter"], "python")
        self.assertEqual(datos["schedule_sha256"], g.huella_programa(g.programa(10, 0.5, 2)))
        self.assertIsNone(datos["aborted"])


if __name__ == "__main__":
    unittest.main()
