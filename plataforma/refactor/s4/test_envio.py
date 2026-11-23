import http.client
import json
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from refactor.s4 import envio as e


class Banderas(unittest.TestCase):
    def test_admitidas_y_rechazadas(self):
        self.assertIsNone(e.validar_banderas("consumidor", {"modo": "aviso", "periodo_ms": 200, "trazas": True}))
        self.assertIsNone(e.validar_banderas("estado", {"modo": "sondeo", "demora_ms": 0}))
        casos = [("consumidor", {"modo": "push"}), ("consumidor", {"periodo_ms": 5}), ("consumidor", {"periodo_ms": 1.5}),
                 ("consumidor", {"periodo_ms": True}), ("consumidor", {"demora_ms": 1}), ("estado", {"periodo_ms": 100}),
                 ("estado", {"trazas": "si"}), ("estado", {"demora_ms": -1}), ("estado", [])]
        for rol, cuerpo in casos:
            self.assertIsNotNone(e.validar_banderas(rol, cuerpo), (rol, cuerpo))


class Puras(unittest.TestCase):
    def test_cambios_desde(self):
        registro = [{"seq": s} for s in range(5, 11)]
        self.assertEqual([c["seq"] for c in e.cambios_desde(registro, 0)], list(range(5, 11)))
        self.assertEqual([c["seq"] for c in e.cambios_desde(registro, 7)], [8, 9, 10])
        self.assertEqual(e.cambios_desde(registro, 10), [])
        self.assertEqual(e.cambios_desde([], 0), [])
        self.assertEqual([c["seq"] for c in e.cambios_desde(registro, 0, maximo=2)], [5, 6])

    def test_conocidos_aplica_una_vez_y_mide_el_retraso(self):
        k = e.Conocidos()
        self.assertTrue(k.aplicar({"seq": 1, "t_despacho_us": 1_000_000}, ahora_us=1_004_000))
        self.assertFalse(k.aplicar({"seq": 1, "t_despacho_us": 1_000_000}, ahora_us=1_009_000))
        self.assertTrue(k.aplicar({"seq": 3, "t_despacho_us": 2_000_000}, ahora_us=2_600_000))
        v = k.vista()
        self.assertEqual((v["cambios_aplicados"], v["duplicados"], v["cursor"]), (2, 1, 3))
        self.assertAlmostEqual(v["retraso_suma_ms"], 604.0)
        self.assertEqual(v["retraso_hist"]["5"], 1)
        self.assertEqual(v["retraso_hist"]["1000"], 1)
        self.assertEqual(v["retraso_recientes"]["max_ms"], 600.0)

    def test_cubetas_y_percentil(self):
        self.assertEqual(e.cubeta(0.3), "1")
        self.assertEqual(e.cubeta(50), "50")
        self.assertEqual(e.cubeta(10 ** 6), "inf")
        self.assertEqual(e.percentil([5, 1, 3], 0.5), 3)
        self.assertIsNone(e.percentil([], 0.5))


class SondeoSinCluster(unittest.TestCase):
    """El papel «estado» sirve el feed por HTTP y el consumidor lo sondea y aplica los cambios."""

    def setUp(self):
        self.rol_previo, self.papel_previo = e.ROL, e.papel
        e.ROL = "estado"
        e.banderas.update({"modo": "sondeo", "trazas": False, "demora_ms": 0})
        e.papel = e.Estado()
        self.servidor = ThreadingHTTPServer(("127.0.0.1", 0), e.Manejador)
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
        self.puerto = self.servidor.server_address[1]

    def tearDown(self):
        self.servidor.shutdown()
        self.servidor.server_close()
        e.ROL, e.papel = self.rol_previo, self.papel_previo

    def _http(self, metodo, ruta, cuerpo=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=5)
        try:
            conn.request(metodo, ruta, body=None if cuerpo is None else json.dumps(cuerpo))
            r = conn.getresponse()
            return r.status, json.loads(r.read())
        finally:
            conn.close()

    def test_feed_consulta_y_control(self):
        for i in range(3):
            e.papel._despachar({"id": f"p{i}", "name": "c"})
        codigo, r = self._http("GET", "/envios/estado?desde=1")
        self.assertEqual(codigo, 200)
        self.assertEqual((r["ultimo"], [c["seq"] for c in r["cambios"]]), (3, [2, 3]))
        self.assertEqual(self._http("GET", "/envios/p1")[1]["seq"], 2)
        self.assertEqual(self._http("GET", "/envios/x")[0], 404)
        self.assertEqual(self._http("POST", "/admin/brazo", {"periodo_ms": 100})[0], 400)
        codigo, estado = self._http("POST", "/admin/brazo", {"demora_ms": 0})
        self.assertEqual((codigo, estado["modo"], estado["ultimo"]), (200, "sondeo", 3))

        previa = e.ESTADO_URL
        e.ESTADO_URL = f"http://127.0.0.1:{self.puerto}"
        try:
            s = e.Seguimiento()
            antes = dict(e.contadores)
            s.consultar()
            s.consultar()
            e.papel._despachar({"id": "p3", "name": "c"})
            s.consultar()
        finally:
            e.ESTADO_URL = previa
            if s.conn is not None:
                s.conn.close()
        v = s.conocidos.vista()
        self.assertEqual((v["cambios_aplicados"], v["cursor"]), (4, 4))
        self.assertEqual(e.contadores["sondeos"] - antes.get("sondeos", 0), 3)
        self.assertEqual(e.contadores["sondeos_sin_cambio"] - antes.get("sondeos_sin_cambio", 0), 1)


if __name__ == "__main__":
    unittest.main()
