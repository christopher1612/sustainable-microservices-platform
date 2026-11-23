"""Métricas y contexto: registro del arnés (recorte real), manifiestos y Prometheus."""

import json
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo.observacion import MetricaServicio, RegistroEnergia
    from ..modelo.tipos import desde_json
else:
    from modelo.observacion import MetricaServicio, RegistroEnergia
    from modelo.tipos import desde_json

from . import arnes, manifiestos, prometheus

DATOS = Path(__file__).resolve().parent / "datos"


class ArnesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registro, _ = arnes.leer_registro(DATOS / "humo-bloque-recorte.json")
        cls.filas = arnes.ventanas_medidas(cls.registro, incluir_invalidas=True)

    def test_solo_las_validas_por_omision_y_filtros(self):
        self.assertEqual([sid for sid, _ in arnes.ventanas_medidas(self.registro)], ["blq-L40-b1-2"])
        self.assertEqual([sid for sid, _ in self.filas], ["blq-L40-b1-1", "blq-L40-b1-2", "blq-L40-b1-3", "blq-L40-b1-4"])
        self.assertEqual([sid for sid, _ in arnes.ventanas_medidas(self.registro, brazo="A", incluir_invalidas=True)], ["blq-L40-b1-1", "blq-L40-b1-4"])

    def test_ventanas_con_arranque_meseta_y_drenaje_exactos(self):
        ventanas = {v["id"]: v for v in arnes.ventanas(self.registro, self.filas, arnes.reposos(self.registro))}
        meseta = ventanas["blq-L40-b1-2"]
        self.assertEqual((meseta["tramo"], meseta["inicio_us"], meseta["fin_us"], meseta["trazado"]), ("meseta", 1794704121772753, 1794704181772754, False))
        self.assertEqual(ventanas["blq-L40-b1-2-arranque"]["fin_us"] - ventanas["blq-L40-b1-2-arranque"]["inicio_us"], 20_000_000)
        self.assertEqual(ventanas["blq-L40-b1-2-drenaje"]["fin_us"] - meseta["fin_us"], 11_750_000)
        self.assertNotIn("blq-L40-b1-3-drenaje", ventanas)  # el drenaje no se alcanzó
        self.assertEqual(ventanas["reposo"]["tramo"], "reposo")

    def test_metricas_por_servicio_como_diferencia_con_lo_no_registrado(self):
        registros = [desde_json(MetricaServicio, m) for m in arnes.metricas(self.filas)]
        front = next(m for m in registros if m.ventana == "blq-L40-b1-2" and m.servicio == "front-end")
        self.assertEqual(front.cpu.usage_usec.fin - front.cpu.usage_usec.inicio, 23_489_933)
        self.assertEqual((front.lectura.nivel, front.lectura.bordes), ("servicio", "diferencia"))
        self.assertIn("cpu.nr_periods", front.lectura.no_registrados)
        self.assertIn("limite_cpu_milinucleos", front.lectura.no_registrados)
        self.assertEqual(front.perf.instrucciones.fin, 42_731_463_287)
        self.assertEqual(len({m.servicio for m in registros}), 14)
        con_limites = arnes.metricas(self.filas, {"front-end": 1000})
        front = next(m for m in con_limites if m["ventana"] == "blq-L40-b1-2" and m["servicio"] == "front-end")
        self.assertEqual(front["limite_cpu_milinucleos"], 1000)
        self.assertNotIn("limite_cpu_milinucleos", front["lectura"]["no_registrados"])

    def test_energia_conteo_externo_anfitrion_carga_y_protocolo(self):
        energia = [desde_json(RegistroEnergia, e) for e in arnes.energia(self.filas)]
        paquete = next(e for e in energia if e.ventana == "blq-L40-b1-2" and e.dominio == "package")
        self.assertEqual(paquete.energia_uj_fin, 1_659_654_687)
        self.assertEqual({e.dominio for e in energia}, {"package", "core"})
        conteo = {c["ventana"]: c["conteo"] for c in arnes.conteo_externo(self.filas)}
        self.assertEqual(conteo["blq-L40-b1-2"], 1232)
        precondiciones = json.loads((DATOS / "precondiciones-humo.json").read_text())
        anfitrion, avisos = arnes.anfitrion(self.registro, self.filas, precondiciones)
        self.assertEqual((anfitrion["no_turbo"], anfitrion["gobernador"], anfitrion["cpuset_generador"], anfitrion["swappiness"], anfitrion["perf_event_paranoid"]), (False, "powersave", "5,11", 1, -1))
        self.assertEqual(avisos, [])
        carga = arnes.carga(self.registro, self.filas)
        self.assertEqual((carga["modelo"], carga["tasa"], carga["cardinalidad_claves"], carga["semilla"]), ("abierto", 20.0, {"cuentas": 40}, 20261114))
        protocolo = arnes.protocolo(self.registro, arnes.ventanas_medidas(self.registro, brazo="B", incluir_invalidas=True))
        self.assertEqual((protocolo["id"], protocolo["condicion"], protocolo["nivel_carga"], protocolo["bloque"]), ("humo-bloque", "B", "L40", 1))

    def test_reinicio_por_pod_del_servicio(self):
        fila = {"restart_problems": ["ss-x/carts-db-5f7c9d-abcde: restarts 0->1"]}
        self.assertTrue(arnes._reiniciados(fila, "carts-db"))
        self.assertFalse(arnes._reiniciados(fila, "carts"))

    def test_censo_suelto_como_registro(self):
        registro, _ = arnes.leer_registro(DATOS / "censo-frontend.json")
        self.assertEqual(arnes.censo(registro, "censo")["pedidos_admitidos"], 150)


def _volcado(replicas=1, autoescalado=False):
    items = [
        {"kind": "Deployment", "metadata": {"name": "user", "labels": {"name": "user"}},
         "spec": {"replicas": 1, "template": {"spec": {"containers": [{"name": "user", "resources": {"limits": {"cpu": "300m"}}}], "volumes": []}}},
         "status": {"replicas": replicas}},
        {"kind": "Deployment", "metadata": {"name": "user-db", "labels": {"name": "user-db"}},
         "spec": {"replicas": 1, "template": {"spec": {"containers": [{"name": "db"}], "volumes": [{"name": "d", "persistentVolumeClaim": {"claimName": "x"}}]}}},
         "status": {"replicas": 1}},
        {"kind": "Pod", "metadata": {"name": "user-6f7d8c9b4-x2x3x", "labels": {"name": "user"}}, "spec": {"nodeName": "tesis-worker"}},
        {"kind": "Node", "metadata": {"name": "tesis-worker", "labels": {"topology.kubernetes.io/region": "local"}}},
    ]
    if autoescalado:
        items.append({"kind": "HorizontalPodAutoscaler", "metadata": {"name": "user-hpa"}, "spec": {"scaleTargetRef": {"kind": "Deployment", "name": "user"}}})
    return {"apiVersion": "v1", "kind": "List", "items": items}


class ManifiestosTests(unittest.TestCase):
    def test_replicas_por_ventana_asignacion_limites_y_autoescalado(self):
        documento, limites = manifiestos.manifiestos([(["m1"], _volcado(1)), (["m1"], _volcado(2, autoescalado=True)), ([], _volcado(1))])
        user = next(d for d in documento["despliegues"] if d["nombre"] == "user")
        self.assertEqual((user["replicas_declaradas"], user["replicas_por_ventana"]), (1, {"m1": [1, 2]}))
        self.assertEqual(limites, {"user": 300, "user-db": None})
        self.assertTrue(next(d for d in documento["despliegues"] if d["nombre"] == "user-db")["volumenes_persistentes"])
        self.assertEqual(documento["objetos_autoescalado"], [{"tipo": "HorizontalPodAutoscaler", "nombre": "user-hpa", "objetivo": "user"}])
        self.assertEqual(documento["asignaciones"], [{"pod": "user-6f7d8c9b4-x2x3x", "servicio": "user", "nodo": "tesis-worker", "ventanas": ["m1"]}])
        self.assertEqual(documento["nodos"], [{"nombre": "tesis-worker", "region": "local", "zona": None}])

    def test_milinucleos(self):
        self.assertEqual([manifiestos.milinucleos(x) for x in ("300m", "1", "0.5", None, "x")], [300, 1000, 500, None, None])


def _respuesta(valores):
    return {"status": "success", "data": {"resultType": "vector", "result": [{"metric": {"pod": p, "container": c}, "value": [0, str(v)]} for (p, c), v in valores.items()]}}


class PrometheusTests(unittest.TestCase):
    def captura(self, fin_uso=12.5):
        pod = ("user-6f7d8c9b4-x2x3x", "user")
        consultas = []
        for t, uso, periodos, estrangulados, memoria in ((100.0, 10.0, 1000, 5, 2_000_000), (160.0, fin_uso, 1600, 9, 2_100_000)):
            for metrica, valor in (("container_cpu_usage_seconds_total", uso), ("container_cpu_cfs_periods_total", periodos), ("container_cpu_cfs_throttled_periods_total", estrangulados),
                                   ("container_cpu_cfs_throttled_seconds_total", 0.25), ("container_memory_working_set_bytes", memoria), ("kube_pod_container_resource_limits", 0.3),
                                   ("kube_pod_container_status_restarts_total", 0)):
                consultas.append({"consulta": metrica + '{namespace="ss-x"}', "tiempo": t, "respuesta": _respuesta({pod: valor})})
        return {"esquema": "plataforma/captura-prometheus", "base": "http://x", "consultas": consultas}

    def test_lecturas_en_los_bordes_por_contenedor(self):
        (registro,) = [desde_json(MetricaServicio, m) for m in prometheus.metricas(self.captura(), {"m1": (100.0, 160.0)})]
        self.assertEqual((registro.servicio, registro.pod, registro.contenedor), ("user", "user-6f7d8c9b4-x2x3x", "user"))
        self.assertEqual((registro.cpu.usage_usec.inicio, registro.cpu.usage_usec.fin), (10_000_000, 12_500_000))
        self.assertEqual((registro.cpu.nr_periods.fin - registro.cpu.nr_periods.inicio, registro.cpu.nr_throttled.fin - registro.cpu.nr_throttled.inicio), (600, 4))
        self.assertEqual((registro.limite_cpu_milinucleos, registro.memoria.current_muestras, registro.reiniciado), (300, [2_000_000, 2_100_000], False))
        self.assertEqual((registro.lectura.nivel, registro.lectura.bordes), ("pod", "lecturas"))
        self.assertNotIn("cpu.nr_periods", registro.lectura.no_registrados)
        self.assertIn("memoria.pgfault", registro.lectura.no_registrados)

    def test_contador_que_retrocede_es_un_reinicio(self):
        (registro,) = prometheus.metricas(self.captura(fin_uso=1.0), {"m1": (100.0, 160.0)})
        self.assertTrue(registro["reiniciado"])

    def test_servicio_del_pod(self):
        self.assertEqual(prometheus.servicio_de_pod("orders-db-7c9d8f6b5-abcde"), "orders-db")
        self.assertEqual(prometheus.servicio_de_pod("x", [{"pod": "x", "servicio": "y"}]), "y")


if __name__ == "__main__":
    unittest.main()
