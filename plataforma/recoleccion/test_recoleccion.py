"""De extremo a extremo: del censo del front-end trazado a la observación y al diagnóstico; línea de comandos y modo en vivo."""

import contextlib
import gzip
import io
import json
import shutil
import tempfile
import threading
import unittest
from collections import Counter
from fractions import Fraction
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..cli import main as cli
    from ..dependencias.aristas import edges_from_jaeger
    from ..modelo.observacion import leer_observacion
    from ..operaciones.diagnostico import diagnosticar
    from ..operaciones.trazas import admitir
else:
    from catalogo import cargar_catalogo
    from cli import main as cli
    from dependencias.aristas import edges_from_jaeger
    from modelo.observacion import leer_observacion
    from operaciones.diagnostico import diagnosticar
    from operaciones.trazas import admitir

from . import arnes, instantaneas
from .apoyo_pruebas import censo_reconstruido

AQUI = Path(__file__).resolve().parent
DATOS = AQUI / "datos"
SOCK = AQUI.parent / "entorno" / "campana" / "declaraciones" / "sock-shop.json"
BOUTIQUE = AQUI.parent / "entorno" / "campana" / "declaraciones" / "online-boutique.json"

# Requisitos cuya falta no es un dato que el censo tenga: sin ventana de silencio (sin_silencio), sin
# declaración (proyección, tolerancia G5), sin instancia por span ni huella de respuesta (trazas.js y
# Sleuth no las emiten) y sin tamaños en los spans de orders (spans_con_tamano 0 en el censo).
NO_CAPTURADOS = {"sin_silencio", "proyeccion_no_declarada", "tolerancia_no_declarada", "instancia_del_consumidor", "huella_de_respuesta", "tamanos_incompletos"}


def _ejecutar(*argumentos):
    salida, errores = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(errores):
        codigo = cli(list(argumentos))
    return codigo, salida.getvalue(), errores.getvalue()


class CensoDeExtremoAExtremoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.carpeta = Path(cls._tmp.name)
        cls.resumen = json.loads((DATOS / "censo-frontend.json").read_text(encoding="utf-8"))
        cls.leida, cls.avisos, cls.destino = instantaneas.observacion_censo(cls.carpeta)
        cls.informe = diagnosticar(cls.leida, cargar_catalogo(), commit=None, base=cls.destino)
        cls.admision = admitir(cls.leida)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_la_reconstruccion_reproduce_el_resumen_del_censo(self):
        """El volcado reconstruido da, por el mismo código del censo, las cifras del resumen real."""
        payload = json.loads((self.carpeta / "entrada" / "censo-jaeger.json").read_text(encoding="utf-8"))
        aristas = [dict(a, por_viaje=round(a["calls"] / 150, 3)) for a in edges_from_jaeger(payload)]
        self.assertEqual(aristas, self.resumen["aristas"])
        self.assertEqual(len(payload["data"]), self.resumen["trazas"])
        try:
            if __package__ and "." in __package__:
                from ..entorno.frontend_trazas import censo
            else:
                from entorno.frontend_trazas import censo
        except ImportError:  # pragma: no cover - el módulo del arnés es de otra ruta
            self.skipTest("frontend_trazas.censo no disponible")
        analisis = censo.analizar(payload)
        self.assertEqual(analisis["enlaces"], self.resumen["enlaces_front_end"])
        self.assertEqual(analisis["raices"], self.resumen["operaciones_de_entrada"])
        self.assertEqual(censo.por_pedido(analisis["clientes_hacia"], 150), self.resumen["peticiones_por_pedido_clientes"])

    def test_observacion_de_una_sola_fuente_con_arbol(self):
        documento = self.leida.documento
        self.assertEqual([(f.id, f.tipo, f.limite, f.truncada) for f in documento.fuentes], [("jaeger-censo", "jaeger", 5000, False)])
        self.assertEqual((documento.version, documento.trazado.estructura), ("1.1.0", "arbol"))
        self.assertEqual([(c.ventana, c.conteo) for c in documento.unidad_funcional.conteo_externo], [("censo", 150)])
        self.assertEqual(len(self.leida.spans), 6191)
        clientes = [s for s in self.leida.spans if s.tipo == "client"]
        self.assertTrue(all(s.destino is not None for s in clientes))
        self.assertEqual(Counter(s.destino.por for s in clientes), Counter({"hijo_servidor": len(clientes)}))

    def test_el_grafo_sale_completo_de_una_sola_fuente(self):
        aristas = {(fila.u, fila.v): fila.llamadas for fila in self.informe.aristas}
        self.assertEqual(
            aristas,
            {("front-end", "carts"): 450, ("front-end", "catalogue"): 301, ("front-end", "orders"): 150, ("front-end", "user"): 600,
             ("orders", "carts"): 150, ("orders", "payment"): 150, ("orders", "shipping"): 150, ("orders", "user"): 450},
        )
        self.assertEqual(self.informe.calidad.trazas.admitidas, 1389)

    def test_siete_peticiones_a_user_por_pedido(self):
        a_user = Counter(ll.u for ll in self.admision.llamadas if ll.v == "user")
        pedidos = self.leida.documento.unidad_funcional.conteo_externo[0].conteo
        self.assertEqual(Fraction(sum(a_user.values()), pedidos), 7)
        self.assertEqual((Fraction(a_user["front-end"], pedidos), Fraction(a_user["orders"], pedidos)), (4, 3))

    def test_exclusividad_con_cobertura_comprobada(self):
        fila = next(f for f in self.informe.aristas if (f.u, f.v) == ("orders", "user"))
        self.assertEqual((fila.ex, fila.cob_v), ("3/7", "1"))
        self.assertEqual(sorted(fila.consumidores_v), ["front-end", "orders"])
        r1 = next(r for r in self.informe.resultados if r.id == "R1|orders->user")
        self.assertEqual(r1.estado, "no_emitida")
        self.assertIn(("ex = 1", "3/7", False), [(t.nombre, t.valor, t.verdad) for t in r1.terminos])

    def test_r2_sobre_las_siete_lecturas(self):
        emitidas = {r.id for r in self.informe.resultados if r.estado == "emitida"}
        self.assertEqual(emitidas, {"R2|POST /orders|front-end->user", "R2|POST /orders|orders->user"})

    def test_nada_se_abstiene_por_un_dato_que_la_captura_tiene(self):
        for resultado in self.informe.resultados:
            if resultado.estado != "abstenida":
                continue
            with self.subTest(resultado=resultado.id):
                motivos = {r.split(" ")[0] for r in resultado.requisitos_faltantes}
                self.assertLessEqual(motivos, NO_CAPTURADOS)
                if "tamanos_incompletos" in motivos:
                    self.assertEqual(resultado.alcance.u, "orders")

    def test_truncada_no_es_evaluable(self):
        with tempfile.TemporaryDirectory() as carpeta:
            leida, avisos, destino = instantaneas.observacion_censo(carpeta, limite=1389)
            self.assertTrue(leida.documento.fuentes[0].truncada)
            self.assertTrue(any("no es evaluable" in a for a in avisos))
            codigo, _, errores = _ejecutar("diagnosticar", str(destino / "observacion.json"))
            self.assertEqual(codigo, 2)
            self.assertIn("fuente_truncada:jaeger-censo", errores)

    def test_escritura_determinista(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            primera = instantaneas.observacion_censo(a)[2]
            segunda = instantaneas.observacion_censo(b)[2]
            for nombre in ("observacion.json", "spans.jsonl.gz"):
                self.assertEqual((primera / nombre).read_bytes(), (segunda / nombre).read_bytes(), nombre)


class CensoYVentanasTests(unittest.TestCase):
    """Un registro con un censo trazado y ventanas medidas sin trazado: la prioridad se calcula."""

    def test_censo_y_ventanas_del_arnes_en_una_observacion(self):
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta = Path(carpeta)
            registro = json.loads((DATOS / "humo-bloque-recorte.json").read_text(encoding="utf-8"))
            registro["steps"]["censo"] = {"type": "census", "final": True, **json.loads((DATOS / "censo-frontend.json").read_text(encoding="utf-8"))}
            (carpeta / "registro.json").write_text(json.dumps(registro), encoding="utf-8")
            resumen = json.loads((DATOS / "censo-frontend.json").read_text(encoding="utf-8"))
            (carpeta / "jaeger.json").write_text(json.dumps(censo_reconstruido(resumen)), encoding="utf-8")
            codigo, salida, errores = _ejecutar(
                "recolectar", "arnes", "--declaraciones", str(SOCK), "--salida", str(carpeta / "obs"), "--registro", str(carpeta / "registro.json"),
                "--incluir-invalidas", "--censo", "censo", "--trazas", str(carpeta / "jaeger.json"), "--limite", "5000",
            )
            self.assertEqual(codigo, 0, errores)
            leida = leer_observacion(carpeta / "obs" / "observacion.json")
            tramos = Counter((v.tramo, v.trazado) for v in leida.documento.ventanas)
            self.assertEqual((tramos[("meseta", True)], tramos[("meseta", False)]), (1, 4))
            informe = diagnosticar(leida, cargar_catalogo(), commit=None, base=carpeta / "obs")
            self.assertEqual(informe.prioridad.estado, "calculada")
            self.assertEqual(len(informe.prioridad.ventanas_diagnostico), 4)
            filas = {f.resultado_id: f for f in informe.prioridad.orden}
            self.assertIsNotNone(filas["R2|POST /orders|orders->user"].W)
            self.assertIsNotNone(filas["R2|POST /orders|orders->user"].instrucciones_uf)


class LineaDeComandosTests(unittest.TestCase):
    def test_archivos_con_jaeger_y_manifiestos(self):
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta = Path(carpeta)
            volcado = {"kind": "List", "items": [{"kind": "Deployment", "metadata": {"name": "checkoutservice", "labels": {"app": "checkoutservice"}}, "spec": {"replicas": 1}, "status": {"replicas": 1}}]}
            (carpeta / "deploy.json").write_text(json.dumps(volcado), encoding="utf-8")
            codigo, salida, errores = _ejecutar(
                "recolectar", "archivos", "--declaraciones", str(BOUTIQUE), "--salida", str(carpeta / "obs"), "--jaeger", str(DATOS / "boutique-factibilidad-recorte.json.gz"),
                "--manifiestos", f"meseta:{carpeta / 'deploy.json'}", "--json",
            )
            self.assertEqual(codigo, 0, errores)
            resumen = json.loads(salida)
            self.assertEqual([f["tipo"] for f in resumen["fuentes"]], ["jaeger", "manifiestos"])
            self.assertTrue(any("límite de la consulta desconocido" in a for a in resumen["avisos"]))
            leida = leer_observacion(carpeta / "obs" / "observacion.json")
            self.assertEqual(leida.documento.manifiestos.despliegues[0].replicas_por_ventana, {"meseta": [1, 1]})
            codigo, _, errores = _ejecutar("diagnosticar", str(carpeta / "obs" / "observacion.json"))
            self.assertEqual(codigo, 0, errores)

    def test_version_minima_y_carbono_incorporado(self):
        """Sin campos nuevos la observación sale 1.1.0; con la declaración de M, 1.3.0 y el archivo de declaraciones."""
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta = Path(carpeta)
            argumentos = ("--jaeger", str(DATOS / "boutique-factibilidad-recorte.json.gz"))
            codigo, _, errores = _ejecutar("recolectar", "archivos", "--declaraciones", str(BOUTIQUE), "--salida", str(carpeta / "a"), *argumentos)
            self.assertEqual(codigo, 0, errores)
            documento = leer_observacion(carpeta / "a" / "observacion.json").documento
            self.assertEqual((documento.version, documento.archivo_declaraciones), ("1.1.0", None))
            declaraciones = json.loads(BOUTIQUE.read_text(encoding="utf-8"))
            declaraciones["version"] = "1.2.0"
            declaraciones.setdefault("declaraciones", {})["carbono_incorporado"] = {
                "te_kgco2e": 308, "vida_util_anios": 4, "fraccion_reservada": 1, "fuente": "huella sustituta", "origen": "operador",
            }
            (carpeta / "declaraciones.json").write_text(json.dumps(declaraciones), encoding="utf-8")
            codigo, _, errores = _ejecutar("recolectar", "archivos", "--declaraciones", str(carpeta / "declaraciones.json"), "--salida", str(carpeta / "b"), *argumentos)
            self.assertEqual(codigo, 0, errores)
            documento = leer_observacion(carpeta / "b" / "observacion.json").documento
            self.assertEqual(documento.version, "1.3.0")
            self.assertEqual((documento.archivo_declaraciones.archivo, documento.archivo_declaraciones.version), ("declaraciones.json", "1.2.0"))
            self.assertEqual(documento.declaraciones.carbono_incorporado.te_kgco2e, 308)

    def test_entradas_rechazadas(self):
        with tempfile.TemporaryDirectory() as carpeta:
            casos = [
                ("recolectar", "archivos", "--declaraciones", str(Path(carpeta) / "no.json"), "--salida", carpeta, "--jaeger", str(DATOS / "boutique-factibilidad-recorte.json.gz")),
                ("recolectar", "arnes", "--declaraciones", str(SOCK), "--salida", carpeta, "--registro", str(DATOS / "censo-frontend.json"), "--censo", "censo"),
                ("recolectar", "arnes", "--declaraciones", str(SOCK), "--salida", carpeta, "--registro", str(DATOS / "humo-bloque-recorte.json"), "--brazo", "Z"),
            ]
            for argumentos in casos:
                with self.subTest(argumentos=argumentos[1:3]):
                    codigo, _, errores = _ejecutar(*argumentos)
                    self.assertEqual(codigo, 2, errores)
                    self.assertIn("Datos inválidos", errores)


class _Simulado(BaseHTTPRequestHandler):
    """Jaeger y Prometheus simulados: /api/traces devuelve el recorte de Online Boutique; /api/v1/query, un vector."""

    trazas = None
    peticiones = []

    def do_GET(self):  # noqa: N802 - nombre de la API de http.server
        partes = urlsplit(self.path)
        consulta = parse_qs(partes.query)
        type(self).peticiones.append(self.path)
        if partes.path == "/api/traces":
            limite = int(consulta["limit"][0])
            cuerpo = dict(self.trazas, data=self.trazas["data"][:limite])
        elif partes.path == "/api/v1/query":
            metrica = consulta["query"][0].split("{", 1)[0]
            valor = {"container_cpu_usage_seconds_total": float(consulta["time"][0]) / 100}.get(metrica, 1.0)
            cuerpo = {"status": "success", "data": {"resultType": "vector", "result": [{"metric": {"pod": "frontend-5d8f9c7b6-abcde", "container": "server"}, "value": [0, str(valor)]}]}}
        else:
            self.send_response(404)
            self.end_headers()
            return
        datos = json.dumps(cuerpo).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *argumentos):
        pass


class EnVivoTests(unittest.TestCase):
    """El modo en vivo contra un servidor HTTP local (no contra el clúster)."""

    @classmethod
    def setUpClass(cls):
        with gzip.open(DATOS / "boutique-factibilidad-recorte.json.gz", "rt", encoding="utf-8") as archivo:
            _Simulado.trazas = json.load(archivo)
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), _Simulado)
        cls.hilo = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.hilo.start()
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()
        cls.hilo.join()

    def recolectar(self, carpeta, limite):
        inicio = min(s["startTime"] for t in _Simulado.trazas["data"] for s in t["spans"])
        fin = max(s["startTime"] for t in _Simulado.trazas["data"] for s in t["spans"]) + 1
        return _ejecutar(
            "recolectar", "vivo", "--declaraciones", str(BOUTIQUE), "--salida", str(Path(carpeta) / "obs"), "--jaeger", self.base, "--servicio", "frontend",
            "--inicio-us", str(inicio), "--fin-us", str(fin), "--limite", str(limite), "--prometheus", self.base, "--namespace", "ob",
        )

    def test_consulta_limite_y_respuestas_crudas_registradas(self):
        with tempfile.TemporaryDirectory() as carpeta:
            codigo, salida, errores = self.recolectar(carpeta, 500)
            self.assertEqual(codigo, 0, errores)
            leida = leer_observacion(Path(carpeta) / "obs" / "observacion.json")
            jaeger = leida.documento.fuentes[0]
            self.assertEqual((jaeger.id, jaeger.archivo, jaeger.limite, jaeger.truncada), ("jaeger-frontend", "fuentes/jaeger-frontend.json", 500, False))
            self.assertIn("/api/traces?service=frontend", jaeger.consulta)
            self.assertIn("limit=500", jaeger.consulta)
            self.assertTrue((Path(carpeta) / "obs" / jaeger.archivo).is_file())
            self.assertEqual(len({s.traza for s in leida.spans}), 60)
            prometheus = next(f for f in leida.documento.fuentes if f.tipo == "prometheus")
            self.assertEqual(prometheus.archivo, "fuentes/prometheus.json")
            (metrica,) = leida.metricas
            self.assertEqual((metrica.servicio, metrica.lectura.bordes, metrica.limite_cpu_milinucleos), ("frontend", "lecturas", 1000))
            self.assertGreater(metrica.cpu.usage_usec.fin, metrica.cpu.usage_usec.inicio)

    def test_respuesta_que_alcanza_el_limite_queda_truncada(self):
        with tempfile.TemporaryDirectory() as carpeta:
            codigo, _, errores = self.recolectar(carpeta, 10)
            self.assertEqual(codigo, 0, errores)
            ruta = Path(carpeta) / "obs" / "observacion.json"
            self.assertTrue(leer_observacion(ruta).documento.fuentes[0].truncada)
            self.assertEqual(_ejecutar("diagnosticar", str(ruta))[0], 2)

    def test_servidor_que_falla_es_una_entrada_rechazada(self):
        with tempfile.TemporaryDirectory() as carpeta:
            codigo, _, errores = _ejecutar(
                "recolectar", "vivo", "--declaraciones", str(BOUTIQUE), "--salida", carpeta, "--jaeger", self.base + "/no", "--servicio", "frontend",
                "--inicio-us", "1", "--fin-us", "2", "--limite", "10",
            )
            self.assertEqual(codigo, 2)
            self.assertIn("HTTP 404", errores)


class InstantaneasTests(unittest.TestCase):
    def test_instantaneas_de_la_recoleccion_coinciden(self):
        generadas = instantaneas.generar()
        for nombre, texto in generadas.items():
            with self.subTest(instantanea=nombre):
                self.assertEqual(texto, (instantaneas.DESTINO / nombre).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
