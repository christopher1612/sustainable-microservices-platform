"""Concurrent journeys, one customer each. No energy query.

The cart belongs to the customer id. Sharing one login makes concurrent
workers write one cart. Each slot is carga-NN, with its own address and
card, so the purchase path stays the one already inscribed.
"""

import json
import sys
import time
import urllib.error
import urllib.request
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from ..dependencias.registro_front import edges_from_front_log
    from .admision import censo_completo, grafo_java, viaje_admitido
    from .cuentas import Turno, cuentas
    from .puerta_seca import (
        JAEGER,
        _forwards,
        _front_log,
        _grafo_publico,
        _redis_writes,
        _resumen,
        _traces,
        _wait_http,
    )
    from .recorrido import viaje_registrado
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from dependencias.registro_front import edges_from_front_log
    from entorno.admision import censo_completo, grafo_java, viaje_admitido
    from entorno.cuentas import Turno, cuentas
    from entorno.puerta_seca import (
        JAEGER,
        _forwards,
        _front_log,
        _grafo_publico,
        _redis_writes,
        _resumen,
        _traces,
        _wait_http,
    )
    from entorno.recorrido import viaje_registrado

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "documentacion" / "solucion" / "aristasCenso.json"
INGEST_S = 3
FRONT = "http://127.0.0.1:18082"
ADDRESS = {"number": "1", "street": "Carga", "city": "Cuenca", "postcode": "010101", "country": "EC"}
CARD = {"longNum": "4242424242424242", "expires": "12/99", "ccv": "123"}


def main():
    forwards = _forwards()
    try:
        _wait_http(f"{FRONT}/catalogue")
        _redis_writes()
        for fila in cuentas(10):
            asegurar(fila)
            print(f"cuenta {fila['username']}", flush=True)
        puerta = _ventana(1, 5)
        puntos = []
        if _todas(puerta):
            _wait_http(JAEGER + "/")
            for users in (1, 5, 10):
                print(f"punto {users}", flush=True)
                puntos.append(_punto(users))
        payload = {"cuentas": "carga-01..10", "puerta": _resumen(puerta), "puntos": puntos}
        OUT.write_text(json.dumps(payload, indent=2) + "\n")
        print(json.dumps({"puerta": payload["puerta"]["admitidos"], "puntos": [p.get("bloqueado") for p in puntos]}), flush=True)
    finally:
        for proc in forwards:
            proc.terminate()


def asegurar(cuenta):
    status, body, cookie = _call("POST", "/register", cuenta, "")
    if status != 200:
        status, body, cookie = _call("GET", "/login", None, "", cuenta["username"], cuenta["password"])
        if status != 200:
            raise RuntimeError(f"no entra {cuenta['username']}: {status} {body[:180]}")
    if not _tiene(cookie, "/address", "street"):
        status, body, cookie = _call("POST", "/addresses", ADDRESS, cookie)
        if status >= 400:
            raise RuntimeError(f"direccion {cuenta['username']}: {status} {body[:180]}")
    if not _tiene(cookie, "/card", "number"):
        status, body, cookie = _call("POST", "/cards", CARD, cookie)
        if status >= 400:
            raise RuntimeError(f"tarjeta {cuenta['username']}: {status} {body[:180]}")


def _tiene(cookie, path, campo):
    status, body, _ = _call("GET", path, None, cookie)
    if status != 200:
        return False
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError:
        return False
    return isinstance(parsed, dict) and parsed.get("status_code") != 500 and bool(parsed.get(campo))


def _punto(users):
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    start_us = int(time.time() * 1_000_000)
    ventana = _ventana(users, 30)
    resumen = _resumen(ventana)
    if resumen["admitidos"] != 30:
        return {"usuarios": users, "bloqueado": True, "ventana": resumen}
    time.sleep(INGEST_S)
    traces, truncated = _traces(start_us)
    grafo = grafo_java(edges_from_jaeger(traces), edges_from_front_log(_front_log(started)))
    grafo["truncado"] = truncated
    censo = censo_completo(grafo["aristas"], resumen["admitidos"])
    grafo["censo"] = censo
    if truncated or not censo:
        grafo["completo"] = False
        grafo["n"] = None
        grafo["informe"] = {
            "recomendaciones": [],
            "silencio": [{"motivo": "traza_truncada" if truncated else "censo_incompleto", "k_elegido": None}],
        }
    publico = _grafo_publico(grafo)
    publico["cuentas_distintas"] = users
    return {"usuarios": users, "bloqueado": False, "ventana": resumen, "grafo": publico}


def _ventana(users, count):
    turno = Turno(cuentas(users))

    def uno(_):
        fila = turno.tomar()
        try:
            return viaje_admitido(viaje_registrado(FRONT, username=fila["username"], password=fila["password"]))
        finally:
            turno.soltar(fila)

    with ThreadPoolExecutor(max_workers=users) as pool:
        return list(pool.map(uno, range(count)))


def _todas(ventana):
    return bool(ventana) and all(item["admitido"] for item in ventana)


def _call(method, path, body, cookie, username=None, password=None):
    headers = {}
    if cookie:
        headers["Cookie"] = cookie
    if username:
        headers["Authorization"] = "Basic " + b64encode(f"{username}:{password}".encode()).decode()
    data = None if body is None else json.dumps(body).encode()
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(FRONT + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode(errors="replace")
            status = resp.status
            fresh = [v.split(";", 1)[0] for k, v in resp.headers.items() if k.lower() == "set-cookie"]
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode(errors="replace")
        status = exc.code
        fresh = [v.split(";", 1)[0] for k, v in exc.headers.items() if k.lower() == "set-cookie"]
    return status, raw, _merge(cookie, fresh)


def _merge(cookie, fresh):
    jar = {}
    if cookie:
        for part in cookie.split("; "):
            if "=" in part:
                name, value = part.split("=", 1)
                jar[name] = value
    for part in fresh:
        if "=" in part:
            name, value = part.split("=", 1)
            jar[name] = value
    return "; ".join(f"{name}={value}" for name, value in jar.items())


if __name__ == "__main__":
    main()
