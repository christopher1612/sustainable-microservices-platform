"""Pruebas sin clúster de las imágenes con bandera y de los planes que las usan (E1, S2, S3)."""

import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from entorno import campana as c  # noqa: E402
from refactor.x import banderas as b  # noqa: E402

AQUI = Path(__file__).resolve().parent
PLANES = AQUI.parents[1] / "entorno" / "campana"
CLAVES = {"orders": {"agregacion", "proyeccion"}, "user": {"lectura_descartada", "proyeccion", "relleno_kib"}}


def plan(nombre):
    return json.loads((PLANES / f"{nombre}.json").read_text())


class Normalizacion(unittest.TestCase):
    def test_identificadores_y_fechas(self):
        crudo = {"id": "6af9047d1e4cf900012b4cf8", "date": "2026-11-15T01:01:49.275+0000",
                 "shipment": {"_id": "4b9c4409-331e-4d90-8801-b21a45184982"},
                 "_links": {"self": {"href": "http://user/customers/6af8df13c4962c0001f92aa9"}},
                 "stamp": "2026-11-15T01:01:49Z", "total": 22.99}
        n = b.normalizar(crudo)
        self.assertEqual(n["id"], "<id>")
        self.assertEqual(n["date"], "<fecha>")
        self.assertEqual(n["shipment"]["_id"], "<uuid>")
        self.assertEqual(n["_links"]["self"]["href"], "http://user/customers/<id>")
        self.assertEqual(n["stamp"], "<fecha>")
        self.assertEqual(n["total"], 22.99)
        self.assertEqual(b.normalizar(n), n)

    def test_etiquetas_como_conjunto(self):
        a = b.cuerpo_normalizado(json.dumps([{"tag": ["magic", "action"]}]))
        z = b.cuerpo_normalizado(json.dumps([{"tag": ["action", "magic"]}]))
        self.assertEqual(b.comparar(a, z), [])
        self.assertNotEqual(b.comparar([{"name": ["a", "b"]}], [{"name": ["b", "a"]}]), [])

    def test_texto_no_json(self):
        self.assertEqual(b.cuerpo_normalizado(b"Cookie is set"), "Cookie is set")

    def test_diferencias(self):
        self.assertEqual(b.diferencias({"a": [1, {"b": 2}]}, {"a": [1, {"b": 2}]}), [])
        d = b.diferencias({"a": [1, {"b": 2}], "c": 1}, {"a": [1, {"b": 3}], "d": 1})
        self.assertEqual(len(d), 3)
        self.assertIn("/a[1]/b", d[0])
        self.assertEqual(b.diferencias([1], [1, 2]), [": 1 frente a 2 elementos"])
        self.assertEqual(len(b.diferencias(None, {})), 1)


class Metricas(unittest.TestCase):
    TEXTO = """# HELP x
request_duration_seconds_count{isWS="false",method="GET",route="customers",status_code="200"} 10
request_duration_seconds_count{isWS="false",method="GET",route="customers",status_code="500"} 2
request_duration_seconds_count{isWS="false",method="GET",route="health",status_code="200"} 99
request_duration_seconds_count{isWS="false",method="GET",route="customers_id_checkout",status_code="200"} 1
request_duration_seconds_count{isWS="false",method="POST",route="admin_brazo",status_code="200"} 4
request_duration_seconds_sum{isWS="false",method="GET",route="customers",status_code="200"} 0.5
"""

    def test_parse_y_delta(self):
        antes = b.parse_metricas(self.TEXTO)
        self.assertEqual(antes[("GET", "customers")], 12)
        despues = dict(antes)
        despues[("GET", "customers")] += 3
        despues[("GET", "health")] += 7
        despues[("POST", "admin_brazo")] += 2
        despues[("GET", "cards")] = 3
        self.assertEqual(b.delta_peticiones(antes, despues), {"GET customers": 3, "GET cards": 3})

    def test_mediana_superior(self):
        self.assertEqual(b.mediana_superior([3, 1, 2, 4]), 2)
        self.assertEqual(b.mediana_superior([5, 1, 3]), 3)

    def test_delta_consultas(self):
        self.assertEqual(b.delta_consultas({"customers": 5, "cards": 1}, {"customers": 6, "cards": 3}), {"customers": 1, "cards": 2})


class Combinaciones(unittest.TestCase):
    def test_64_distintas_y_la_primera_por_defecto(self):
        todas = b.combinaciones()
        self.assertEqual(len(todas), 64)
        self.assertEqual(len({json.dumps(x, sort_keys=True) for x in todas}), 64)
        self.assertEqual(todas[0], (b.POR_DEFECTO_ORDERS, b.POR_DEFECTO_USER))
        for orders, user in todas:
            self.assertEqual(set(orders), CLAVES["orders"])
            self.assertEqual(set(user), CLAVES["user"])

    def test_predicciones_coherentes(self):
        # Por viaje: 4 peticiones del front-end más las de orders; consultas del front-end fijas.
        for clave, (pet, consultas) in b.PREDICCION_VIAJE.items():
            pet_o, consultas_o = b.PREDICCION_PEDIDO[clave]
            self.assertEqual(pet - pet_o, 4)
            front = tuple(x - y for x, y in zip(consultas, consultas_o))
            self.assertEqual(front, (4, 4, 4) if clave[1] else (4, 2, 2))


class InterfazDelArnes(unittest.TestCase):
    """Las banderas que fijan las pruebas pasan por `campana.fijar_banderas` sin cambios."""

    def _cluster(self):
        return mock.Mock(paths={"ss-x": {"orders-1": {"service": "orders", "node": "n", "ip": "1"},
                                         "user-1": {"service": "user", "node": "n", "ip": "2"}}})

    def test_estado_completo_frente_a_cuerpo_parcial(self):
        estados = {"orders": {"agregacion": True, "proyeccion": False},
                   "user": {"lectura_descartada": True, "proyeccion": False, "relleno_kib": 16}}

        def curl(cluster, ns, servicio, puerto, ruta, metodo="GET", cuerpo=None):
            return {f"{servicio}-1": json.dumps(estados[servicio])}

        with mock.patch.object(c, "_curl", side_effect=curl):
            r = c.fijar_banderas(self._cluster(), b.brazo({"agregacion": True}, {"relleno_kib": 16}), "ss-x")
            self.assertTrue(r["ok"])
            r = c.fijar_banderas(self._cluster(), b.brazo({"agregacion": False}), "ss-x")
            self.assertFalse(r["ok"])

    def test_manipulacion(self):
        esperado = {"peticiones_user_por_pedido": 3.0, "consultas_por_pedido": {"cards": 2.0}, "bytes_respuestas_orders": 874}
        self.assertEqual(b.comparar_manipulacion(esperado, {"peticiones_user_por_pedido": 3.0, "consultas_por_pedido": {"cards": 2.0},
                                                            "bytes_respuestas_orders": 874}), [])
        self.assertEqual(len(b.comparar_manipulacion(esperado, {"peticiones_user_por_pedido": 1.0, "consultas_por_pedido": {"cards": 1.0},
                                                                "bytes_respuestas_orders": 356})), 3)


class Fuentes(unittest.TestCase):
    """Los nombres de las banderas son los mismos en Java, en Go y en los planes."""

    def test_nombres_en_java_y_go(self):
        java = (AQUI / "orders-src" / "Banderas.java").read_text()
        self.assertEqual(set(re.findall(r'public static final String \w+ = "(\w+)"', java)), CLAVES["orders"])
        go = (AQUI / "user-src" / "api" / "banderas.go").read_text()
        etiquetas = set(re.findall(r'json:"(\w+)"', go.split("type estadoBanderas struct")[1].split("}")[0]))
        self.assertEqual(etiquetas, CLAVES["user"])
        self.assertIn("var dosisRelleno = map[int]bool{0: true, 4: true, 16: true, 64: true}", go)
        self.assertEqual(b.DOSIS, (0, 4, 16, 64))

    def test_campos_declarados(self):
        java = (AQUI / "orders-src" / "OrdersController.java").read_text()
        for recurso, nombre in (("customers", "CUSTOMER"), ("addresses", "ADDRESS"), ("cards", "CARD")):
            self.assertIn(f'{nombre}_FIELDS = "{b.CAMPOS[recurso]}"', java)

    def test_construir(self):
        texto = (AQUI.parent / "construir.sh").read_text()
        for entrada in ("orders-x)", "orders-x-obs)", "user-x)"):
            self.assertIn(entrada, texto)


class Planes(unittest.TestCase):
    def _banderas(self, brazo):
        return {f["servicio"]: f for f in brazo.get("banderas") or []}

    def _interfaz(self, brazo):
        for servicio, f in self._banderas(brazo).items():
            self.assertEqual(set(f["cuerpo"]), CLAVES[servicio], servicio)
            self.assertEqual((f["puerto"], f["ruta"], f["estado"]), (b.PUERTO[servicio], "/admin/brazo", "/admin/estado"))

    def test_validos(self):
        for nombre in ("e1", "s2", "s3"):
            self.assertEqual(c.validar_plan(plan(nombre)), [], nombre)

    def test_e1(self):
        p = plan("e1")
        self.assertNotIn("banderas", p["brazos"]["A"])
        self._interfaz(p["brazos"]["B"])
        f = self._banderas(p["brazos"]["B"])
        self.assertEqual(f["orders"]["cuerpo"], b.POR_DEFECTO_ORDERS)
        self.assertEqual(f["user"]["cuerpo"], b.POR_DEFECTO_USER)
        self.assertEqual(p["brazos"]["B"]["imagenes"], {"orders": "tesis-orders-x:0.4.7", "user": "tesis-user-x:0.4.7"})

    def test_s2_factorial(self):
        p = plan("s2")
        celdas = set()
        for nombre, brazo in p["brazos"].items():
            self._interfaz(brazo)
            f = self._banderas(brazo)
            agr, ld = f["orders"]["cuerpo"]["agregacion"], f["user"]["cuerpo"]["lectura_descartada"]
            self.assertFalse(f["orders"]["cuerpo"]["proyeccion"] or f["user"]["cuerpo"]["proyeccion"])
            self.assertEqual(f["user"]["cuerpo"]["relleno_kib"], 0)
            celdas.add((agr, ld))
            pet, consultas = b.PREDICCION_PEDIDO[(agr, ld)]
            m = brazo["manipulacion"]
            self.assertEqual(m["peticiones_user_por_pedido"], pet)
            self.assertEqual(tuple(m["consultas_por_pedido"][k] for k in ("customers", "addresses", "cards")), consultas)
        self.assertEqual(len(celdas), 4)
        paso = next(x for x in p["pasos"] if x["tipo"] == "bloques")
        self.assertEqual((paso["diseno"], paso["bloques"], len(paso["niveles"])), ("williams", 12, 2))
        filas = c.plan_bloques(list(p["brazos"]), paso["niveles"], paso["bloques"], paso["semilla"], paso["diseno"])
        self.assertEqual(len(filas), p["duracion_estimada"]["ventanas"])
        # Cada secuencia de Williams de 4 brazos aparece tres veces en los 12 bloques.
        usos = {}
        for f in filas:
            if f["position"] == 1 and f["level"] == "L40":
                usos[f["sequence"]] = usos.get(f["sequence"], 0) + 1
        self.assertEqual(sorted(usos.values()), [3, 3, 3, 3])

    def test_s3_dosis(self):
        p = plan("s3")
        celdas = {}
        for nombre, brazo in p["brazos"].items():
            self._interfaz(brazo)
            f = self._banderas(brazo)
            proy, kib = f["orders"]["cuerpo"]["proyeccion"], f["user"]["cuerpo"]["relleno_kib"]
            self.assertEqual(f["user"]["cuerpo"]["proyeccion"], proy)
            self.assertFalse(f["orders"]["cuerpo"]["agregacion"])
            self.assertTrue(f["user"]["cuerpo"]["lectura_descartada"])
            celdas[(proy, kib)] = brazo["manipulacion"]["bytes_respuestas_orders"]
        self.assertEqual(set(celdas), {(pr, k) for pr in (False, True) for k in b.DOSIS})
        # Proyectado: los mismos bytes en todas las dosis. Completo: 874 B más 13 + 1024·KiB.
        self.assertEqual({celdas[(True, k)] for k in b.DOSIS}, {428})
        for k in b.DOSIS:
            self.assertEqual(celdas[(False, k)], 874 + (13 + 1024 * k if k else 0))
        paso = next(x for x in p["pasos"] if x["tipo"] == "bloques")
        filas = c.plan_bloques(list(p["brazos"]), paso["niveles"], paso["bloques"], paso["semilla"], paso["diseno"])
        self.assertEqual(len(filas), p["duracion_estimada"]["ventanas"])
        for bloque in range(1, paso["bloques"] + 1):
            self.assertEqual(sorted(f["arm"] for f in filas if f["block"] == bloque), sorted(p["brazos"]))

    def test_s6_factorial(self):
        """R2 x R4 con 16 KiB: la lectura agregada lleva el mismo relleno que la del cliente y la proyección lo quita."""
        p = plan("s6")
        celdas = {}
        for nombre, brazo in p["brazos"].items():
            self._interfaz(brazo)
            f = self._banderas(brazo)
            agr, proy = f["orders"]["cuerpo"]["agregacion"], f["orders"]["cuerpo"]["proyeccion"]
            self.assertEqual(f["user"]["cuerpo"]["proyeccion"], proy)
            self.assertEqual(f["user"]["cuerpo"]["relleno_kib"], 16)
            self.assertTrue(f["user"]["cuerpo"]["lectura_descartada"])
            celdas[(agr, proy)] = brazo["manipulacion"]["bytes_respuestas_orders"]
        relleno = 13 + 1024 * 16
        self.assertEqual(celdas, {(False, False): 874 + relleno, (False, True): 428,
                                  (True, False): 356 + relleno, (True, True): 356})
        paso = next(x for x in p["pasos"] if x["tipo"] == "bloques")
        filas = c.plan_bloques(list(p["brazos"]), paso["niveles"], paso["bloques"], paso["semilla"], paso["diseno"])
        self.assertEqual(len(filas), p["duracion_estimada"]["ventanas"])

    def test_duraciones(self):
        for nombre in ("s2", "s3", "s6"):
            d = plan(nombre)["duracion_estimada"]
            self.assertAlmostEqual(d["ventanas"] * d["min_por_ventana"] / 60, d["captura_h"], delta=0.05)
            self.assertLess(d["total_h"], plan(nombre)["parada"]["tope_horas"])

    def test_overlays_e1(self):
        """Cada overlay de E1 sustituye los nombres de imagen que usa su base y deja el brazo previsto."""
        def imagenes(ruta):
            texto = ruta.read_text().split("images:", 1)[1].split("patches:", 1)[0]
            return re.findall(r"- name: (\S+)\n\s+newName: (\S+)", texto)

        raiz = PLANES.parent
        previsto = {("ab", "ss-a"): "ref", ("ab", "ss-b"): "x", ("ba", "ss-a"): "x", ("ba", "ss-b"): "ref"}
        for (orientacion, copia), brazo in previsto.items():
            base = dict(imagenes(raiz / "campana3" / copia / "kustomization.yaml"))
            overlay = imagenes(PLANES / "e1" / orientacion / copia / "kustomization.yaml")
            self.assertEqual({n for n, _ in overlay}, set(base.values()), (orientacion, copia))
            self.assertEqual(sorted(d for _, d in overlay), [f"tesis-orders-{brazo}", f"tesis-user-{brazo}"])

    def test_proyeccion_declarada_s3(self):
        d = json.loads((PLANES / "s3" / "proyeccion.json").read_text())
        muestra = (PLANES / "s3" / "proyeccion-muestra.jsonl").read_text()
        import hashlib
        for p in d["proyecciones"]:
            self.assertGreaterEqual(p["cuerpos"], 30)
            self.assertEqual(p["sha256"], hashlib.sha256(muestra.encode()).hexdigest())
            recurso = p["punto_de_acceso"].split("/")[1]
            self.assertEqual(p["campos"], b.CAMPOS[recurso].split(","))

    def test_comprobacion_y_restauracion(self):
        for nombre in ("s2", "s3", "s6"):
            pasos = plan(nombre)["pasos"]
            tipos = [x["tipo"] for x in pasos]
            self.assertEqual(tipos[:3], ["precondiciones", "aplicar", "comprobacion"])
            self.assertEqual(pasos[1]["overlays"], ["plataforma/entorno/campana/ss-x-banderas"])
            self.assertEqual(pasos[-1]["overlays"], ["plataforma/entorno/campana/ss-x"])
            orden = pasos[2]["orden"]
            self.assertEqual(orden[1:3], ["plataforma/refactor/x/banderas.py", "comprobar"])
            self.assertIn(f"plataforma/entorno/campana/{nombre}.json", orden)


class Sesiones(unittest.TestCase):
    def test_permite_escribir_en_session_db(self):
        vistas = []
        b.preparar_sesiones("ss-x", lambda cmd: vistas.append(cmd) or "OK\n")
        self.assertEqual(vistas[0][:4], ["kubectl", "-n", "ss-x", "exec"])
        self.assertEqual(vistas[0][-3:], ["set", "stop-writes-on-bgsave-error", "no"])
        with self.assertRaises(RuntimeError):
            b.preparar_sesiones("ss-x", lambda cmd: "ERR")


if __name__ == "__main__":
    unittest.main()
