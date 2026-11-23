"""Enciende y apaga el trazado de una copia de Sock Shop, front-end incluido, sin cambiar imágenes.

    python3 plataforma/entorno/frontend_trazas/conmutar.py encender --ns ss-x [--todo]
    python3 plataforma/entorno/frontend_trazas/conmutar.py apagar   --ns ss-x [--todo] [--overlay plataforma/entorno/campana/ss-x]
    python3 plataforma/entorno/frontend_trazas/conmutar.py estado   --ns ss-x

Front-end. Encender aplica el ConfigMap `front-end-trazas` (trazas.js y su prueba) y un parche
del Deployment que monta el ConfigMap en /trazas, cambia la orden a
`node -r /trazas/trazas.js server.js` (la imagen arranca con `npm start`, que ejecuta
`node server.js`) y fija TRAZAS_ZIPKIN. Apagar quita exactamente esas tres cosas, así que el
Deployment vuelve a la especificación original; con --overlay se comprueba con `kubectl diff -k`.
El cambio reinicia el pod del front-end (Node no tiene un calentamiento comparable al de la JVM).

Con --todo se conmuta además el trazado del resto de servicios, con el mismo interruptor que
`campana2.set_tracing` (bandera `spring.zipkin.enabled` en JAVA_OPTS de los servicios Java y
ZIPKIN en payment) y ZIPKIN en user y catalogue, que también emiten spans si la variable existe.
Así el censo estructural (trazado encendido) y la ventana de medición (trazado apagado) usan la
misma copia y las mismas imágenes.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CONFIGMAP = "front-end-trazas"
VOLUMEN = "trazas"
MONTAJE = "/trazas"
ORDEN = ["node", "-r", "/trazas/trazas.js", "server.js"]
COLECTOR_V2 = "http://zipkin.jaeger.svc.cluster.local:9411/api/v2/spans"
COLECTOR_V1 = "http://zipkin.jaeger.svc.cluster.local:9411/api/v1/spans"
JAVA = ("carts", "orders", "queue-master", "shipping")
GO_CON_ZIPKIN = ("payment", "user", "catalogue")


def _run(cmd, stdin=None):
    return subprocess.run(cmd, input=stdin, capture_output=True, text=True, check=True, timeout=900).stdout


def _indice(spec, nombre="front-end"):
    for i, c in enumerate(spec["spec"]["template"]["spec"]["containers"]):
        if c["name"] == nombre:
            return i
    raise RuntimeError(f"el Deployment no tiene el contenedor {nombre}")


def encendido(deploy):
    c = deploy["spec"]["template"]["spec"]["containers"][_indice(deploy)]
    return c.get("command") == ORDEN


def parche_encender(deploy):
    """Operaciones JSON-patch que añaden el volumen, el montaje, la orden y la variable."""
    i = _indice(deploy)
    pod = deploy["spec"]["template"]["spec"]
    c = pod["containers"][i]
    if c.get("command") not in (None, ORDEN):
        raise RuntimeError(f"el front-end ya tiene una orden propia: {c['command']}")
    if encendido(deploy):
        return []
    base = f"/spec/template/spec/containers/{i}"
    ops = []
    volumen = {"name": VOLUMEN, "configMap": {"name": CONFIGMAP}}
    ops.append({"op": "add", "path": "/spec/template/spec/volumes/-", "value": volumen} if pod.get("volumes")
               else {"op": "add", "path": "/spec/template/spec/volumes", "value": [volumen]})
    montaje = {"name": VOLUMEN, "mountPath": MONTAJE, "readOnly": True}
    ops.append({"op": "add", "path": f"{base}/volumeMounts/-", "value": montaje} if c.get("volumeMounts")
               else {"op": "add", "path": f"{base}/volumeMounts", "value": [montaje]})
    ops.append({"op": "add", "path": f"{base}/command", "value": ORDEN})
    variable = {"name": "TRAZAS_ZIPKIN", "value": COLECTOR_V2}
    ops.append({"op": "add", "path": f"{base}/env/-", "value": variable} if c.get("env")
               else {"op": "add", "path": f"{base}/env", "value": [variable]})
    return ops


def parche_apagar(deploy):
    """Operaciones que quitan lo que añadió `parche_encender` (índices de mayor a menor)."""
    i = _indice(deploy)
    pod = deploy["spec"]["template"]["spec"]
    c = pod["containers"][i]
    base = f"/spec/template/spec/containers/{i}"
    ops = []
    if c.get("command") == ORDEN:
        ops.append({"op": "remove", "path": f"{base}/command"})
    for clave, campo, valor in (("env", "name", "TRAZAS_ZIPKIN"), ("volumeMounts", "name", VOLUMEN)):
        filas = c.get(clave) or []
        indices = [k for k, f in enumerate(filas) if f.get(campo) == valor]
        if indices and len(indices) == len(filas):
            ops.append({"op": "remove", "path": f"{base}/{clave}"})
        else:
            ops += [{"op": "remove", "path": f"{base}/{clave}/{k}"} for k in reversed(indices)]
    volumenes = pod.get("volumes") or []
    indices = [k for k, v in enumerate(volumenes) if v.get("name") == VOLUMEN]
    if indices and len(indices) == len(volumenes):
        ops.append({"op": "remove", "path": "/spec/template/spec/volumes"})
    else:
        ops += [{"op": "remove", "path": f"/spec/template/spec/volumes/{k}"} for k in reversed(indices)]
    return ops


def java_opts(opts, encender):
    bandera = "true" if encender else "false"
    return opts.replace("-Dspring.zipkin.enabled=true", f"-Dspring.zipkin.enabled={bandera}").replace(
        "-Dspring.zipkin.enabled=false", f"-Dspring.zipkin.enabled={bandera}")


def configmap_yaml(ns):
    return _run(["kubectl", "-n", ns, "create", "configmap", CONFIGMAP,
                 f"--from-file=trazas.js={AQUI / 'trazas.js'}", f"--from-file=prueba_trazas.js={AQUI / 'prueba_trazas.js'}",
                 "--dry-run=client", "-o", "yaml"])


def _deploy(ns, nombre="front-end"):
    return json.loads(_run(["kubectl", "-n", ns, "get", f"deploy/{nombre}", "-o", "json"]))


def _parchear(ns, ops, nombre="front-end"):
    if ops:
        _run(["kubectl", "-n", ns, "patch", f"deploy/{nombre}", "--type=json", "-p", json.dumps(ops)])


def _esperar(ns, nombres):
    for nombre in nombres:
        _run(["kubectl", "-n", ns, "rollout", "status", f"deploy/{nombre}", "--timeout=900s"])
    _esperar_http(ns, [n for n in nombres if n in JAVA])


def _esperar_http(ns, nombres, ruta="/health", maximo_s=900, ejecutar=None, reloj=None, dormir=None):
    """Espera a que cada pod responda 200 en `ruta` por el puerto de destino de su Service.

    Los servicios Java de Sock Shop no declaran sonda de disponibilidad: `rollout status` termina
    cuando el contenedor arranca, pero la JVM tarda minutos en escuchar. Sin esta espera, el censo
    que sigue a la conmutación encuentra `shipping` rechazando conexiones y ningún pedido se admite.
    """
    import time

    ejecutar = ejecutar or _run
    reloj = reloj or time.time
    dormir = dormir or time.sleep
    limite = reloj() + maximo_s
    for nombre in nombres:
        servicio = json.loads(ejecutar(["kubectl", "-n", ns, "get", f"svc/{nombre}", "-o", "json"]))
        puerto = servicio["spec"]["ports"][0].get("targetPort", servicio["spec"]["ports"][0]["port"])
        while True:
            pods = json.loads(ejecutar(["kubectl", "-n", ns, "get", "pods", "-l", f"name={nombre}", "-o", "json"]))["items"]
            vivos = [x for x in pods if x["status"].get("phase") == "Running" and not x["metadata"].get("deletionTimestamp")]
            listos = 0
            for pod in vivos:
                try:
                    codigo = ejecutar(["docker", "exec", pod["spec"]["nodeName"], "curl", "-s", "-o", "/dev/null", "-m", "3", "-w",
                                       "%{http_code}", f"http://{pod['status'].get('podIP')}:{puerto}{ruta}"]).strip()
                except subprocess.SubprocessError:
                    codigo = ""
                listos += codigo == "200"
            if vivos and listos == len(vivos):
                break
            if reloj() > limite:
                raise RuntimeError(f"{ns}/{nombre} no responde 200 en {ruta} tras {maximo_s} s")
            dormir(3)


def _resto(ns, encender):
    for nombre in JAVA:
        opts = _run(["kubectl", "-n", ns, "get", f"deploy/{nombre}", "-o",
                     "jsonpath={.spec.template.spec.containers[0].env[?(@.name=='JAVA_OPTS')].value}"]).strip()
        nuevo = java_opts(opts, encender)
        if nuevo != opts:
            _run(["kubectl", "-n", ns, "set", "env", f"deploy/{nombre}", f"JAVA_OPTS={nuevo}"])
    for nombre in GO_CON_ZIPKIN:
        if encender:
            _run(["kubectl", "-n", ns, "set", "env", f"deploy/{nombre}", f"ZIPKIN={COLECTOR_V1}"])
        else:
            _run(["kubectl", "-n", ns, "set", "env", f"deploy/{nombre}", "ZIPKIN-"])


def encender(ns, todo=False):
    _run(["kubectl", "apply", "-f", "-"], stdin=configmap_yaml(ns))
    _parchear(ns, parche_encender(_deploy(ns)))
    if todo:
        _resto(ns, True)
    _esperar(ns, ("front-end",) + ((JAVA + GO_CON_ZIPKIN) if todo else ()))
    return estado(ns)


def apagar(ns, todo=False, overlay=None):
    _parchear(ns, parche_apagar(_deploy(ns)))
    if todo:
        _resto(ns, False)
    _esperar(ns, ("front-end",) + ((JAVA + GO_CON_ZIPKIN) if todo else ()))
    _run(["kubectl", "-n", ns, "delete", "configmap", CONFIGMAP, "--ignore-not-found"])
    resultado = estado(ns)
    if overlay:
        diff = subprocess.run(["kubectl", "diff", "-k", str(overlay)], capture_output=True, text=True)
        resultado["igual_al_overlay"] = diff.returncode == 0
        if diff.returncode != 0:
            resultado["diferencias"] = diff.stdout[-3000:]
    return resultado


def estado(ns):
    dep = _deploy(ns)
    return {"ns": ns, "front_end_trazado": encendido(dep), "generacion": dep["metadata"].get("generation")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("encender", "apagar", "estado"))
    parser.add_argument("--ns", required=True)
    parser.add_argument("--todo", action="store_true", help="también Java, payment, user y catalogue")
    parser.add_argument("--overlay", help="al apagar, comprobar que la copia vuelve a este overlay")
    args = parser.parse_args(argv)
    if args.orden == "encender":
        salida = encender(args.ns, args.todo)
    elif args.orden == "apagar":
        salida = apagar(args.ns, args.todo, args.overlay)
    else:
        salida = estado(args.ns)
    print(json.dumps(salida, indent=1))
    return 0 if salida.get("igual_al_overlay", True) else 1


if __name__ == "__main__":
    sys.exit(main())
