"""Dry purchase gate, then edge reading. No energy query.

Thirty created orders must close before any load point is read. A cart
failure voids that window. The front-end log is kept out of n.
"""

import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from ..dependencias.registro_front import edges_from_front_log
    from .admision import grafo_java, viaje_admitido
    from .recorrido import viaje_registrado
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from dependencias.registro_front import edges_from_front_log
    from entorno.admision import grafo_java, viaje_admitido
    from entorno.recorrido import viaje_registrado

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "documentacion" / "solucion" / "puertaSeca.json"
FRONT = "http://127.0.0.1:18082"
JAEGER = "http://127.0.0.1:16686"
TRACE_LIMIT = 500


def main():
    forwards = _forwards()
    try:
        _wait_http(f"{FRONT}/catalogue")
        _redis_writes()
        puerta = _ventana(1, 5)
        seca = _ventana(1, 30) if _todas(puerta) else []
        puntos = []
        if _todas(puerta) and _todas(seca):
            _wait_http(JAEGER + "/")
            for users in (1, 5, 10):
                puntos.append(_punto(users))
        payload = {"puerta": _resumen(puerta), "seca": _resumen(seca), "puntos": puntos}
        OUT.write_text(json.dumps(payload, indent=2) + "\n")
        print(json.dumps({"puerta": payload["puerta"]["admitidos"], "seca": payload["seca"]["admitidos"], "puntos": len(puntos)}), flush=True)
    finally:
        for proc in forwards:
            proc.terminate()


def _punto(users):
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    start_us = int(time.time() * 1_000_000)
    ventana = _ventana(users, 30)
    resumen = _resumen(ventana)
    if resumen["admitidos"] != 30:
        return {"usuarios": users, "bloqueado": True, "ventana": resumen}
    traces, truncated = _traces(start_us)
    grafo = grafo_java(edges_from_jaeger(traces), edges_from_front_log(_front_log(started)))
    if truncated:
        grafo["completo"] = False
        grafo["n"] = None
        grafo["truncado"] = True
        grafo["informe"] = {"recomendaciones": [], "silencio": [{"motivo": "traza_truncada", "texto": "La consulta de traza llegó al límite.", "k_elegido": None, "hueco": "no_se_emite_regla"}]}
    else:
        grafo["truncado"] = False
    return {"usuarios": users, "bloqueado": False, "ventana": resumen, "grafo": _grafo_publico(grafo)}


def _grafo_publico(grafo):
    return {
        "completo": grafo["completo"],
        "n": grafo["n"],
        "faltan": grafo["faltan"],
        "truncado": grafo.get("truncado", False),
        "aristas": [
            {"source": row["source"], "target": row["target"], "calls": row["calls"], "bytes": row["bytes"]}
            for row in grafo["aristas"]
        ],
        "front": grafo["front"],
        "recomendaciones": grafo["informe"]["recomendaciones"],
        "silencio": grafo["informe"]["silencio"],
        "k_elegido": None,
        "tratamiento_aplicado": None,
    }


def _ventana(users, count):
    with ThreadPoolExecutor(max_workers=users) as pool:
        return list(pool.map(lambda _: _un_viaje(), range(count)))


def _un_viaje():
    started = time.perf_counter()
    try:
        pasos = viaje_registrado(FRONT, pause_after_login=1)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return viaje_admitido([{"paso": "recorrido", "estado": None, "recorte": str(exc)[:240], "latencia_s": round(time.perf_counter() - started, 3)}])
    return viaje_admitido(pasos)


def _todas(ventana):
    return bool(ventana) and all(item["admitido"] for item in ventana)


def _resumen(ventana):
    fallos = [fallo for item in ventana for fallo in item["fallos"]]
    return {
        "pedidos": len(ventana),
        "admitidos": sum(1 for item in ventana if item["admitido"]),
        "fallos": fallos[:20],
    }


def _traces(start_us):
    seen = {}
    truncated = False
    for service in ("orders", "carts", "payment", "shipping", "user"):
        url = f"{JAEGER}/api/traces?service={service}&start={start_us}&limit={TRACE_LIMIT}"
        with urllib.request.urlopen(url, timeout=30) as resp:
            payload = json.loads(resp.read().decode())
        data = payload.get("data") or []
        if len(data) >= TRACE_LIMIT:
            truncated = True
        for trace in data:
            seen[trace.get("traceID")] = trace
    return {"data": list(seen.values())}, truncated


def _front_log(started):
    return _run(["kubectl", "-n", "sock-shop", "logs", "deploy/front-end", f"--since-time={started}"])


def _redis_writes():
    _run(["kubectl", "-n", "sock-shop", "exec", "deploy/session-db", "--", "redis-cli", "config", "set", "stop-writes-on-bgsave-error", "no"])
    reading = _run(["kubectl", "-n", "sock-shop", "exec", "deploy/session-db", "--", "redis-cli", "config", "get", "stop-writes-on-bgsave-error"])
    if "no" not in reading.split():
        raise RuntimeError("redis sigue rechazando escrituras")


def _forwards():
    specs = (
        ("sock-shop", "svc/front-end", "18082:80"),
        ("jaeger", "svc/jaeger-query", "16686:80"),
    )
    procs = []
    for namespace, target, ports in specs:
        procs.append(subprocess.Popen(["kubectl", "-n", namespace, "port-forward", target, ports], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    return procs


def _wait_http(url):
    for _ in range(30):
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(1)
    raise RuntimeError(f"sin respuesta de {url}")


def _run(cmd):
    return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)


if __name__ == "__main__":
    main()
