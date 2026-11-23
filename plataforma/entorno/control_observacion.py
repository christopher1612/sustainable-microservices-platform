"""Obsolete runner for protocoloControl.md. Do not launch it.

protocoloEvaluacion.md replaces that method and has not been executed.
This script does not implement the new gate, the fixed journey count, or
the repetitions. A joule delta here is not evidence.
"""

import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if __package__ and "." in __package__:
    from .recorrido import journey
    from ..metricas.control import delta_zonas, lado_a_lado
    from ..metricas.kepler import pod_energy_rows
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno.recorrido import journey
    from metricas.control import delta_zonas, lado_a_lado
    from metricas.kepler import pod_energy_rows

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "documentacion" / "solucion" / "controlObservacion.json"
RESTORE = Path("/tmp/control-observacion-restore.json")
FRONT = "http://127.0.0.1:18082"
PROM = "http://127.0.0.1:19090"
JAEGER = "http://127.0.0.1:16686"
JAVA = ("carts", "orders", "queue-master", "shipping")
USERS = (1, 5, 10)
WARMUP_S = 15
PLATEAU_S = 60
SERVICES = (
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
    "jaeger",
)


def main():
    forwards = _forwards()
    switched = False
    try:
        _wait_http(f"{FRONT}/catalogue")
        _wait_http(f"{PROM}/-/ready")
        _redis_writes()
        saved = _save_observation_env()
        RESTORE.write_text(json.dumps(saved))
        points = []
        points.extend(_windows("con"))
        if any(point["pedidos_201"] == 0 for point in points):
            raise RuntimeError("path did not close; observation stack left on")
        switched = True
        _set_observation(False)
        points.extend(_windows("sin"))
        OUT.write_text(json.dumps(_report(points), indent=2) + "\n")
        print(f"wrote {OUT}", flush=True)
    finally:
        if switched:
            _set_observation(True)
            if RESTORE.exists():
                RESTORE.unlink()
        for proc in forwards:
            proc.terminate()


def _windows(condicion):
    rows = []
    for users in USERS:
        print(f"{condicion} users={users} warmup", flush=True)
        _load(users, WARMUP_S)
        inicio = _snapshot()
        print(f"{condicion} users={users} plateau", flush=True)
        path = _load(users, PLATEAU_S)
        fin = _snapshot()
        rows.append(
            {
                "condicion": condicion,
                "usuarios": users,
                "pedidos_201": path["orders_201"],
                "pedidos": path["orders"],
                "deltas": delta_zonas(inicio, fin),
            }
        )
    return rows


def _report(points):
    pairs = []
    by_users = {}
    for point in points:
        by_users.setdefault(point["usuarios"], {})[point["condicion"]] = point
    for users, pair in sorted(by_users.items()):
        pairs.append(
            {
                "usuarios": users,
                "pedidos_con": pair.get("con", {}).get("pedidos_201"),
                "pedidos_sin": pair.get("sin", {}).get("pedidos_201"),
                "lado_a_lado": lado_a_lado(
                    _by_service(pair.get("con", {}).get("deltas") or []),
                    _by_service(pair.get("sin", {}).get("deltas") or []),
                ),
            }
        )
    return {
        "fuente": "kepler_pod_cpu_joules_total",
        "clase": "estimacion",
        "no_es_regla": True,
        "puntos": points,
        "comparacion": pairs,
    }


def _by_service(deltas):
    grouped = {}
    for row in deltas:
        if not row.get("valido"):
            continue
        key = (row.get("servicio"), row["zone"])
        grouped.setdefault(key, 0)
        grouped[key] += row["joules"]
    return [
        {"servicio": servicio, "zone": zone, "joules": joules, "valido": True, "clase": "estimacion"}
        for (servicio, zone) in sorted(grouped)
        for joules in (grouped[(servicio, zone)],)
    ]


def _snapshot():
    query = 'kepler_pod_cpu_joules_total{pod_namespace=~"sock-shop|jaeger"}'
    url = f"{PROM}/api/v1/query?" + urllib.parse.urlencode({"query": query})
    with urllib.request.urlopen(url, timeout=30) as resp:
        payload = json.loads(resp.read().decode())
    rows = pod_energy_rows(payload)
    for row in rows:
        row["servicio"] = _servicio(row["pod"])
    return rows


def _servicio(pod):
    for name in SERVICES:
        if pod == name or (pod or "").startswith(name + "-"):
            return name
    return pod


def _load(users, seconds):
    deadline = time.time() + seconds
    orders = []

    def worker():
        local = []
        while time.time() < deadline:
            steps = journey(FRONT, pause_after_login=1)
            local.append(dict(steps).get("POST /orders"))
        return local

    with ThreadPoolExecutor(max_workers=users) as pool:
        for result in pool.map(lambda _: worker(), range(users)):
            orders.extend(result)
    return {"orders": len(orders), "orders_201": sum(1 for status in orders if status == 201)}


def _save_observation_env():
    saved = {"java": {}, "payment_zipkin": _env("sock-shop", "payment", "ZIPKIN"), "jaeger_replicas": 1}
    for name in JAVA:
        saved["java"][name] = _env("sock-shop", name, "JAVA_OPTS")
    return saved


def _set_observation(enabled):
    saved = json.loads(RESTORE.read_text()) if RESTORE.exists() else _save_observation_env()
    for name, opts in saved["java"].items():
        if not opts:
            continue
        flag = "true" if enabled else "false"
        patched = opts.replace("-Dspring.zipkin.enabled=true", f"-Dspring.zipkin.enabled={flag}")
        patched = patched.replace("-Dspring.zipkin.enabled=false", f"-Dspring.zipkin.enabled={flag}")
        _run(["kubectl", "-n", "sock-shop", "set", "env", f"deploy/{name}", f"JAVA_OPTS={patched}"])
    if enabled and saved.get("payment_zipkin"):
        _run(["kubectl", "-n", "sock-shop", "set", "env", "deploy/payment", f"ZIPKIN={saved['payment_zipkin']}"])
    elif not enabled:
        _run(["kubectl", "-n", "sock-shop", "set", "env", "deploy/payment", "ZIPKIN-"])
    _run(["kubectl", "-n", "jaeger", "scale", "deploy/jaeger", f"--replicas={1 if enabled else 0}"])
    _wait_rollout("sock-shop", list(JAVA) + ["payment"])
    if enabled:
        _run(["kubectl", "-n", "jaeger", "rollout", "status", "deploy/jaeger", "--timeout=300s"])
    else:
        _wait_jaeger_gone()


def _wait_rollout(namespace, names):
    for name in names:
        _run(["kubectl", "-n", namespace, "rollout", "status", f"deploy/{name}", "--timeout=300s"])


def _wait_jaeger_gone():
    for _ in range(90):
        listed = _run(["kubectl", "-n", "jaeger", "get", "pods", "-l", "app=jaeger", "--no-headers"])
        if not listed.strip() or "No resources" in listed:
            return
        time.sleep(2)
    raise RuntimeError("jaeger pod still present")


def _env(namespace, deploy, key):
    raw = _run(
        [
            "kubectl",
            "-n",
            namespace,
            "get",
            f"deploy/{deploy}",
            "-o",
            f"jsonpath={{.spec.template.spec.containers[0].env[?(@.name=='{key}')].value}}",
        ]
    )
    return raw.strip()


def _redis_writes():
    _run(
        [
            "kubectl",
            "-n",
            "sock-shop",
            "exec",
            "deploy/session-db",
            "--",
            "redis-cli",
            "config",
            "set",
            "stop-writes-on-bgsave-error",
            "no",
        ]
    )


def _forwards():
    specs = (
        ("sock-shop", "svc/front-end", "18082:80"),
        ("monitoring", "svc/prometheus-k8s", "19090:9090"),
    )
    procs = []
    for namespace, target, ports in specs:
        procs.append(
            subprocess.Popen(
                ["kubectl", "-n", namespace, "port-forward", target, ports],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        )
    return procs


def _wait_http(url):
    for _ in range(30):
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(1)
    raise RuntimeError(f"no response from {url}")


def _run(cmd):
    return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)


if __name__ == "__main__":
    main()
