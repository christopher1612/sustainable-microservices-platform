import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import campana as c
from entorno import sistemas as s
from entorno.test_campana import fila_valida, plan_minimo

AQUI = Path(__file__).resolve().parent
OB = s.PERFILES["online-boutique"]


def fila_ob(**cambios):
    fila = fila_valida()
    del fila["rabbit_idle_cores"], fila["orders_db"]
    fila["pedidos_sistema"] = {"active_ok": True}
    fila["throttled"] = {}
    fila.update(cambios)
    return fila


class Perfiles(unittest.TestCase):
    def test_sin_sistema_es_sock_shop_y_conserva_la_huella(self):
        plan = plan_minimo()
        self.assertEqual(s.nombre(plan), "sock-shop")
        self.assertEqual(s.generador(plan), ("plataforma/entorno/generador_abierto.py", {}))
        self.assertEqual(c.huella_plan(plan), c.huella_plan(json.loads(json.dumps(plan))))

    def test_los_planes_de_sock_shop_no_declaran_sistema(self):
        for nombre in ("e0.json", "e1.json", "s1.json", "s2.json", "s3.json", "s4.json", "s5.json", "censo-captura.json"):
            plan = json.loads((AQUI / "campana" / nombre).read_text())
            self.assertEqual(s.nombre(plan), "sock-shop", nombre)
            self.assertEqual(s.perfil(plan), s.PERFILES["sock-shop"], nombre)

    def test_los_planes_de_online_boutique_usan_su_perfil(self):
        for nombre in ("b0.json", "b1.json", "b2.json", "b3.json", "b-e1.json"):
            plan = json.loads((AQUI / "campana" / nombre).read_text())
            self.assertEqual(s.nombre(plan), "online-boutique", nombre)
            self.assertEqual(s.generador(plan)[0], "plataforma/entorno/viaje_boutique.py", nombre)
            self.assertEqual(c.validar_plan(plan), [], nombre)

    def test_ajustes_del_plan_sobre_el_perfil(self):
        plan = plan_minimo(sistema="online-boutique", perfil={"reglas": ["pedidos"]})
        self.assertEqual(s.perfil(plan)["reglas"], ["pedidos"])
        self.assertEqual(s.perfil(plan)["etiquetas_servicio"], ["app"])
        self.assertEqual(s.PERFILES["online-boutique"]["reglas"], ["pedidos", "estrangulamiento"])

    def test_errores_de_sistema_perfil_y_generador(self):
        self.assertIn("sistema teastore sin perfil", c.validar_plan(plan_minimo(sistema="teastore")))
        errores = " | ".join(c.validar_plan(plan_minimo(perfil={"reglas": ["magia"], "otra": 1}, generador={"opciones": []})))
        for texto in ("regla magia desconocida", "claves desconocidas ['otra']", "generador sin ruta", "opciones no es un objeto"):
            self.assertIn(texto, errores)
        errores = " | ".join(c.validar_plan(plan_minimo(perfil={"pedidos": {"tipo": "admin_json"}})))
        self.assertIn("pedidos sin camino", errores)

    def test_generador_con_opciones(self):
        plan = plan_minimo(generador={"ruta": "plataforma/entorno/viaje_boutique.py", "opciones": {"proceso": "poisson", "sesiones": 60}})
        ruta, opciones = s.generador(plan)
        self.assertEqual(s.opciones_cli(opciones), ["--proceso", "poisson", "--sesiones", "60"])
        self.assertEqual(s.opciones_cli({"x": True, "y": False, "lista": [1, 2]}), ["--lista", "1", "2", "--x"])

    def test_lanza_el_generador_declarado(self):
        with mock.patch.object(c.subprocess, "Popen") as popen:
            c.lanzar_generador("http://h:1", 5, 60, 3, 100.0, None, None, "r.jsonl.gz", "r.json",
                               generador="plataforma/entorno/viaje_boutique.py", opciones={"proceso": "uniforme"})
            cmd = popen.call_args[0][0]
            self.assertEqual(cmd[1], str(c.RAIZ / "plataforma/entorno/viaje_boutique.py"))
            self.assertEqual(cmd[-2:], ["--proceso", "uniforme"])
            c.lanzar_generador("http://h:1", 5, 60, 3, 100.0, None, None, "r.jsonl.gz", "r.json")
            self.assertEqual(popen.call_args[0][0][1], str(c.GENERADOR))

    def test_servicio_por_etiqueta(self):
        self.assertEqual(s.servicio_de_etiquetas({"app": "frontend"}, ["app"]), "frontend")
        self.assertEqual(s.servicio_de_etiquetas({"name": "user", "app": "x"}, ["name"]), "user")
        self.assertIsNone(s.servicio_de_etiquetas({"app": "frontend"}, ["name"]))

    def test_valor_en_un_camino_con_puntos_y_barras(self):
        datos = {"por_metodo": {"hipstershop.EmailService/SendOrderConfirmation": 40}}
        self.assertEqual(s.valor_en(datos, ["por_metodo", "hipstershop.EmailService/SendOrderConfirmation"]), 40)
        with self.assertRaises(KeyError):
            s.valor_en({}, ["por_metodo", "x"])


class ReglasPorPerfil(unittest.TestCase):
    def test_online_boutique_no_exige_rabbitmq_ni_orders_db(self):
        self.assertEqual(c.razones_ventana(fila_ob(), {"no_turbo": 1}, 2_600_000, OB), [])

    def test_reglas_de_online_boutique(self):
        casos = {
            "pedidos_sistema": fila_ob(pedidos_sistema={"active_ok": False, "active_delta": 39, "generator_201": 40}),
            "estrangulamiento": fila_ob(throttled={"frontend": 3}),
            "ausencia": fila_ob(ausentes={"declarados": ["currencyservice"], "presentes": ["currencyservice"]}),
        }
        for texto, fila in casos.items():
            razones = c.razones_ventana(fila, {"no_turbo": 1}, 2_600_000, OB)
            self.assertTrue(any(r.startswith(texto) for r in razones), (texto, razones))

    def test_las_reglas_generales_no_cambian_con_el_perfil(self):
        for regla, cambio in (("drenaje", {"drain": {"ok": False}}), ("banderas", {"flags": {"ok": False}}),
                              ("errores", {"journeys": {"errors_total": 1}})):
            self.assertTrue(any(r.startswith(regla) for r in c.razones_ventana(fila_ob(**cambio), perfil=OB)))

    def test_sock_shop_con_su_perfil_igual_que_sin_perfil(self):
        for fila in (fila_valida(), fila_valida(rabbit_idle_cores=0.9), fila_valida(orders_db={"active_ok": False}),
                     fila_valida(rabbit_idle_cores=None)):
            self.assertEqual(c.razones_ventana(fila, {"no_turbo": 1}, 2_600_000, s.PERFILES["sock-shop"]),
                             c.razones_ventana(fila, {"no_turbo": 1}, 2_600_000))

    def test_fila_de_pedidos(self):
        f = c.fila_pedidos(OB, {"ob-x": 10}, {"ob-x": 50}, "ob-x", 40)
        self.assertTrue(f["active_ok"])
        self.assertIn("SendOrderConfirmation", f["fuente"])
        self.assertFalse(c.fila_pedidos(OB, {"ob-x": None}, {"ob-x": 50}, "ob-x", 40)["active_ok"])
        ss = c.fila_pedidos(s.PERFILES["sock-shop"], {"ss-x": 1}, {"ss-x": 3}, "ss-x", 2)
        self.assertEqual(list(ss), ["before", "after", "active_delta", "generator_201", "active_ok"])


def objeto(kind, nombre, ns="ob-x", aplicado=True):
    meta = {"name": nombre, "namespace": ns}
    if aplicado:
        meta["annotations"] = {"kubectl.kubernetes.io/last-applied-configuration": "{}"}
    return {"kind": kind, "metadata": meta}


class Poda(unittest.TestCase):
    def test_retira_lo_que_el_overlay_deja_de_declarar(self):
        declarados = [{"kind": "Namespace", "metadata": {"name": "ob-x"}}, objeto("Deployment", "frontend"), objeto("Service", "frontend")]
        vivos = [objeto("Deployment", "frontend"), objeto("Deployment", "currencyservice"), objeto("Service", "currencyservice"),
                 objeto("ServiceAccount", "currencyservice"), objeto("ConfigMap", "otel-collector-config"),
                 objeto("ConfigMap", "kube-root-ca.crt", aplicado=False), objeto("ServiceAccount", "default", aplicado=False),
                 objeto("Secret", "algo"), objeto("Deployment", "otro", ns="sock-shop")]
        self.assertEqual(c.a_podar(declarados, vivos, ["ob-x"]),
                         [("ConfigMap", "ob-x", "otel-collector-config"), ("Deployment", "ob-x", "currencyservice"),
                          ("Service", "ob-x", "currencyservice"), ("ServiceAccount", "ob-x", "currencyservice")])

    def test_solo_en_una_copia_del_plan(self):
        with self.assertRaisesRegex(RuntimeError, "no es una copia"):
            c.a_podar([objeto("Deployment", "x", ns="sock-shop")], [], ["ob-x"])
        with self.assertRaisesRegex(RuntimeError, "un solo espacio"):
            c.a_podar([objeto("Deployment", "x"), objeto("Deployment", "y", ns="ob-a")], [], ["ob-x", "ob-a"])

    def test_documentos_json_seguidos(self):
        texto = '{"kind": "Namespace", "metadata": {"name": "a"}}\n{"kind": "List", "items": [{"kind": "Service", "metadata": {"name": "b"}}]}\n'
        self.assertEqual([o["kind"] for o in c.objetos_json(texto)], ["Namespace", "Service"])

    def test_validacion_de_aplicar_y_ausentes(self):
        p = plan_minimo(brazos={"A": {"copia": "ss-x", "ausentes": "currencyservice"}, "B": {"copia": "ss-x"}})
        p["pasos"].append({"id": "ap", "tipo": "aplicar", "overlays": ["x"], "replicas": -1})
        errores = " | ".join(c.validar_plan(p))
        self.assertIn("ausentes debe ser una lista", errores)
        self.assertIn("réplicas no es un entero", errores)


if __name__ == "__main__":
    unittest.main()
