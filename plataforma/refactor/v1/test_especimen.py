"""Pruebas del espécimen de V1 sin clúster: banderas, cuerpos y, de extremo a extremo, los ocho servicios en
este proceso, sus spans Zipkin v2 recolectados con `plataforma recolectar archivos` y diagnosticados con el
motor, comparados con el estado esperado de la tabla inscrita (07 §7.1) para las filas que no dependen
del tiempo de pared (R2, R4 y las escrituras de R5)."""

import http.client
import json
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "plataforma"))
from refactor.v1 import especimen as e  # noqa: E402

DECLARACIONES = Path(__file__).resolve().parent / "declaraciones"


class Banderas(unittest.TestCase):
    def test_admitidas_y_rechazadas(self):
        self.assertIsNone(e.validar_banderas({}))
        self.assertIsNone(e.validar_banderas({"op": "bucle", "j": 6, "paralelo": True, "trazas": True}))
        self.assertIsNone(e.validar_banderas({"op": "cache", "k": 100, "escritura_s": 60}))
        self.assertIsNone(e.validar_banderas({"sondeo_s": 0.5, "salud_s": 1}))
        for malo in ([], {"x": 1}, {"op": "lote"}, {"j": 0}, {"j": 65}, {"j": 2.0}, {"j": True}, {"cuartos": 5},
                     {"trazas": 1}, {"sondeo_s": 0.05}, {"sondeo_s": 601}, {"op": "cache"}, {"relleno_kib": -1}):
            self.assertIsNotNone(e.validar_banderas(malo), malo)

    def test_el_cuerpo_sustituye_el_estado(self):
        s = e.Servicio("v1-entrada", sumidero=[])
        self.assertIsNone(s.fijar({"op": "bucle", "j": 3}))
        self.assertIsNone(s.fijar({"trazas": True}))
        self.assertEqual((s.banderas["op"], s.banderas["j"], s.banderas["trazas"]), ("base", 1, True))
        self.assertIsNotNone(s.fijar({"j": 0}))
        self.assertTrue(s.banderas["trazas"])  # un cuerpo rechazado no cambia nada


class Puras(unittest.TestCase):
    def test_llamadas_por_operacion(self):
        b = e.banderas_de
        self.assertEqual(e.llamadas_de(b({}), 7), [("prov", "GET", "/items/7")])
        self.assertEqual(e.llamadas_de(b({"op": "bucle", "j": 3}), 2), [("prov", "GET", f"/items/{x}") for x in (6, 7, 8)])
        self.assertEqual([r for _, _, r in e.llamadas_de(b({"op": "comp", "j": 3}), 5)], ["/comp1/5", "/comp2/5", "/comp3/5"])
        rama = b({"op": "rama", "j": 3, "cuartos": 1})
        self.assertEqual([len(e.llamadas_de(rama, i)) for i in range(8)], [3, 1, 1, 1, 3, 1, 1, 1])
        self.assertEqual(e.llamadas_de(b({"op": "medio", "j": 3}), 1), [("medio", "GET", f"/medio/{x}") for x in (3, 4, 5)])
        self.assertEqual(e.llamadas_de(b({"op": "cache", "k": 10}), 23), [("prov", "GET", "/datos/3")])
        self.assertEqual(e.llamadas_de(b({"op": "perfil"}), 123), [("prov", "GET", "/perfil/23")])

    def test_perfil(self):
        self.assertEqual(len(e.perfil(0)), 300)
        self.assertEqual(len(e.perfil(99)), 300)
        for kib in (1, 4, 16, 64):
            self.assertEqual(len(e.perfil(7, kib)), 300 + 13 + 1024 * kib)
            self.assertEqual(json.loads(e.perfil(7, kib))["relleno"][:3], "abc")
        self.assertEqual(json.loads(e.perfil(7, 4))["id"], "0007")

    def test_truncado_a_milisegundos(self):
        self.assertEqual(e.truncar_ms(1_000_123_456, 1_000_124_000), (1_000_123_000, 1))
        self.assertEqual(e.truncar_ms(1_000_123_456, 1_000_126_999), (1_000_123_000, 3000))


class Malla:
    """Los ocho servicios del espécimen en este proceso, con un sumidero común de spans."""

    def __init__(self):
        self.spans = []
        self.servicios = {n: e.Servicio(n, sumidero=self.spans, instancia=f"{n}-0") for n in e.SERVICIOS}
        self.servidores = {n: e.servidor(s, 0, "127.0.0.1") for n, s in self.servicios.items()}
        self.puertos = {n: srv.server_address[1] for n, srv in self.servidores.items()}
        direcciones = {n: f"http://127.0.0.1:{p}" for n, p in self.puertos.items()}
        for s in self.servicios.values():
            s.direcciones = direcciones
        for srv in self.servidores.values():
            threading.Thread(target=srv.serve_forever, daemon=True).start()

    def pedir(self, nombre, metodo, ruta, cuerpo=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.puertos[nombre], timeout=10)
        conn.request(metodo, ruta, body=json.dumps(cuerpo).encode() if cuerpo is not None else None)
        r = conn.getresponse()
        datos = r.read()
        conn.close()
        return r.status, datos

    def fijar(self, banderas):
        for nombre in e.SERVICIOS:
            estado, datos = self.pedir(nombre, "POST", "/admin/brazo", {"trazas": True, **banderas.get(nombre, {})})
            assert estado == 200, datos
        self.spans.clear()

    def viajes(self, n, servicio="v1-entrada", ruta="/v1/viaje"):
        for i in range(n):
            estado, _ = self.pedir(servicio, "GET", f"{ruta}?i={i}")
            assert estado == 200

    def cerrar(self):
        for srv in self.servidores.values():
            srv.shutdown()
            srv.server_close()


def diagnosticar(spans, declaraciones, directorio):
    """Recolecta un Zipkin v2 JSON con el archivo de declaraciones y lo diagnostica: {id: resultado}."""
    zipkin = Path(directorio) / "zipkin.json"
    zipkin.write_text(json.dumps(spans))
    obs = Path(directorio) / "obs"
    r = subprocess.run([sys.executable, "-m", "plataforma", "recolectar", "archivos", "--zipkin", str(zipkin),
                        "--declaraciones", str(declaraciones), "--salida", str(obs)], capture_output=True, text=True, cwd=RAIZ)
    if r.returncode != 0:
        raise AssertionError(r.stdout + r.stderr)
    d = subprocess.run([sys.executable, "-m", "plataforma", "diagnosticar", "--json", str(obs / "observacion.json")],
                       capture_output=True, text=True, cwd=RAIZ)
    if d.returncode != 0:
        raise AssertionError(d.stdout + d.stderr)
    return {x["id"]: x for x in json.loads(d.stdout)["resultados"]}


class DeExtremoAExtremo(unittest.TestCase):
    """Espécimen real (HTTP en 127.0.0.1) → spans Zipkin v2 → recolección → motor."""

    @classmethod
    def setUpClass(cls):
        cls.malla = Malla()
        cls.tmp = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.malla.cerrar()
        cls.tmp.cleanup()

    def celda(self, nombre, banderas, n=40, declaraciones="especimen.json", **viaje):
        self.malla.fijar(banderas)
        self.malla.viajes(n, **viaje)
        time.sleep(0.05)
        directorio = Path(self.tmp.name) / nombre
        directorio.mkdir()
        return diagnosticar(list(self.malla.spans), DECLARACIONES / declaraciones, directorio)

    def test_apagado_no_hay_spans_ni_llamadas(self):
        for nombre in e.SERVICIOS:
            self.malla.pedir(nombre, "POST", "/admin/brazo", {})
        self.malla.spans.clear()
        time.sleep(0.3)
        self.assertEqual(self.malla.spans, [])
        self.assertEqual(sum(s.contadores["llamadas"] for s in self.malla.servicios.values()), 0)

    def test_bucle_secuencial_y_paralelo(self):
        for j in (2, 6):
            with self.subTest(j=j, paralelo=False):
                r = self.celda(f"bucle-{j}", {"v1-entrada": {"op": "bucle", "j": j}})["R2|GET /v1/viaje|v1-entrada->v1-prov"]
                self.assertEqual((r["estado"], r["calificadores"]["variante"], r["calificadores"]["clase_temporal"]["predominante"]),
                                 ("emitida", "lote", "secuencial"))
            with self.subTest(j=j, paralelo=True):
                r = self.celda(f"paralelo-{j}", {"v1-entrada": {"op": "bucle", "j": j, "paralelo": True}})["R2|GET /v1/viaje|v1-entrada->v1-prov"]
                self.assertEqual(r["estado"], "emitida")
                self.assertIn(r["calificadores"]["clase_temporal"]["predominante"], ("paralela", "variable"))

    def test_base_no_emite(self):
        r = self.celda("base", {})["R2|GET /v1/viaje|v1-entrada->v1-prov"]
        self.assertEqual(r["estado"], "no_emitida")

    def test_composicion(self):
        r = self.celda("comp-3", {"v1-entrada": {"op": "comp", "j": 3}})["R2|GET /v1/viaje|v1-entrada->v1-prov"]
        self.assertEqual((r["estado"], r["calificadores"]["variante"]), ("emitida", "composicion"))

    def test_rama_frontera(self):
        for cuartos, estado in ((1, "no_emitida"), (2, "emitida"), (3, "emitida")):
            with self.subTest(cuartos=cuartos):
                r = self.celda(f"rama-{cuartos}", {"v1-entrada": {"op": "rama", "j": 3, "cuartos": cuartos}})
                self.assertEqual(r["R2|GET /v1/viaje|v1-entrada->v1-prov"]["estado"], estado)

    def test_repeticion_entre_activaciones(self):
        r = self.celda("medio", {"v1-entrada": {"op": "medio", "j": 3}})
        self.assertEqual(r["R2|GET /v1/viaje|v1-medio->v1-prov"]["estado"], "no_emitida")
        self.assertEqual(r["R2|GET /v1/viaje|v1-entrada->v1-medio"]["estado"], "emitida")
        r1 = r["R1|v1-medio->v1-prov"]
        self.assertTrue(r1["terminos"][0]["verdad"])
        self.assertEqual(r1["estado"], "abstenida")  # sin cpu.stat ni manifiestos fuera del clúster

    def test_relleno(self):
        for kib, estado in ((0, "no_emitida"), (1, "no_emitida"), (4, "emitida")):
            with self.subTest(kib=kib):
                r = self.celda(f"perfil-{kib}", {"v1-entrada": {"op": "perfil"}, "v1-prov": {"relleno_kib": kib}})
                self.assertEqual(r["R4|v1-entrada->v1-prov|GET /perfil/{id}|respuesta"]["estado"], estado)

    def test_escrituras_y_no_tolera(self):
        self.malla.fijar({"v1-entrada": {"op": "cache", "k": 10}})
        self.malla.viajes(40)
        self.malla.servicios["v1-entrada"]._propia("temporizador escritura", [("prov", "PUT", "/datos/0")])
        directorio = Path(self.tmp.name) / "escritura"
        directorio.mkdir()
        r = diagnosticar(list(self.malla.spans), DECLARACIONES / "especimen.json", directorio)["R5|v1-entrada->v1-prov|GET /datos/{id}"]
        self.assertEqual(r["estado"], "no_emitida")
        self.assertEqual(r["terminos"][2]["valor"], "1")
        directorio = Path(self.tmp.name) / "no-tolera"
        directorio.mkdir()
        r = diagnosticar(list(self.malla.spans), DECLARACIONES / "especimen-no-tolera.json", directorio)["R5|v1-entrada->v1-prov|GET /datos/{id}"]
        self.assertEqual((r["estado"], r["guarda"]["id"]), ("bloqueada", "G5"))

    def test_par_ajeno_y_resolucion(self):
        self.malla.fijar({"v1-entrada": {"op": "bucle", "j": 2, "paralelo": True, "resolucion_ms": True}})
        self.malla.viajes(5)
        self.malla.viajes(5, servicio="v1-ajeno-a", ruta="/ajeno/viaje")
        raices = [s for s in self.malla.spans if "parentId" not in s]
        self.assertEqual(sorted({(s["localEndpoint"]["serviceName"], s.get("kind")) for s in raices}),
                         [("v1-ajeno-a", None), ("v1-entrada", "SERVER")])
        entrada = [s for s in self.malla.spans if s["localEndpoint"]["serviceName"] == "v1-entrada"]
        self.assertTrue(all(s["timestamp"] % 1000 == 0 and s["tags"]["trazado.resolucion_us"] == "1000" for s in entrada))
        prov = [s for s in self.malla.spans if s["localEndpoint"]["serviceName"] == "v1-prov"]
        self.assertTrue(all(s["tags"]["trazado.resolucion_us"] == "1" for s in prov))


if __name__ == "__main__":
    unittest.main()


class CensoTolerante(unittest.TestCase):
    """Un corte de Jaeger durante la consulta deja la celda marcada como fallida en lugar de detener el arnés."""

    def test_corte_transitorio(self):
        import http.client
        from unittest import mock

        from refactor.v1 import censo

        def corte(*a, **k):
            raise http.client.RemoteDisconnected("Remote end closed connection without response")

        reinicios = iter([{"jaeger-0": 20}, {"jaeger-0": 21}])
        with mock.patch.object(censo, "_censar_sistema", corte), mock.patch.object(censo, "volcar_manifiestos", lambda *a: None), \
                mock.patch.object(censo, "estado_especimen", lambda ns: {}), mock.patch.object(censo, "_reinicios_jaeger_de", lambda ns: next(reinicios)):
            r = censo.censar("ss-x", "http://10.0.0.1:30113", 60, 1.5, variante={"tipo": "sistema", "sistema": "sock-shop", "nodeport": 30103})
        self.assertTrue(r["error"].startswith("RemoteDisconnected"))
        self.assertIs(r["jaeger_estable"], False)
        self.assertIsNone(r["archivo_trazas"])
        with mock.patch.object(censo, "_censar_sistema", lambda *a: (_ for _ in ()).throw(KeyError("x"))), \
                mock.patch.object(censo, "volcar_manifiestos", lambda *a: None), mock.patch.object(censo, "_reinicios_jaeger_de", lambda ns: None):
            with self.assertRaises(KeyError):  # un error de programa no se oculta
                censo.censar("ss-x", "http://10.0.0.1:30113", 60, 1.5, variante={"tipo": "sistema", "sistema": "sock-shop", "nodeport": 30103})
