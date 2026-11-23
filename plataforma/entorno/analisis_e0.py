"""E0: análisis de las partes A a E sobre los registros capturados (protocoloE0.md, inscrito; documentacion/solucion/e0.md).

    python3 plataforma/entorno/analisis_e0.py                 # escribe documentacion/solucion/e0Resultados.json
    python3 plataforma/entorno/analisis_e0.py --check         # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_e0.py --versionar DIR # copia los registros de DIR a documentacion/solucion

Lee los registros versionados (`e0Registro*.json.gz`, con los nombres de procesos ajenos anonimizados) y sus
muestras de 1 Hz (`e0Muestras*.jsonl.gz`), y calcula:

- A: cada peldaño de la escalera, si pasa con la regla de emisión y con la anterior, C, L40 y L75;
- B: CPU de la copia y de cada nodo y potencia RAPL `package` en cada reposo, media y desviación típica;
- C: diferencias nulas por bloque (B/A − 1, con A y B la media de sus dos ventanas) de cada métrica, por
  nivel y juntas, la desviación típica y el efecto mínimo detectable con 8 y 12 bloques; la frecuencia de
  referencia, el umbral de fallos mayores, la temperatura y la regla de intercambio de las campañas 2 y 3
  calculada de forma descriptiva;
- E: las dos versiones de las reglas de reposo, drenaje y generador (`reglas_e0.evaluar`) en A, C y la
  prueba provocada, y la decisión inscrita;
- D: el efecto de R2 nativo en el CPU del par y del espacio de nombres por pedido, en lazo cerrado (D.1) y
  abierto (D.2), frente al −19,1 % de la campaña 3.

Determinista: los mismos registros dan los mismos bytes.
"""

import argparse
import gzip
import json
import math
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_campana3 as a3
from entorno import campana as c
from entorno import campana2 as c2
from entorno import reglas_e0 as r

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "e0Resultados.json"
# nombre en material-local/campanas/e0 -> sufijo versionado
REGISTROS = {
    "e0-capacidad": "Capacidad",
    "e0-capacidad-fina": "CapacidadFina",
    "e0": "ReposoBloques",
    "e0-cola": "Cola",
    "e0-campana3": "Campana3",
    "e0-replica-c3": "Replica",
}
CAMPANA3_EFECTO_PAR = -0.191
Z_POTENCIA = 1.959964 + 0.841621  # bilateral al 5 % y potencia del 80 %


def _r(x, n=6):
    if x is None:
        return None
    if isinstance(x, float):
        return round(x, n)
    return x


def leer(ruta):
    ruta = Path(ruta)
    datos = gzip.decompress(ruta.read_bytes()) if ruta.suffix == ".gz" else ruta.read_bytes()
    return json.loads(datos)


def anonimizar(texto):
    """Los nombres de procesos ajenos del anfitrión (precondiciones) no son datos del experimento."""
    texto = re.sub(r'"comm": ?"[^"]*"', lambda m: m.group(0).split(":")[0] + ': "ajeno"', texto)
    # El mensaje de la precondición de procesos ajenos también los nombra: «por encima del límite: nombre(pid) 0.72».
    return re.sub(r"(por encima del l(?:í|\\u00ed)mite: )([^\"]*)", lambda m: m.group(1) + re.sub(r"[^\s,;()]+\((\d+)\)", r"ajeno(\1)", m.group(2)), texto)


def versionar(origen, destino=SOLUCION):
    """Copia los registros de `origen` (material-local/campanas/e0) a `destino`, anonimizados y comprimidos."""
    salida = {}
    for nombre, sufijo in REGISTROS.items():
        texto = (Path(origen) / f"{nombre}.json").read_text()
        reg = gzip.compress(anonimizar(texto).encode(), compresslevel=9, mtime=0)
        (Path(destino) / f"e0Registro{sufijo}.json.gz").write_bytes(reg)
        muestras = (Path(origen) / f"{nombre}Muestras.jsonl.gz").read_bytes()
        (Path(destino) / f"e0Muestras{sufijo}.jsonl.gz").write_bytes(muestras)
        salida[nombre] = {"registro": len(reg), "muestras": len(muestras)}
    return salida


def ventanas(registro):
    return [(sid, p["attempts"][-1]) for sid, p in registro["steps"].items() if isinstance(p, dict) and p.get("type") == "window"]


def _media_dt(valores):
    valores = [v for v in valores if v is not None]
    if not valores:
        return None, None
    return statistics.fmean(valores), (statistics.stdev(valores) if len(valores) > 1 else None)


# A ------------------------------------------------------------------------------------------------

def parte_a(capacidad, fina):
    filas = [f for _, f in ventanas(capacidad)] + [f for _, f in ventanas(fina)]
    peldanos = []
    for f in sorted(filas, key=lambda x: x["rate"]):
        g, j, h = f.get("generator") or {}, f.get("journeys") or {}, f.get("host") or {}
        pedidos = j.get("orders_in_window") or 0
        cpu = f["counters"]["cpu"][f["namespace"]]["_total"]["cpu_s"]
        peldanos.append({
            "tasa": f["rate"], "valida": f.get("valid"), "pasa_emision": c.pasa_capacidad(f, regla="emision"),
            "pasa_razon": c.pasa_capacidad(f, regla="razon"), "pedidos": pedidos, "tasa_lograda": _r(g.get("rate_achieved_per_s")),
            "retraso_p99_s": _r(g.get("start_delay_p99_s")), "abortado": g.get("aborted"),
            "latencia_p95_s": _r(j.get("journey_latency_p95_s")), "errores": j.get("errors_total"),
            "cpu_ns_ms_por_pedido": _r(cpu / pedidos * 1000) if pedidos else None,
            "frecuencia_khz": _r(h.get("freq_mean_khz")), "temperatura_max_c": h.get("pkg_temp_max_c"), "no_turbo": h.get("no_turbo"),
        })
    capacidad_c = c.capacidad_escalera(filas, regla="emision")
    pasan = [f for f in filas if c.pasa_capacidad(f, regla="emision")]
    return {
        "peldanos": peldanos,
        "C_emision": capacidad_c,
        "C_razon": c.capacidad_escalera(filas, regla="razon"),
        "L40": round(0.40 * capacidad_c * 2) / 2,
        "L75": round(0.75 * capacidad_c * 2) / 2,
        "frecuencia_referencia_a_khz": round(statistics.median(f["host"]["freq_mean_khz"] for f in pasan)),
        "parada_automatica": False,
    }


# B ------------------------------------------------------------------------------------------------

def parte_b(registro):
    reposos = [(sid, p) for sid, p in registro["steps"].items() if isinstance(p, dict) and p.get("type") == "idle"]
    filas = []
    for sid, p in reposos:
        dur = p["counters"]["duration_s"]
        filas.append({
            "id": sid, "segundos": _r(dur, 1), "nucleos_copia": _r(p["cores_por_copia"].get("ss-x")),
            "nucleos_nodo": {n: _r(v / dur) for n, v in sorted(p["counters"]["nodes_cpu_s"].items())},
            "package_w": _r(p["package_w"]), "core_w": _r(p["counters"]["rapl_j"].get("core", 0) / dur),
            "temperatura_max_c": p["host"].get("pkg_temp_max_c"), "razones_memoria": p.get("memory_reasons"),
            "pswp_paginas": (p["host"].get("pswpin_delta") or 0) + (p["host"].get("pswpout_delta") or 0),
        })
    copia_m, copia_dt = _media_dt([f["nucleos_copia"] for f in filas])
    w_m, w_dt = _media_dt([f["package_w"] for f in filas])
    return {
        "reposos": filas,
        "nucleos_copia": {"media": _r(copia_m), "dt": _r(copia_dt)},
        "package_w": {"media": _r(w_m), "dt": _r(w_dt)},
        "costo_por_hora": {"cpu_copia_s": _r(copia_m * 3600, 1), "energia_package_kj": _r(w_m * 3.6, 2)},
    }


# C ------------------------------------------------------------------------------------------------

def metricas_c(f):
    m = a3.window_metrics(f)
    pp = ((f.get("perf") or {}).get("por_pedido") or {}).get("_total") or {}
    j = f.get("journeys") or {}
    return {
        "cpu_namespace": m["cpu_namespace"], "cpu_pair": m["cpu_pair"], "cpu_front_end": m.get("cpu_front_end"),
        "rapl_package": m["rapl_package"], "instrucciones": pp.get("instructions"), "ciclos": pp.get("cycles"),
        "latencia_p50_s": j.get("journey_latency_p50_s"), "latencia_p95_s": j.get("journey_latency_p95_s"),
    }


def bloques(filas):
    out = {}
    for f in filas:
        if f.get("block") is None:
            continue
        out.setdefault((f["level"], f["block"]), []).append(f)
    return out


def parte_c(registro, idle_ref):
    filas = [f for _, f in ventanas(registro)]
    validas = [f for f in filas if f.get("valid")]
    nombres = list(metricas_c(validas[0]))
    difs = {m: {} for m in nombres}
    for (nivel, bloque), grupo in sorted(bloques(filas).items()):
        v = [f for f in grupo if f.get("valid")]
        a = [metricas_c(f) for f in v if f["arm"] == "A"]
        b = [metricas_c(f) for f in v if f["arm"] == "B"]
        if len(a) != 2 or len(b) != 2:
            continue
        for m in nombres:
            ma, mb = statistics.fmean(x[m] for x in a), statistics.fmean(x[m] for x in b)
            difs[m].setdefault(nivel, []).append({"bloque": bloque, "a": _r(ma, 9), "b": _r(mb, 9), "relativa": _r(mb / ma - 1)})
    resumen = {}
    for m, por_nivel in difs.items():
        todas = [d["relativa"] for ds in por_nivel.values() for d in ds]
        media, dt = _media_dt(todas)
        resumen[m] = {
            "por_nivel": por_nivel, "media": _r(media), "dt": _r(dt), "n_bloques": len(todas),
            "efecto_minimo_detectable": {str(n): _r(Z_POTENCIA * dt / math.sqrt(n)) for n in (8, 12)} if dt else None,
        }
    frecuencias = [f["host"]["freq_mean_khz"] for f in validas]
    majfault = [((f.get("memory") or {}).get("descriptivos") or {}).get("pgmajfault_ns") or 0 for f in validas]
    permitido = c2.swap_allowance(idle_ref)
    swap = [(f["host"].get("pswpin_delta") or 0) + (f["host"].get("pswpout_delta") or 0) for f in filas]
    return {
        "ventanas": len(filas), "validas": len(validas),
        "invalidas_por_regla": dict(sorted(_contar_razones(filas).items())),
        "bloques_completos": sum(1 for g in bloques(filas).values() if sum(1 for f in g if f.get("valid")) == 4),
        "diferencias_nulas": resumen,
        "frecuencia_referencia_khz": round(statistics.median(frecuencias)),
        "frecuencia_rango_relativo": [_r(min(frecuencias) / statistics.median(frecuencias) - 1), _r(max(frecuencias) / statistics.median(frecuencias) - 1)],
        "umbral_fallos_mayores": max(10, 3 * max(majfault)),
        "pgmajfault_max": max(majfault),
        "temperatura_max_c": max(f["host"]["pkg_temp_max_c"] for f in filas),
        "razon_programado_min": min(f["perf"]["razon_programado_min"] for f in filas),
        "regla_intercambio_c2_c3": {"permitido_paginas": permitido, "invalidaria": sum(1 for x in swap if x > permitido), "maximo_paginas": max(swap)},
    }


def _contar_razones(filas):
    out = {}
    for f in filas:
        for razon in f.get("reasons") or []:
            clave = razon.split(":")[0]
            out[clave] = out.get(clave, 0) + 1
    return out


def idle_referencia(registro):
    pasos = [p for p in registro["steps"].values() if isinstance(p, dict) and p.get("type") == "idle"]
    return {"seconds": sum(p["counters"]["duration_s"] for p in pasos),
            "swap_pages": sum((p["host"].get("pswpin_delta") or 0) + (p["host"].get("pswpout_delta") or 0) for p in pasos)}


# D ------------------------------------------------------------------------------------------------

def efecto(filas, solo_validas):
    usadas = [f for f in filas if f.get("valid") or not solo_validas]
    out = {}
    for m in ("cpu_pair", "cpu_namespace"):
        a = [a3.window_metrics(f)[m] for f in usadas if (f.get("arm") or f.get("copy")) == "A"]
        b = [a3.window_metrics(f)[m] for f in usadas if (f.get("arm") or f.get("copy")) == "B"]
        out[m] = {"a_ms": _r(statistics.fmean(a) * 1000), "b_ms": _r(statistics.fmean(b) * 1000), "relativo": _r(statistics.fmean(b) / statistics.fmean(a) - 1),
                  "ventanas_a": len(a), "ventanas_b": len(b)}
    return out


def parte_d(campana3, replica):
    d1 = [f for _, f in ventanas(campana3)]
    intentos = {sid: len(p["attempts"]) for sid, p in campana3["steps"].items() if isinstance(p, dict) and p.get("type") == "window"}
    equivalencia = {sid: p.get("ok") for sid, p in campana3["steps"].items() if isinstance(p, dict) and p.get("type") == "equivalence"}
    d2 = [f for _, f in ventanas(replica)]
    e1 = efecto(d1, True)
    return {
        "d1": {"ventanas_validas": sum(1 for f in d1 if f.get("valid")), "intentos": intentos, "equivalencia": equivalencia,
               "repetidas_por": sorted({x for p in campana3["steps"].values() if isinstance(p, dict) and p.get("type") == "window"
                                        for a in p["attempts"][:-1] for x in a.get("reasons") or []}),
               "efecto": e1, "dentro_de_revision": -0.25 <= e1["cpu_pair"]["relativo"] <= -0.13},
        "d2": {"ventanas_validas": sum(1 for f in d2 if f.get("valid")), "invalidas": {f.get("step_id") or i: f["reasons"] for i, f in enumerate(d2) if not f.get("valid")},
               "frecuencia_relativa_a_la_referencia_a": [_r(f["host"]["freq_mean_khz"] / replica["meta"]["freq_ref_khz"] - 1) for f in d2],
               "efecto_todas": efecto(d2, False), "efecto_validas": efecto(d2, True)},
        "campana3_efecto_par": CAMPANA3_EFECTO_PAR,
    }


# E ------------------------------------------------------------------------------------------------

def parte_e(regs, muestras):
    ref = r.referencia(regs["e0"])
    salida = {"ref_nucleos": _r(ref), "T_nucleos": _r(r.umbral(ref))}
    for nombre in ("e0-capacidad", "e0-capacidad-fina", "e0", "e0-cola"):
        ev = r.evaluar(regs[nombre], muestras[nombre], ref)
        salida[nombre] = {"invalidas_por_fase": ev["invalidas_por_fase"], "aborto_vieja": ev.get("aborto_vieja"),
                          "aborto_propuesta": ev.get("aborto_propuesta"),
                          "ventanas": [{k: v[k] for k in ("id", "reposo_vieja", "reposo_propuesta", "drenaje_vieja", "drenaje_propuesta")} for v in ev["ventanas"]]}
    c_inv = salida["e0"]["invalidas_por_fase"]["bloques"]
    cola = salida["e0-cola"]["invalidas_por_fase"]["cola_atascada"]
    n = c_inv["ventanas"]
    propuesta_ok = (c_inv["reposo_propuesta"] + c_inv["drenaje_propuesta"]) <= 0.05 * n and cola["drenaje_propuesta"] == 1
    salida["decision"] = {
        "regla": "propuesta" if propuesta_ok else "vigente con 60 s de reposo",
        "invalidas_c_propuesta": c_inv["reposo_propuesta"] + c_inv["drenaje_propuesta"], "ventanas_c": n,
        "detecta_cola_propuesta": cola["drenaje_propuesta"] == 1, "detecta_cola_vigente": cola["drenaje_vieja"] == 1,
        "reposo_previo_s": 30 if (n - c_inv["reposo_propuesta"]) >= 0.95 * n else 60,
        "constantes": {"ref_nucleos": _r(ref, 4), "margen_nucleos": r.MARGEN_T, "suelo_nucleos": r.SUELO_T,
                       "tope_segundo_nucleos": r.TOPE_SEGUNDO, "media_reposo_s": r.REPOSO_MEDIA_S, "media_drenaje_s": r.DRENAJE_MEDIA_S,
                       "memoria_max_mib": {"rabbitmq": r.RABBIT_MEMORIA_MAX // 2**20}},
    }
    return salida


def analizar(directorio=SOLUCION):
    directorio = Path(directorio)
    regs = {n: leer(directorio / f"e0Registro{s}.json.gz") for n, s in REGISTROS.items()}
    muestras = {n: r.leer_muestras(directorio / f"e0Muestras{s}.jsonl.gz") for n, s in REGISTROS.items()}
    return {
        "esquema": "e0/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloE0.md",
        "A": parte_a(regs["e0-capacidad"], regs["e0-capacidad-fina"]),
        "B": parte_b(regs["e0"]),
        "C": parte_c(regs["e0"], idle_referencia(regs["e0"])),
        "D": parte_d(regs["e0-campana3"], regs["e0-replica-c3"]),
        "E": parte_e(regs, muestras),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--registros", default=str(SOLUCION))
    parser.add_argument("--salida", default=str(RESULTADOS))
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar), indent=1))
    texto = json.dumps(analizar(args.registros), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = Path(args.salida).read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    Path(args.salida).write_text(texto)
    print(args.salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
