"""R2 stationary measurement. The inscription is protocoloMedicionR2Estacionario.md.

Image and port change together. The dry switch does not read energy.
A window whose Jaeger census does not match the image is not a result.
Joules never admit or reject a window.
"""

import http.client
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from .admision import censo_completo, grafo_java
    from .carga_aislada import _todas, _ventana, asegurar
    from .cuentas import cuentas
    from .puerta_seca import JAEGER, _forwards, _redis_writes, _wait_http
    from ..metricas.control import delta_zonas
    from ..metricas.kepler import pod_energy_rows
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from entorno.admision import censo_completo, grafo_java
    from entorno.carga_aislada import _todas, _ventana, asegurar
    from entorno.cuentas import cuentas
    from entorno.puerta_seca import JAEGER, _forwards, _redis_writes, _wait_http
    from metricas.control import delta_zonas
    from metricas.kepler import pod_energy_rows

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "documentacion" / "solucion" / "evaluacionR2.json"
FRONT = "http://127.0.0.1:18082"
PROM = "http://127.0.0.1:19090"
PEDIDOS = 150
CALENTAMIENTO_PUERTA = 10
CALENTAMIENTO_JVM = 50
REPETICIONES = 10
ORDEN = {
    repeticion: (("original", "r2") if repeticion % 2 else ("r2", "original"))
    for repeticion in range(1, REPETICIONES + 1)
}
ZONAS = ("package", "dram")
SERVICIOS = (
    "carts-db",
    "catalogue-db",
    "session-db",
    "orders-db",
    "user-db",
    "queue-master",
    "front-end",
    "catalogue",
    "shipping",
    "payment",
    "rabbitmq",
    "orders",
    "carts",
    "user",
)


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "seco"
    if modo == "seco":
        seco()
    elif modo == "medir":
        medir()
    else:
        raise SystemExit("uso: medicion_r2.py seco|medir")


def seco():
    forwards = _forwards_front()
    try:
        _wait_http(f"{FRONT}/catalogue")
        _redis_writes()
        asegurar(cuentas(1)[0])
        aplicar("original")
        primera = _puerta()
        aplicar("r2")
        segunda = _puerta()
        print(json.dumps({"original": primera, "r2": segunda}), flush=True)
        if not (primera and segunda):
            raise SystemExit(1)
    finally:
        for proc in forwards:
            proc.terminate()


def medir():
    forwards = _forwards_front() + _forwards_extra()
    try:
        _wait_http(f"{FRONT}/catalogue")
        _wait_http(f"{PROM}/-/ready")
        _wait_http(JAEGER + "/")
        _redis_writes()
        for fila in cuentas(10):
            asegurar(fila)
        actual = None
        ventanas = _cargar()
        for repeticion, condiciones in ORDEN.items():
            for condicion in condiciones:
                pendientes = [u for u in (1, 5, 10) if not _hecha(ventanas, repeticion, condicion, u)]
                if not pendientes:
                    continue
                if actual != condicion:
                    aplicar(condicion)
                    _redis_writes()
                    if not _calentar():
                        actual = None
                        ventanas.append({"repeticion": repeticion, "condicion": condicion, "bloqueado": True, "motivo": "puerta"})
                        _guardar(ventanas)
                        continue
                    actual = condicion
                for usuarios in pendientes:
                    ventanas.append(_ventana_energia(repeticion, condicion, usuarios))
                    _guardar(ventanas)
                    print(json.dumps(ventanas[-1], default=str)[:400], flush=True)
        _guardar(ventanas)
    finally:
        for proc in forwards:
            proc.terminate()


def _ventana_energia(repeticion, condicion, usuarios):
    fallos = []
    admitidos = 0
    llamadas = {}
    for intento in range(1, 5):
        print(f"ventana rep={repeticion} {condicion} usuarios={usuarios} intento={intento}", flush=True)
        start_us = int(time.time() * 1_000_000)
        inicio = _snapshot()
        t0 = time.perf_counter()
        viajes = _ventana(usuarios, PEDIDOS)
        duracion_s = round(time.perf_counter() - t0, 3)
        fin = _snapshot()
        time.sleep(5)
        traces, truncated = _leer_trazas(start_us)
        grafo = grafo_java(edges_from_jaeger(traces), [])
        llamadas = {row["target"]: row["calls"] for row in grafo["aristas"]}
        admitidos = sum(1 for item in viajes if item["admitido"])
        fallos = [fallo for item in viajes for fallo in item["fallos"]][:20]
        censo = _censo_ok(admitidos, llamadas, condicion)
        if censo:
            return {
                "repeticion": repeticion,
                "condicion": condicion,
                "usuarios": usuarios,
                "intento": intento,
                "bloqueado": False,
                "admitidos": admitidos,
                "llamadas": llamadas,
                "duracion_s": duracion_s,
                "jaeger_truncado": truncated,
                "deltas": [row for row in delta_zonas(inicio, fin) if row["zone"] in ZONAS],
            }
    return {
        "repeticion": repeticion,
        "condicion": condicion,
        "usuarios": usuarios,
        "bloqueado": True,
        "motivo": "censo_o_pedidos",
        "admitidos": admitidos,
        "llamadas": llamadas,
        "fallos": fallos,
    }


def _esperado_user(condicion, pedidos):
    return pedidos * (3 if condicion == "original" else 1)


def _censo_ok(admitidos, llamadas, condicion, pedidos=PEDIDOS):
    aristas = [{"target": name, "calls": llamadas.get(name, 0)} for name in ("carts", "payment", "shipping", "user")]
    return (
        admitidos == pedidos
        and censo_completo(aristas, pedidos)
        and llamadas.get("user") == _esperado_user(condicion, pedidos)
    )


def _leer_trazas(start_us):
    end_us = int(time.time() * 1_000_000)
    last_error = None
    for intento in range(1, 5):
        seen = {}
        truncated = False
        try:
            for service in ("orders", "carts", "payment", "shipping", "user"):
                url = (
                    f"{JAEGER}/api/traces?service={service}"
                    f"&start={start_us}&end={end_us}&limit=2000"
                )
                with urllib.request.urlopen(url, timeout=60) as resp:
                    payload = json.loads(resp.read().decode())
                data = payload.get("data") or []
                if len(data) >= 2000:
                    truncated = True
                for trace in data:
                    seen[trace.get("traceID")] = trace
            return {"data": list(seen.values())}, truncated
        except (urllib.error.URLError, TimeoutError, http.client.RemoteDisconnected, ConnectionResetError) as exc:
            last_error = exc
            time.sleep(2 * intento)
            end_us = int(time.time() * 1_000_000)
    raise last_error


def _cargar():
    if not OUT.is_file():
        return []
    try:
        payload = json.loads(OUT.read_text())
    except json.JSONDecodeError:
        return []
    return payload.get("ventanas") or []


def _hecha(ventanas, repeticion, condicion, usuarios):
    return any(
        (not row.get("bloqueado"))
        and row.get("repeticion") == repeticion
        and row.get("condicion") == condicion
        and row.get("usuarios") == usuarios
        for row in ventanas
    )


def _calentar():
    deadline = time.time() + 360
    while time.time() < deadline:
        try:
            _redis_writes()
            if _todas(_ventana(1, CALENTAMIENTO_PUERTA)):
                break
        except Exception as exc:
            print(f"puerta pendiente: {exc}", flush=True)
        print("esperando HTTP 201 tras el arranque del JVM", flush=True)
        time.sleep(15)
    else:
        return False
    return _todas(_ventana(5, CALENTAMIENTO_JVM))


def _puerta():
    return _todas(_ventana(1, CALENTAMIENTO_PUERTA))


def _snapshot():
    query = 'kepler_pod_cpu_joules_total{pod_namespace="sock-shop"}'
    url = f"{PROM}/api/v1/query?" + urllib.parse.urlencode({"query": query})
    with urllib.request.urlopen(url, timeout=30) as resp:
        payload = json.loads(resp.read().decode())
    rows = pod_energy_rows(payload)
    for row in rows:
        row["servicio"] = _servicio(row["pod"])
    return rows


def _servicio(pod):
    for name in SERVICIOS:
        if pod == name or (pod or "").startswith(name + "-"):
            return name
    return pod


def _guardar(ventanas):
    OUT.write_text(json.dumps({"ventanas": ventanas}, indent=2) + "\n")


def _forwards_front():
    return [_popen(["kubectl", "-n", "sock-shop", "port-forward", "svc/front-end", "18082:80"])]


def _forwards_extra():
    return [
        _popen(["kubectl", "-n", "jaeger", "port-forward", "svc/jaeger-query", "16686:80"]),
        _popen(["kubectl", "-n", "monitoring", "port-forward", "svc/prometheus-k8s", "19090:9090"]),
    ]


def _popen(cmd):
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def aplicar(condicion):
    if condicion == "original":
        _imagen("weaveworksdemos/orders:0.4.7", "weaveworksdemos/user:0.4.7")
        _comando_orders(None)
        _puerto(80)
        _env_port(None)
    elif condicion == "r2":
        _imagen("tesis-orders-r2:0.4.7", "tesis-user-r2:0.4.7")
        _comando_orders(["sh", "-c", "exec java $JAVA_OPTS -jar ./app.jar --port=8080"])
        _puerto(8080)
        _env_port("8080")
    else:
        raise ValueError(condicion)
    _esperar()
    print(f"condicion {condicion}", flush=True)


def _imagen(orders, user):
    _run(["kubectl", "-n", "sock-shop", "set", "image", "deploy/orders", f"orders={orders}"])
    _run(["kubectl", "-n", "sock-shop", "set", "image", "deploy/user", f"user={user}"])


def _comando_orders(command):
    if command is None:
        _intentar(["kubectl", "-n", "sock-shop", "patch", "deploy", "orders", "--type=json", "-p", '[{"op":"remove","path":"/spec/template/spec/containers/0/command"}]'])
        return
    payload = json.dumps([{"op": "add", "path": "/spec/template/spec/containers/0/command", "value": command}])
    if _intentar(["kubectl", "-n", "sock-shop", "patch", "deploy", "orders", "--type=json", "-p", payload]):
        return
    payload = json.dumps([{"op": "replace", "path": "/spec/template/spec/containers/0/command", "value": command}])
    _run(["kubectl", "-n", "sock-shop", "patch", "deploy", "orders", "--type=json", "-p", payload])


def _puerto(port):
    patch = json.dumps([{"op": "replace", "path": "/spec/ports/0/targetPort", "value": port}])
    _run(["kubectl", "-n", "sock-shop", "patch", "svc", "orders", "--type=json", "-p", patch])
    _run(["kubectl", "-n", "sock-shop", "patch", "svc", "user", "--type=json", "-p", patch])
    for probe in ("readinessProbe", "livenessProbe"):
        _run(["kubectl", "-n", "sock-shop", "patch", "deploy", "user", "--type=json", "-p", json.dumps([
            {"op": "replace", "path": f"/spec/template/spec/containers/0/{probe}/httpGet/port", "value": port}
        ])])


def _env_port(value):
    if value is None:
        _intentar(["kubectl", "-n", "sock-shop", "set", "env", "deploy/user", "PORT-"])
    else:
        _run(["kubectl", "-n", "sock-shop", "set", "env", "deploy/user", f"PORT={value}"])


def _esperar():
    _run(["kubectl", "-n", "sock-shop", "rollout", "status", "deploy/orders", "--timeout=360s"])
    _run(["kubectl", "-n", "sock-shop", "rollout", "status", "deploy/user", "--timeout=360s"])


def _intentar(cmd):
    try:
        _run(cmd)
    except subprocess.CalledProcessError:
        return False
    return True


def _run(cmd):
    return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)


if __name__ == "__main__":
    main()
