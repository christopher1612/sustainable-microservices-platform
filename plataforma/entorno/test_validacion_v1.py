"""Pruebas del análisis de V1 (`validacion_v1.py`) sin clúster.

Una observación sintética del espécimen (Zipkin v2, recolectada con `plataforma recolectar archivos` y
diagnosticada con el motor) sirve para la comparación con la verdad, las métricas de los tres métodos, el
archivo de adjudicación y las cinco perturbaciones fuera de línea con el estado que predice la especificación.
"""

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import validacion_v1 as v  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
DECL = RAIZ / "plataforma" / "refactor" / "v1" / "declaraciones" / "especimen.json"


def _span(traza, ident, padre, servicio, tipo, inicio, duracion, metodo, ruta, destino=None, tamano=20):
    tags = {"http.method": metodo, "http.status_code": "200", "k8s.pod.name": f"{servicio}-0", "trazado.resolucion_us": "1",
            "http.response.size": str(tamano), "http.request.size": "0", "http.response.hash": f"h{ruta}"}
    if tipo == "CLIENT":
        tags.update({"http.url": f"http://{destino}:8080{ruta}", "peer.service": destino})
    else:
        tags["http.path"] = ruta
    s = {"traceId": traza, "id": ident, "name": f"{metodo} {ruta}", "kind": tipo, "timestamp": inicio, "duration": duracion,
         "localEndpoint": {"serviceName": servicio}, "tags": tags}
    if padre:
        s["parentId"] = padre
    return s


def especimen_sintetico(n=60):
    """n transacciones: v1-entrada llama 3 veces a v1-medio (que llama una vez a v1-prov) y una vez a v1-prov."""
    spans = []
    t = 1_800_000_000_000_000
    for i in range(n):
        tr = f"{i + 1:032x}"
        ids = iter(f"{i:08x}{k:08x}" for k in range(100))
        raiz = next(ids)
        dur = 20_000 + 100 * i
        spans.append(_span(tr, raiz, None, "v1-entrada", "SERVER", t, dur, "GET", f"/v1/viaje?i={i}"))
        c = t + 100
        for r in range(3):
            cli, srv, cli2, srv2 = next(ids), next(ids), next(ids), next(ids)
            spans.append(_span(tr, cli, raiz, "v1-entrada", "CLIENT", c, 3000, "GET", f"/medio/{3 * i + r}", "v1-medio"))
            spans.append(_span(tr, srv, cli, "v1-medio", "SERVER", c + 10, 2900, "GET", f"/medio/{3 * i + r}"))
            spans.append(_span(tr, cli2, srv, "v1-medio", "CLIENT", c + 20, 1000, "GET", f"/items/{3 * i + r}", "v1-prov"))
            spans.append(_span(tr, srv2, cli2, "v1-prov", "SERVER", c + 30, 900, "GET", f"/items/{3 * i + r}"))
            c += 3100
        cli, srv = next(ids), next(ids)
        spans.append(_span(tr, cli, raiz, "v1-entrada", "CLIENT", c, 1000, "GET", f"/items/{i}", "v1-prov"))
        spans.append(_span(tr, srv, cli, "v1-prov", "SERVER", c + 10, 900, "GET", f"/items/{i}"))
        t += 250_000
    return spans


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        (cls.tmp / "zipkin.json").write_text(json.dumps(especimen_sintetico()))
        cls.obs = cls.tmp / "celda" / "obs"
        r = subprocess.run([sys.executable, "-m", "plataforma", "recolectar", "archivos", "--zipkin", str(cls.tmp / "zipkin.json"),
                            "--declaraciones", str(DECL), "--salida", str(cls.obs)], capture_output=True, text=True, cwd=RAIZ)
        assert r.returncode == 0, r.stdout + r.stderr
        cls.informe = v.diagnosticar_observacion(cls.obs, cls.tmp / "celda", "informe")
        assert cls.informe is not None

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)


class Comparacion(Base):
    FILA = {"celda": "esp-medio-j3", "sistema": "sock-shop", "fila": 5, "dosis": {"j": 3}, "colaterales": [],
            "inyectados": [{"id": "R2|GET /v1/viaje|v1-medio->v1-prov", "regla": "R2", "estado": "no_emitida", "distribucion_M_t": {"1": 60}},
                           {"id": "R2|GET /v1/viaje|v1-entrada->v1-medio", "regla": "R2", "estado": "emitida", "calificadores": {"variante": "lote"}},
                           {"id": "R3|v1-sonda->v1-prov|GET /health", "regla": "R3", "estado": "sin_candidato"},
                           {"id": "R1|v1-medio->v1-prov", "regla": "R1", "estado": "emitida"}]}

    def test_estados_y_calificadores(self):
        filas = {f["candidato"]: f for f in v.comparar_celda(self.FILA, self.informe)}
        self.assertTrue(filas["R2|GET /v1/viaje|v1-medio->v1-prov"]["acuerdo"])
        self.assertTrue(filas["R2|GET /v1/viaje|v1-medio->v1-prov"]["calificadores"]["distribucion_M_t"]["coincide"])
        entrada = filas["R2|GET /v1/viaje|v1-entrada->v1-medio"]
        self.assertEqual((entrada["observado"], entrada["calificadores"]["variante"]["observado"]), ("emitida", "lote"))
        self.assertEqual(filas["R3|v1-sonda->v1-prov|GET /health"]["observado"], "sin_candidato")
        # Sin cpu.stat ni declaración sin_estado (v1-prov tiene dos consumidores) R1 se abstiene: el desacuerdo se informa con su motivo.
        r1 = filas["R1|v1-medio->v1-prov"]
        self.assertEqual((r1["observado"], r1["acuerdo"]), ("abstenida", False))
        self.assertTrue(r1["motivo"])

    def test_metricas_de_los_tres_metodos(self):
        filas = v.comparar_celda(self.FILA, self.informe)
        no_iny = [{"celda": "esp-medio-j3", **v.disparos_no_inyectados(self.FILA, self.informe)}]
        m = v.metricas(filas, no_iny)
        self.assertEqual((m["acuerdo_de_estado"]["n"], m["acuerdo_de_estado"]["de"]), (3, 4))
        self.assertEqual((m["motor"]["cobertura"]["n"], m["motor"]["cobertura"]["de"]), (1, 2))
        self.assertEqual((m["motor"]["especificidad"]["n"], m["motor"]["especificidad"]["de"]), (2, 2))
        k_n, ingenua = v.detecciones_base(self.informe)
        esperado_ing = sum(1 for f in filas if f["esperado"] == "emitida" and v.arista_de(f["candidato"]) in ingenua)
        self.assertEqual(m["ingenua"]["cobertura"]["n"], esperado_ing)
        self.assertIn("R2 fila 5 {\"j\": 3}", m["motor"]["cobertura_por_regla_y_dosis"])

    def test_el_informe_reducido_da_la_misma_evaluacion(self):
        filas = [dict(self.FILA, celda="a", censo="a")]
        completa = v.evaluar(filas, {"a": self.informe})
        reducida = v.evaluar(filas, {"a": json.loads(json.dumps(v.reducir(self.informe)))})
        self.assertEqual(completa, reducida)

    def test_combinar_sistemas(self):
        filas = v.comparar_celda(self.FILA, self.informe)
        no_iny = [{"celda": "esp-medio-j3", **v.disparos_no_inyectados(self.FILA, self.informe)}]
        r = {"sistema": "sock-shop", "comparacion": filas, "disparos_no_inyectados": no_iny, "metricas": v.metricas(filas, no_iny)}
        c = v.combinar([r, dict(r, sistema="online-boutique")])
        self.assertEqual((c["conjunto"]["acuerdo_de_estado"]["n"], c["conjunto"]["acuerdo_de_estado"]["de"]), (6, 8))
        self.assertEqual(len(c["desacuerdos"]), 2)
        self.assertIn("| conjunto | 6/8 |", v.tablas_md(c))

    def test_adjudicacion_con_campos_vacios(self):
        fila = dict(self.FILA, inyectados=[], colaterales=[{"id": "R2|GET /v1/viaje|v1-entrada->v1-medio", "estado": "emitida", "nota": "x"}])
        no_iny = [{"celda": "c", **v.disparos_no_inyectados(fila, self.informe)}]
        ruta = self.tmp / "adj.csv"
        v.escribir_adjudicacion(ruta, "sock-shop", no_iny)
        with open(ruta) as f:
            filas = list(csv.DictReader(f))
        self.assertEqual([f["candidato"] for f in filas], ["R2|GET /v1/viaje|v1-entrada->v1-medio"])
        self.assertEqual(filas[0]["previsto_por_construccion"], "emitida")
        self.assertTrue(all(filas[0][c] == "" for c in v.CAMPOS_RUBRICA))

    def test_validez_del_censo(self):
        bueno = {"viajes": 10, "pedidos_admitidos": 10, "truncado": False, "jaeger_estable": True,
                 "especimen": {"v1-entrada": {"contadores": {"spans_descartados": 0, "lotes_fallidos": 0}}}}
        self.assertEqual(v.validez_censo(bueno), [])
        malo = dict(bueno, pedidos_admitidos=9, truncado=True, jaeger_estable=False, especimen={"v1-prov": {"contadores": {"lotes_fallidos": 1}}, "v1-medio": None})
        self.assertEqual(len(v.validez_censo(malo)), 5)
        fallido = {"viajes": 60, "pedidos_admitidos": None, "error": "RemoteDisconnected: x", "jaeger_estable": False, "truncado": None}
        self.assertEqual(len(v.validez_censo(fallido)), 2)
        self.assertIn("no terminó", v.recolectar_celda(Path("/r.json"), {"steps": {"c": dict(fallido, final=True)}}, {"celda": "c", "censo": "c"}, Path("/tmp"))[1])

    def test_clase_temporal_recalculada(self):
        s = [{"tipo": "client", "servicio": "u", "destino": {"servicio": "v"}, "padre": "a", "span": str(i), "inicio_us": t0, "duracion_us": d}
             for i, (t0, d) in enumerate([(0, 3000), (0, 1), (10_000, 1), (10_000, 1)])]
        s[2]["padre"] = s[3]["padre"] = "b"
        self.assertEqual(v.clase_por_duraciones(s, "u", "v", 1000), {"por_clase": {"indeterminada": 1, "paralela": 1}, "predominante": "variable"})
        self.assertEqual(v.clase_por_duraciones(s[:2], "u", "v", 1)["predominante"], "paralela")

    def test_elegir_registro_con_repeticion(self):
        malo = {"steps": {"c": {"final": True, "error": "RemoteDisconnected"}}}
        bueno = {"steps": {"c": {"final": True, "viajes": 1, "pedidos_admitidos": 1}}}
        r, d, intentos = v.elegir_registro([(Path("a"), malo), (Path("b"), bueno)], "c")
        self.assertEqual((str(r), intentos), ("b", ["a", "b"]))
        r, _, intentos = v.elegir_registro([(Path("a"), bueno), (Path("b"), {"steps": {}})], "c")
        self.assertEqual((str(r), intentos), ("a", ["a"]))

    def test_aislar_registro(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "v1.json").write_text(json.dumps({"meta": {"params": {}}}))
            (d / "v1-viajes").mkdir()
            (d / "v1-ob-viajes").mkdir()
            r = v.aislar_registro(d / "v1.json", d / "trabajo")
            self.assertEqual(sorted(p.name for p in r.parent.iterdir()), ["v1-viajes", "v1.json"])
            self.assertFalse((r.parent / "v1-viajes").is_symlink())
            self.assertEqual(r.resolve().parent, (d / "trabajo" / "v1").resolve())

    def test_comparar_estados(self):
        cmp = v.comparar_estados({"a": "emitida", "b": "no_emitida", "c": "abstenida"}, {"a": "emitida", "b": "emitida", "d": "x"})
        self.assertEqual((cmp["comunes"], cmp["coinciden"], cmp["solo_esperados"], cmp["solo_observados"]), (2, 1, ["c"], ["d"]))

    def test_orden_de_recoleccion(self):
        fila = {"celda": "x", "censo": "x", "silencio": "x-silencio", "ventana_medida": None, "declaraciones": "plataforma/refactor/v1/declaraciones/especimen.json"}
        paso = {"manifiestos_censo": {"apertura": {"archivo": "v/x-manifiestos-apertura.json.gz"}, "cierre": {"archivo": "v/x-manifiestos-cierre.json.gz"}}}
        cmd = v.orden_recolectar(Path("/r/reg.json"), fila, paso, fila["declaraciones"], Path("/s/obs"))
        self.assertEqual(cmd[cmd.index("--paso") + 1], "x-silencio")
        self.assertIn("--incluir-invalidas", cmd)
        self.assertEqual([cmd[i + 1] for i, c in enumerate(cmd) if c == "--manifiestos"],
                         ["x:/r/v/x-manifiestos-apertura.json.gz", "x:/r/v/x-manifiestos-cierre.json.gz"])
        cmd = v.orden_recolectar(Path("/r/reg.json"), dict(fila, silencio=None), {}, fila["declaraciones"], Path("/s/obs"))
        self.assertIn("--solo-censo", cmd)


class Perturbaciones(Base):
    def test_las_cinco_perturbaciones_coinciden_con_la_prediccion(self):
        resultado = {p["perturbacion"]: p for p in v.perturbar(self.obs, self.informe, self.tmp / "celda", "v1-entrada", DECL)}
        self.assertEqual(sorted(resultado), ["descarte-1", "descarte-10", "descarte-5", "duplicados", "muestreo-cola", "permutado", "propagacion-rota"])
        for nombre, p in resultado.items():
            self.assertTrue(p["ok"], (nombre, p))
        d10 = {x["candidato"]: x for x in resultado["descarte-10"]["detalle"]}
        self.assertEqual(d10["R2|GET /v1/viaje|v1-entrada->v1-medio"]["prediccion"], "abstenida")
        d5 = {x["candidato"]: x for x in resultado["descarte-5"]["detalle"]}
        self.assertEqual(d5["R2|GET /v1/viaje|v1-entrada->v1-medio"]["prediccion"], "emitida")
        self.assertEqual(resultado["propagacion-rota"]["arista"], "v1-medio->v1-prov")

    def test_intermedios_y_descarte_estratificado(self):
        spans = v.leer_spans(self.obs)
        grupo = v._por_traza(spans)[spans[0]["traza"]]
        tipos = sorted((s["servicio"], s["tipo"]) for s in grupo if s["span"] in v.intermedios(grupo))
        self.assertEqual(tipos, [("v1-entrada", "client")] * 3 + [("v1-medio", "server")] * 3)
        # Modelo B3: cliente y servidor con el mismo id; el id es intermedio y se retiran los dos registros.
        b3 = [{"span": "r", "padre": None, "tipo": "server"}, {"span": "x", "padre": "r", "tipo": "client"},
              {"span": "x", "padre": "r", "tipo": "server"}, {"span": "y", "padre": "x", "tipo": "client"}, {"span": "y", "padre": "x", "tipo": "server"}]
        self.assertEqual(v.intermedios(b3), ["x"])
        # Una raíz hoja (servidor en Node sin padre) delante de la raíz de entrada no debe tomarse por la raíz.
        nodo = [{"span": "n", "padre": None, "tipo": "server", "servicio": "currency"},
                {"span": "r", "padre": None, "tipo": "server", "servicio": "front"},
                {"span": "c", "padre": "r", "tipo": "client", "servicio": "front"}, {"span": "s", "padre": "c", "tipo": "server", "servicio": "leaf"}]
        self.assertEqual(v.intermedios(nodo, "front"), [])
        nuevos, cuenta = v.descartar_spans(spans, v.Fraction(1, 10), "v1-entrada", lambda r: "op")
        self.assertEqual(cuenta, {"op": (6, 60)})
        self.assertEqual(len(spans) - len(nuevos), 6)


class Verdad(unittest.TestCase):
    def test_la_verdad_y_los_planes_estan_al_dia(self):
        from refactor.v1 import celdas

        self.assertEqual(celdas.main(["comprobar"]), 0)

    def test_cada_fila_de_la_tabla_inscrita_tiene_celdas(self):
        verdad = json.loads(v.VERDAD.read_text())
        self.assertEqual(sorted({c["fila"] for c in verdad["celdas"]}), list(range(1, 16)))
        for c in verdad["celdas"]:
            self.assertTrue(c["inyectados"] or c.get("control"), c["celda"])
            for x in c["inyectados"]:
                self.assertIn(x["estado"], verdad["estados"])

    def test_plan_restante_solo_con_lo_no_capturado(self):
        from refactor.v1 import celdas

        completo = celdas.plan("sock-shop")
        registro = {"steps": {"esp-bucle-j2": {"final": True, "jaeger_estable": True}, "esp-medio-j3": {"final": True},
                              "esp-medio-j3-v": {"final": True}, "ss-relleno-0": {"final": True, "error": "RemoteDisconnected"},
                              "esp-rama-1": {"final": True, "jaeger_estable": False}}}
        p = celdas.plan_restante("sock-shop", registro, "x", "x.json")
        ids = [x["id"] for x in p["pasos"]]
        self.assertNotIn("esp-bucle-j2", ids)
        self.assertNotIn("esp-medio-j3-v", ids)
        self.assertIn("ss-relleno-0", ids)
        self.assertIn("esp-rama-1", ids)
        self.assertEqual(ids[:4], ["pre", "desplegar", "trazado-on", "sis-calentar"])
        originales = {x["id"]: x for x in completo["pasos"]}
        self.assertTrue(all(x == originales[x["id"]] for x in p["pasos"]))
        self.assertTrue(all(p["brazos"][b] == completo["brazos"][b] for b in p["brazos"]))

    def test_h_inter_de_antemano(self):
        from refactor.v1 import celdas

        self.assertEqual(celdas.simular_h_inter([(0, 0, 10, "a", "k"), (5, 1, 15, "b", "k"), (30, 2, 40, "b", "k")], 20), (1, 1, 3))
        k100 = celdas.h_inter_esperada(100, 600, 5.0, 1)
        self.assertEqual((k100["h_inter"], k100["estable"], k100["estado"]), ("2/3", True, "emitida"))
        self.assertEqual(celdas.h_inter_esperada(1000, 600, 5.0, 1)["estado"], "no_emitida")


if __name__ == "__main__":
    unittest.main()


class Versionado(unittest.TestCase):
    """Los resultados versionados de V1 se recalculan desde los paquetes versionados (informes reducidos) y la verdad."""

    S = RAIZ / "documentacion" / "solucion"

    def test_recalculo_desde_lo_versionado(self):
        import gzip

        resultados = json.loads((self.S / "validacionV1Resultados.json").read_text())
        verdad = json.loads(v.VERDAD.read_text())
        paquetes = {"sock-shop": "validacionV1PaqueteSockShop.json.gz", "online-boutique": "validacionV1PaqueteOnlineBoutique.json.gz"}
        recalculados = []
        for guardado in resultados["sistemas"]:
            paquete = json.loads(gzip.decompress((self.S / paquetes[guardado["sistema"]]).read_bytes()))
            self.assertEqual(paquete["verdad_sha256"], guardado["verdad_sha256"])
            self.assertEqual(guardado["verdad_sha256"], __import__("hashlib").sha256(json.dumps(verdad, sort_keys=True).encode()).hexdigest())
            r = v.recalcular(paquete, verdad)
            for clave in ("comparacion", "metricas", "disparos_no_inyectados", "controles"):
                self.assertEqual(json.loads(json.dumps(r[clave], ensure_ascii=False)), guardado[clave], (guardado["sistema"], clave))
            recalculados.append(dict(guardado, **r))
        combinado = json.loads(json.dumps(v.combinar(recalculados), ensure_ascii=False))
        self.assertEqual(combinado, resultados["combinado"])
        self.assertEqual(combinado["conjunto"]["acuerdo_de_estado"]["de"], 76)
