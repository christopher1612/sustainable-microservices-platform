"""E0, parte E: prueba provocada de cola atascada (protocoloE0.md, parte E).

    python3 plataforma/entorno/cola_atascada.py --plan plataforma/entorno/campana/e0-cola.json --paso cola-L40 &
    python3 plataforma/entorno/campana.py capturar --plan plataforma/entorno/campana/e0-cola.json

Se lanza junto con la captura de la ventana. Espera el volcado de manifiestos de apertura de la ventana
(`<viajes>/<paso>-manifiestos-apertura.json.gz`, que el arnés escribe justo antes del reposo previo), estima el
cierre con los tiempos de `campana.ventana` (reposo, unos 4 s de lecturas previas, 2 s hasta el instante 0 del
generador, rampa y medida), escala `queue-master` a 0 réplicas `--antes` segundos antes del cierre y lo
devuelve a 1 al cierre. Deja en `<viajes>/<paso>-cola.json` los instantes reales de cada orden, para
contrastarlos con `utc_close` de la fila. Las colas de `shipping-task` se acumulan durante esos segundos y
`queue-master` tarda en volver a consumir (la JVM arranca en minutos): las dos reglas de drenaje deben
invalidar la ventana o esperar a que la cola se vacíe.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

LECTURAS_PREVIAS_S = 4.0
HASTA_INSTANTE_0_S = 2.0


def estimar_cierre(t_apertura, ventana):
    return t_apertura + ventana["reposo_s"] + LECTURAS_PREVIAS_S + HASTA_INSTANTE_0_S + ventana["rampa_s"] + ventana["medida_s"]


def _esperar(t):
    while time.time() < t:
        time.sleep(min(0.5, max(0.0, t - time.time())))


def escalar(ns, replicas):
    t = time.time()
    r = subprocess.run(["kubectl", "-n", ns, "scale", "deploy/queue-master", f"--replicas={replicas}"], capture_output=True, text=True, timeout=60)
    return {"t": round(t, 3), "replicas": replicas, "codigo": r.returncode, "salida": (r.stdout + r.stderr).strip()[-300:]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--paso", required=True)
    parser.add_argument("--ns", default="ss-x")
    parser.add_argument("--antes", type=float, default=60.0)
    parser.add_argument("--espera-max", type=float, default=3600.0)
    args = parser.parse_args(argv)
    plan = json.loads(Path(args.plan).read_text())
    ventana = dict({"reposo_s": 30, "rampa_s": 30, "medida_s": 180}, **(plan.get("ventana") or {}))
    viajes = Path(plan.get("registros") or str(Path(plan["out"]).with_suffix("")) + "-viajes")
    marca = viajes / f"{args.paso}-manifiestos-apertura.json.gz"
    limite = time.time() + args.espera_max
    while not marca.is_file():
        if time.time() > limite:
            print(f"no apareció {marca}", file=sys.stderr)
            return 1
        time.sleep(0.5)
    t_apertura = marca.stat().st_mtime
    cierre = estimar_cierre(t_apertura, ventana)
    _esperar(cierre - args.antes)
    abajo = escalar(args.ns, 0)
    _esperar(cierre)
    arriba = escalar(args.ns, 1)
    registro = {"paso": args.paso, "t_apertura_manifiesto": round(t_apertura, 3), "cierre_estimado": round(cierre, 3),
                "a_cero": abajo, "a_uno": arriba}
    (viajes / f"{args.paso}-cola.json").write_text(json.dumps(registro, indent=1) + "\n")
    print(json.dumps(registro))
    return 0 if abajo["codigo"] == 0 and arriba["codigo"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
