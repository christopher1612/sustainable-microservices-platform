import copy
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from entorno.frontend_trazas import conmutar as c

AQUI = Path(__file__).resolve().parent


def front_original():
    """El front-end de campana2/base: sin orden propia, con el ConfigMap del inicio de sesión."""
    return {
        "metadata": {"generation": 1},
        "spec": {"template": {"spec": {
            "containers": [{
                "name": "front-end",
                "image": "weaveworksdemos/front-end:0.3.12",
                "env": [{"name": "SESSION_REDIS", "value": "true"}],
                "volumeMounts": [{"name": "login-fix", "mountPath": "/usr/src/app/api/user/index.js", "subPath": "index.js"}],
            }],
            "volumes": [{"name": "login-fix", "configMap": {"name": "front-end-login-fix"}}],
        }}},
    }


def aplicar(doc, ops):
    """JSON-patch mínimo (add, remove) para comprobar los parches sin clúster."""
    doc = copy.deepcopy(doc)
    for op in ops:
        partes = op["path"].strip("/").split("/")
        padre = doc
        for p in partes[:-1]:
            padre = padre[int(p)] if isinstance(padre, list) else padre[p]
        ultima = partes[-1]
        if op["op"] == "add":
            if isinstance(padre, list):
                padre.append(op["value"]) if ultima == "-" else padre.insert(int(ultima), op["value"])
            else:
                padre[ultima] = op["value"]
        elif op["op"] == "remove":
            if isinstance(padre, list):
                del padre[int(ultima)]
            else:
                del padre[ultima]
    return doc


class Parches(unittest.TestCase):
    def test_encender_y_apagar_vuelve_al_original(self):
        original = front_original()
        encendido = aplicar(original, c.parche_encender(original))
        contenedor = encendido["spec"]["template"]["spec"]["containers"][0]
        self.assertEqual(contenedor["command"], ["node", "-r", "/trazas/trazas.js", "server.js"])
        self.assertIn({"name": "trazas", "mountPath": "/trazas", "readOnly": True}, contenedor["volumeMounts"])
        self.assertIn({"name": "TRAZAS_ZIPKIN", "value": c.COLECTOR_V2}, contenedor["env"])
        self.assertIn({"name": "trazas", "configMap": {"name": "front-end-trazas"}}, encendido["spec"]["template"]["spec"]["volumes"])
        self.assertTrue(c.encendido(encendido))
        self.assertEqual(c.parche_encender(encendido), [])
        apagado = aplicar(encendido, c.parche_apagar(encendido))
        self.assertEqual(apagado, original)
        self.assertFalse(c.encendido(apagado))
        self.assertEqual(c.parche_apagar(apagado), [])

    def test_sin_listas_previas(self):
        original = front_original()
        pod = original["spec"]["template"]["spec"]
        del pod["volumes"]
        del pod["containers"][0]["env"]
        del pod["containers"][0]["volumeMounts"]
        encendido = aplicar(original, c.parche_encender(original))
        self.assertEqual(aplicar(encendido, c.parche_apagar(encendido)), original)

    def test_no_pisa_una_orden_ajena(self):
        original = front_original()
        original["spec"]["template"]["spec"]["containers"][0]["command"] = ["npm", "start"]
        with self.assertRaises(RuntimeError):
            c.parche_encender(original)

    def test_bandera_de_los_servicios_java(self):
        opts = "-Xmx128m -Dspring.zipkin.enabled=false -Dzipkin_host=zipkin"
        self.assertIn("enabled=true", c.java_opts(opts, True))
        self.assertEqual(c.java_opts(c.java_opts(opts, True), False), opts)


class Componente(unittest.TestCase):
    def test_el_componente_usa_la_misma_orden_y_colector(self):
        texto = (AQUI / "kustomization.yaml").read_text()
        self.assertIn('command: ["node", "-r", "/trazas/trazas.js", "server.js"]', texto)
        self.assertIn(c.COLECTOR_V2, texto)
        self.assertIn("name: front-end-trazas", texto)


class EsperaHttp(unittest.TestCase):
    def _ejecutar(self, respuestas):
        llamadas = []

        def ejecutar(cmd):
            llamadas.append(cmd)
            if cmd[0] == "kubectl" and cmd[4].startswith("svc/"):
                return json.dumps({"spec": {"ports": [{"port": 80, "targetPort": 8080}]}})
            if cmd[0] == "kubectl" and cmd[4] == "pods":
                return json.dumps({"items": [{"metadata": {"name": "orders-1"}, "status": {"phase": "Running", "podIP": "10.0.0.9"},
                                              "spec": {"nodeName": "tesis-worker"}}]})
            r = respuestas.pop(0)
            if r is None:
                raise subprocess.CalledProcessError(7, cmd)
            return r
        return ejecutar, llamadas

    def test_espera_hasta_que_responde(self):
        ejecutar, llamadas = self._ejecutar([None, "000", "200"])
        c._esperar_http("ss-x", ["orders"], ejecutar=ejecutar, reloj=lambda: 0.0, dormir=lambda s: None)
        curls = [c for c in llamadas if c[0] == "docker"]
        self.assertEqual(len(curls), 3)
        self.assertEqual(curls[-1][-1], "http://10.0.0.9:8080/health")

    def test_se_rinde_al_tope(self):
        ejecutar, _ = self._ejecutar(["503"] * 5)
        reloj = iter([0.0, 0.0, 1000.0, 1000.0])
        with self.assertRaises(RuntimeError):
            c._esperar_http("ss-x", ["orders"], maximo_s=900, ejecutar=ejecutar, reloj=lambda: next(reloj), dormir=lambda s: None)


@unittest.skipUnless(shutil.which("node"), "hace falta node para la prueba del módulo")
class ModuloNode(unittest.TestCase):
    def test_prueba_del_modulo(self):
        r = subprocess.run(["node", "--no-deprecation", str(AQUI / "prueba_trazas.js")], capture_output=True, text=True, timeout=60)
        salida = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertEqual(r.returncode, 0, salida)
        self.assertEqual(salida["fallos"], [])
        self.assertGreaterEqual(salida["spans"], 2)


if __name__ == "__main__":
    unittest.main()
