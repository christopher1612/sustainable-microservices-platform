"""Generador determinista de carga abierta para el espécimen de V1 (`especimen.py`).

    python3 plataforma/refactor/v1/viaje_v1.py --base http://IP:PUERTO --tasa 5 --duracion 120 \
        --semilla 1 [--inicio EPOCA] [--proceso uniforme] [--cpus 5,11] [--registro viajes.jsonl.gz] \
        [--resumen resumen.json] [--ventana 0 120] [--ruta /v1/viaje]

Misma interfaz y mismas claves de resumen que `generador_abierto.py`, de modo que el arnés
(`campana.py`) lo lanza en las ventanas medidas con solo nombrarlo en el plan (`"generador"`), y la
misma función de llegadas (`generador_abierto.programa`). El viaje es una sola petición,
`GET /v1/viaje?i=N` a `v1-entrada`, donde N es el índice de la llegada en el programa: el espécimen
decide con N la rama y la clave de cada transacción (`especimen.llamadas_de`), así que el calendario
de llamadas de cada celda queda fijado por la tasa, la duración y la semilla. El viaje se admite si
responde 200. `--cuentas` y `--claves` se aceptan y no se usan (el espécimen no tiene cuentas ni
catálogo).
"""

import argparse
import hashlib
import http.client
import json
import os
import queue
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "plataforma"))
from entorno import generador_abierto as ga  # noqa: E402

RUTA = "/v1/viaje"
TRABAJADORES = 16


def viaje(host, puerto, i, ruta=RUTA, reloj=time.monotonic, conexion=http.client.HTTPConnection):
    """Una petición GET ruta?i=N; {estado, t0, dur, bytes, error}."""
    t0 = reloj()
    try:
        conn = conexion(host, puerto, timeout=ga.TIEMPO_ESPERA_S)
        conn.request("GET", f"{ruta}?i={i}")
        r = conn.getresponse()
        datos = r.read()
        conn.close()
        return {"estado": r.status, "t0": t0, "dur": reloj() - t0, "bytes": len(datos), "error": None}
    except (OSError, http.client.HTTPException) as exc:
        return {"estado": None, "t0": t0, "dur": reloj() - t0, "bytes": 0, "error": repr(exc)[:200]}


def resumen_ventana(registros, t_abre, t_cierra, tasa):
    """Las claves de `generador_abierto.resumen_ventana`; el viaje correcto es un 200."""
    out = ga.resumen_ventana(registros, t_abre, t_cierra, tasa)
    out["orders_201_total"] = sum(1 for r in registros if r.get("admitido"))
    out["orders_ok_total"] = out["orders_201_total"]
    out["order_status_ok"] = 200
    return out


class Generador:
    """Despacha el programa con un hilo y lo ejecuta con un grupo de trabajadores (interfaz de `generador_abierto`)."""

    def __init__(self, base, tasa, duracion_s, semilla, inicio=None, proceso="poisson", retraso_max_s=ga.RETRASO_MAX_S,
                 claves=None, ruta=RUTA, trabajadores=TRABAJADORES, viaje_fn=None):
        partes = urlsplit(base)
        self.host, self.puerto = partes.hostname, partes.port or 80
        self.tasa, self.duracion_s, self.semilla, self.proceso = tasa, duracion_s, semilla, proceso
        self.instantes = ga.programa(tasa, duracion_s, semilla, proceso)
        self.retraso_max_s = retraso_max_s
        self.desfase = time.time() - time.monotonic()
        self.inicio = inicio if inicio is not None else time.time() + 1.0
        self.ruta = ruta
        self.trabajadores = trabajadores
        self.viaje_fn = viaje_fn or viaje
        self.cola = queue.Queue()
        self.registros = []
        self.cerrojo = threading.Lock()
        self.aborto = None
        self.parar = threading.Event()
        # Interfaz de los censos (`frontend_trazas.censo`): sin cuentas ni artículo.
        self.cuentas = []
        self.item = None
        self.resumen_claves = {"spec": {"indice": "i = llegada en el programa"}, "ruta": ruta, "llegadas": len(self.instantes),
                               "huella_programa": ga.huella_programa(self.instantes)}

    def _epoca(self, mono):
        return mono + self.desfase

    def _despachar(self):
        base = self.inicio - self.desfase
        for i, s in enumerate(self.instantes):
            objetivo = base + s
            while not self.parar.is_set():
                falta = objetivo - time.monotonic()
                if falta <= 0:
                    break
                time.sleep(min(falta, 0.05) if falta > 0.002 else 0)
            if self.parar.is_set():
                break
            self.cola.put((i, objetivo))
        for _ in range(self.trabajadores):
            self.cola.put(None)

    def _trabajar(self):
        while True:
            tarea = self.cola.get()
            if tarea is None:
                return
            i, objetivo = tarea
            if self.parar.is_set():
                continue
            inicio = time.monotonic()
            retraso = inicio - objetivo
            if retraso > self.retraso_max_s and self.aborto is None:
                self.aborto = f"viaje {i} arrancó con {retraso:.3f} s de atraso (máximo {self.retraso_max_s} s)"
                self.parar.set()
            r = self.viaje_fn(self.host, self.puerto, i, self.ruta)
            fin = time.monotonic()
            ok = r["estado"] == 200
            fila = {"i": i, "t_prog": round(self._epoca(objetivo), 6), "t_ini": round(self._epoca(inicio), 6),
                    "t_fin": round(self._epoca(fin), 6), "retraso_s": round(retraso, 6), "latencia_s": round(fin - objetivo, 6),
                    "admitido": ok, "pedido_estado": r["estado"], "pedido_latencia_s": round(r["dur"], 6), "bytes": r["bytes"]}
            if not ok:
                fila["fallo"] = r.get("error") or r["estado"]
            with self.cerrojo:
                self.registros.append(fila)

    def ejecutar(self):
        hilos = [threading.Thread(target=self._trabajar, daemon=True) for _ in range(self.trabajadores)]
        for hilo in hilos:
            hilo.start()
        despachador = threading.Thread(target=self._despachar, daemon=True)
        despachador.start()
        despachador.join()
        for hilo in hilos:
            hilo.join(timeout=ga.TIEMPO_ESPERA_S * 10)
        with self.cerrojo:
            self.registros.sort(key=lambda r: r["i"])
            return list(self.registros)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", required=True)
    parser.add_argument("--tasa", type=float, required=True, help="viajes por segundo")
    parser.add_argument("--duracion", type=float, required=True, help="segundos de llegadas")
    parser.add_argument("--semilla", type=int, required=True)
    parser.add_argument("--inicio", type=float, help="época del instante 0 del programa")
    parser.add_argument("--proceso", choices=("poisson", "uniforme"), default="poisson")
    parser.add_argument("--cuentas", type=int, help="se acepta por la interfaz común; no se usa")
    parser.add_argument("--claves", help="se acepta por la interfaz común; no se usa")
    parser.add_argument("--cpus", help="lista de CPU, p. ej. 5,11: el proceso se confina a ellas")
    parser.add_argument("--retraso-max", type=float, default=ga.RETRASO_MAX_S)
    parser.add_argument("--ventana", type=float, nargs=2, metavar=("DESDE", "DURACION"))
    parser.add_argument("--registro")
    parser.add_argument("--resumen")
    parser.add_argument("--ruta", default=RUTA)
    args = parser.parse_args(argv)
    if args.cpus:
        os.sched_setaffinity(0, {int(c) for c in args.cpus.split(",")})
    gen = Generador(args.base, args.tasa, args.duracion, args.semilla, args.inicio, args.proceso, args.retraso_max, ruta=args.ruta)
    cpu0, t0 = time.process_time(), time.time()
    registros = gen.ejecutar()
    cpu1, t1 = time.process_time(), time.time()
    desde, largo = args.ventana or (0.0, args.duracion)
    resumen = resumen_ventana(registros, gen.inicio + desde, gen.inicio + desde + largo, args.tasa)
    resumen.update({"emitter": "python", "system": "especimen-v1", "journey": [f"GET {args.ruta}?i=N"], "seed": args.semilla,
                    "process": args.proceso, "arrivals": len(gen.instantes), "schedule_sha256": ga.huella_programa(gen.instantes),
                    "start_epoch": gen.inicio, "window_s": [desde, largo], "accounts": 0, "cpus": sorted(os.sched_getaffinity(0)),
                    "generator_cpu_s": round(cpu1 - cpu0, 3), "generator_wall_s": round(t1 - t0, 3), "aborted": gen.aborto,
                    "keys": gen.resumen_claves})
    if args.registro:
        ga.escribir_registro(args.registro, registros)
        resumen["log_sha256"] = hashlib.sha256(Path(args.registro).read_bytes()).hexdigest()
    texto = json.dumps(resumen, indent=1)
    if args.resumen:
        Path(args.resumen).write_text(texto + "\n")
    print(texto, flush=True)
    return ga.CODIGO_ABORTO if gen.aborto else 0


if __name__ == "__main__":
    raise SystemExit(main())
