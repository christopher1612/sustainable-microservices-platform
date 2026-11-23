"""Coverage diagnosis for R1-R4. Inscription: protocoloCoberturaR1R4.md.

No energy campaign. B(e) is the request plus the response size of every
Zipkin client span. One Jaeger read covers the whole cell and is split by
span start time: plateau [load start, last response), drain, then the 60 s
silence. Drain calls enter neither ratio. The plateau rate uses the measured
plateau duration. Every client span is kept as a raw row so the diagnosis
can be recomputed without the cluster (recalcular_cobertura.py).
"""

import json
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from ..dependencias.ventanas import filas_cliente, partir_por_tramos
    from .admision import censo_completo, grafo_java
    from .carga_aislada import _todas, _ventana, asegurar
    from .cuentas import cuentas
    from .medicion_r2 import (
        _censo_ok,
        _comando_orders,
        _env_port,
        _esperar,
        _forwards_front,
        _imagen,
        _puerto,
    )
    from .puerta_seca import JAEGER, _forwards, _redis_writes, _wait_http
    from ..informe import informe_de_fuentes
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from dependencias.ventanas import filas_cliente, partir_por_tramos
    from entorno.admision import censo_completo, grafo_java
    from entorno.carga_aislada import _todas, _ventana, asegurar
    from entorno.cuentas import cuentas
    from entorno.medicion_r2 import (
        _censo_ok,
        _comando_orders,
        _env_port,
        _esperar,
        _forwards_front,
        _imagen,
        _puerto,
    )
    from entorno.puerta_seca import JAEGER, _forwards, _redis_writes, _wait_http
    from informe import informe_de_fuentes

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "documentacion" / "solucion" / "coberturaR1R4.json"
SPANS = ROOT / "documentacion" / "solucion" / "coberturaSpans.jsonl"
VERSION = 2
PEDIDOS = 150
USUARIOS = (1, 5, 10)
ARRANQUE_S = 15
MESETA_S = 60
DRENAJE_S = 10
SILENCIO_S = 60
TRACE_LIMIT = 2000
FRONT = "http://127.0.0.1:18082"
SERVICIOS = ("orders", "carts", "payment", "shipping", "user")
# R4 keeps the original call census; only R2 changes it.
CENSO = {"original": "original", "r4": "original", "r2": "r2"}


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "medir"
    if modo not in ("medir", "original", "r2", "r4"):
        raise SystemExit("uso: diagnostico_cobertura.py medir|original|r2|r4")
    conditions = ("original", "r2") if modo == "medir" else (modo,)
    forwards = _forwards() + _forwards_front()
    try:
        _wait_http(f"{FRONT}/catalogue")
        _redis_writes()
        for fila in cuentas(10):
            asegurar(fila)
        payload = _cargar()
        celdas = payload.get("celdas") or []
        for condicion in conditions:
            aplicar_obs(condicion)
            time.sleep(ARRANQUE_S)
            if not _todas(_ventana(1, 10)):
                raise RuntimeError(f"puerta fallida en {condicion}")
            if not _todas(_ventana(5, 50)):
                raise RuntimeError(f"calentamiento JVM fallido en {condicion}")
            for users in USUARIOS:
                if _hecha(celdas, condicion, users):
                    print(f"omitida {condicion} u={users}", flush=True)
                    continue
                print(f"celda {condicion} u={users}", flush=True)
                celdas = [c for c in celdas if (c.get("condicion"), c.get("usuarios")) != (condicion, users)]
                _quitar_filas(condicion, users)
                celdas.append(_celda(condicion, users))
                _guardar({"celdas": celdas})
        _guardar({"celdas": celdas})
        print(json.dumps({"celdas": len(celdas)}), flush=True)
    finally:
        for proc in forwards:
            proc.terminate()


def aplicar_obs(condicion):
    if condicion == "original":
        _imagen("tesis-orders-obs:0.4.7", "weaveworksdemos/user:0.4.7")
        _comando_orders(["sh", "-c", "exec java $JAVA_OPTS -jar ./app.jar --port=8080"])
        _puerto_orders(8080)
        _env_port(None)
        _puerto_user(80)
    elif condicion == "r4":
        # R4 field projection: orders asks for the fields it consumes, user answers with them.
        # The proxy runs as uid 10001 without file capabilities, so it cannot bind
        # port 80; like R2 it listens on 8080 and the original process on 8084.
        _imagen("tesis-orders-r4-obs:0.4.7", "tesis-user-r4:0.4.7")
        _comando_orders(["sh", "-c", "exec java $JAVA_OPTS -jar ./app.jar --port=8080"])
        _puerto_orders(8080)
        _env_port("8080")
        _puerto_user(8080)
    elif condicion == "r2":
        _imagen("tesis-orders-r2-obs:0.4.7", "tesis-user-r2:0.4.7")
        _comando_orders(["sh", "-c", "exec java $JAVA_OPTS -jar ./app.jar --port=8080"])
        _puerto_orders(8080)
        _env_port("8080")
        _puerto_user(8080)
    else:
        raise ValueError(condicion)
    _esperar()
    _esperar_pedidos()
    print(f"condicion {condicion}", flush=True)


def _puerto_orders(port):
    patch = json.dumps([{"op": "replace", "path": "/spec/ports/0/targetPort", "value": port}])
    subprocess.check_output(["kubectl", "-n", "sock-shop", "patch", "svc", "orders", "--type=json", "-p", patch], text=True, stderr=subprocess.STDOUT)
    for probe in ("readinessProbe", "livenessProbe"):
        try:
            subprocess.check_output(
                [
                    "kubectl", "-n", "sock-shop", "patch", "deploy", "orders", "--type=json", "-p",
                    json.dumps([{"op": "replace", "path": f"/spec/template/spec/containers/0/{probe}/httpGet/port", "value": port}]),
                ],
                text=True,
                stderr=subprocess.STDOUT,
            )
        except subprocess.CalledProcessError:
            pass


def _puerto_user(port):
    patch = json.dumps([{"op": "replace", "path": "/spec/ports/0/targetPort", "value": port}])
    subprocess.check_output(["kubectl", "-n", "sock-shop", "patch", "svc", "user", "--type=json", "-p", patch], text=True, stderr=subprocess.STDOUT)
    for probe in ("readinessProbe", "livenessProbe"):
        subprocess.check_output(
            [
                "kubectl", "-n", "sock-shop", "patch", "deploy", "user", "--type=json", "-p",
                json.dumps([{"op": "replace", "path": f"/spec/template/spec/containers/0/{probe}/httpGet/port", "value": port}]),
            ],
            text=True,
            stderr=subprocess.STDOUT,
        )


def _esperar_pedidos():
    deadline = time.time() + 360
    while time.time() < deadline:
        try:
            if _todas(_ventana(1, 1)):
                return
        except Exception as exc:
            print(f"pedido pendiente: {exc}", flush=True)
        print("esperando HTTP 201", flush=True)
        time.sleep(15)
    raise RuntimeError("sin HTTP 201 tras el arranque")


def _celda(condicion, users):
    inicio_us = _ahora_us()
    viajes = _ventana(users, PEDIDOS)
    fin_meseta_us = _ahora_us()
    admitidos = sum(1 for item in viajes if item["admitido"])
    time.sleep(DRENAJE_S)
    inicio_silencio_us = _ahora_us()
    time.sleep(SILENCIO_S)
    fin_silencio_us = _ahora_us()
    time.sleep(5)  # let the collector flush the last spans
    tramos = {
        "meseta": (inicio_us, fin_meseta_us),
        "drenaje": (fin_meseta_us, inicio_silencio_us),
        "silencio": (inicio_silencio_us, fin_silencio_us),
    }
    payload, truncated = _traces(inicio_us, fin_silencio_us + 5_000_000)
    partes = partir_por_tramos(payload, tramos)
    meseta_s = round((fin_meseta_us - inicio_us) / 1_000_000, 3)
    silencio_s = round((fin_silencio_us - inicio_silencio_us) / 1_000_000, 3)
    grafo = grafo_java(edges_from_jaeger(partes["meseta"]), [])
    llamadas = {row["target"]: row["calls"] for row in grafo["aristas"]}
    censo = _censo_ok(admitidos, llamadas, CENSO[condicion])
    report = informe_de_fuentes(
        partes["meseta"],
        "",
        None,
        None,
        None,
        completo=bool(censo),
        jaeger_silencio=partes["silencio"],
        duracion_meseta_s=meseta_s,
        duracion_silencio_s=silencio_s,
    )
    _anexar_filas(filas_cliente(payload, tramos, condicion=condicion, usuarios=users))
    return {
        "condicion": condicion,
        "usuarios": users,
        "admitidos": admitidos,
        "llamadas": llamadas,
        "censo": censo,
        "cobertura_tamano": cobertura(grafo["aristas"]),
        "jaeger_truncado": truncated,
        "tramos_us": tramos,
        "duracion_meseta_s": meseta_s,
        "duracion_silencio_s": silencio_s,
        "aristas": grafo["aristas"],
        "drenaje": edges_from_jaeger(partes["drenaje"]),
        "silencio_por_arista": report.get("silencio_por_arista") or [],
        "recomendacion": report["recomendacion"],
    }


def cobertura(aristas):
    """Share of client spans per edge that carry both size tags."""
    return [
        {
            "source": row["source"],
            "target": row["target"],
            "spans": row["calls"],
            "con_ambas_etiquetas": row["spans_con_tamano"],
            "completa": row["calls"] > 0 and row["spans_con_tamano"] == row["calls"],
        }
        for row in aristas
    ]


def _ahora_us():
    return int(time.time() * 1_000_000)


def _quitar_filas(condicion, users):
    """Drop the raw rows of a cell that is about to be captured again."""
    if not SPANS.is_file():
        return
    keep = [
        line
        for line in SPANS.read_text().splitlines()
        if line and (json.loads(line).get("condicion"), json.loads(line).get("usuarios")) != (condicion, users)
    ]
    SPANS.write_text("".join(line + "\n" for line in keep))


def _anexar_filas(filas):
    with SPANS.open("a") as handle:
        for fila in filas:
            handle.write(json.dumps(fila, sort_keys=True) + "\n")


def _hecha(celdas, condicion, users):
    return any(row.get("condicion") == condicion and row.get("usuarios") == users and row.get("censo") for row in celdas)


def _cargar():
    """Resume only a run of the current format. An older file starts over."""
    if not OUT.is_file():
        return {}
    try:
        payload = json.loads(OUT.read_text())
    except json.JSONDecodeError:
        return {}
    if payload.get("version") != VERSION:
        SPANS.unlink(missing_ok=True)
        return {}
    return payload


def _guardar(payload):
    OUT.write_text(json.dumps({"version": VERSION, **payload}, indent=2) + "\n")


def _traces(start_us, end_us):
    seen = {}
    truncated = False
    for service in SERVICIOS:
        url = f"{JAEGER}/api/traces?service={service}&start={start_us}&end={end_us}&limit={TRACE_LIMIT}"
        with urllib.request.urlopen(url, timeout=60) as resp:
            payload = json.loads(resp.read().decode())
        data = payload.get("data") or []
        if len(data) >= TRACE_LIMIT:
            truncated = True
        for trace in data:
            seen[trace.get("traceID")] = trace
    return {"data": list(seen.values())}, truncated


if __name__ == "__main__":
    main()
