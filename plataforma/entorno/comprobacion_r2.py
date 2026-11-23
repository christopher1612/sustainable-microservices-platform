"""Structural check for R2. Thirty orders, no energy read.

orders -> user must be 30, not 90. carts, payment and shipping stay at 30.
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from .admision import censo_completo, grafo_java
    from .carga_aislada import _todas, _ventana, asegurar
    from .cuentas import cuentas
    from .puerta_seca import JAEGER, _forwards, _redis_writes, _traces, _wait_http
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from entorno.admision import censo_completo, grafo_java
    from entorno.carga_aislada import _todas, _ventana, asegurar
    from entorno.cuentas import cuentas
    from entorno.puerta_seca import JAEGER, _forwards, _redis_writes, _traces, _wait_http

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "documentacion" / "solucion" / "comprobacionR2.json"
FRONT = "http://127.0.0.1:18082"


def main():
    forwards = _forwards()
    try:
        _wait_http(f"{FRONT}/catalogue")
        _redis_writes()
        asegurar(cuentas(1)[0])
        puerta = _ventana(1, 5)
        if not _todas(puerta):
            OUT.write_text(json.dumps({"puerta": "no_admitida"}, indent=2) + "\n")
            print("puerta_no_admitida", flush=True)
            return
        _wait_http(JAEGER + "/")
        start_us = int(time.time() * 1_000_000)
        ventana = _ventana(1, 30)
        time.sleep(3)
        traces, truncated = _traces(start_us)
        grafo = grafo_java(edges_from_jaeger(traces), [])
        calls = {row["target"]: row["calls"] for row in grafo["aristas"]}
        payload = {
            "admitidos": sum(1 for item in ventana if item["admitido"]),
            "truncado": truncated,
            "censo": censo_completo(grafo["aristas"], 30),
            "llamadas": calls,
            "orders_user": calls.get("user"),
            "esperado_user": 30,
        }
        OUT.write_text(json.dumps(payload, indent=2) + "\n")
        print(json.dumps(payload), flush=True)
    finally:
        for proc in forwards:
            proc.terminate()


if __name__ == "__main__":
    main()
