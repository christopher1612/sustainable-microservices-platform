"""E0, parte E: las dos versiones de las reglas de reposo y de drenaje sobre un registro ya capturado.

    python3 plataforma/entorno/reglas_e0.py --registro material-local/campanas/e0/e0.json \
        [--muestras …Muestras.jsonl.gz] [--ref-registro e0.json] [--salida reglas.json]

Reglas vigentes (`campana.razones_ventana`): reposo de RabbitMQ (`rabbit_idle_cores` ≥ 0,05 núcleos en
los 5 s previos a abrir) y drenaje (`drain.ok`).

Reglas propuestas (`protocoloE0.md`, parte E), con `ref` = media del CPU de la copia en los pasos de
reposo (`idle`, `cores_por_copia`) y T = máx(ref + 0,05; 0,13) núcleos:

- reposo: media del CPU de la copia en los últimos 25 s del reposo previo ≤ T, ninguna muestra de 1 s
  por encima de 0,25 núcleos, y `memory.current` de `rabbitmq` ≤ 300 MiB al abrir;
- drenaje: el primer segundo tras el cierre en que la media de los 10 s anteriores es ≤ T, ningún segundo
  de esos 10 pasa de 0,25 y la cola registrada en la historia del drenaje está vacía en esos 10 s;
  máximo 120 s.

Regla del generador (`documentacion/mejora/entorno/regla-generador.md`): desde la enmienda 1 del protocolo
de E0 decide la de emisión (`"regla_generador": "emision"` en los planes) y la anterior se sigue calculando e
informando; aquí se comparan las dos. La anterior («vieja») es `generator.sustained` sin `aborted` (razón
lograda/pedida ≥ 0,97 y retraso p99 ≤ 50 ms); la de emisión («propuesta»), `generator.regla_emision` (todas las llegadas programadas de la ventana emitidas, retraso p99
≤ 50 ms y razón completadas/programadas ≥ 0,97 sobre el mismo conjunto de llegadas). Si la fila no la trae
(registros anteriores), se recalcula desde el registro del generador (`generator_log`) reconstruyendo el
programa con la tasa, la semilla y el proceso. El criterio de aborto «dos ventanas seguidas» se evalúa con
las dos versiones (`aborto_vieja`, `aborto_propuesta`), y la capacidad C de la escalera de la parte A
(`campana.capacidad_escalera`: generador, sin errores y latencia p95 del viaje ≤ 1 s) con cada una
(`capacidad`).

El CPU de la copia por segundo sale de las muestras de 1 Hz del arnés (`extra[copia]`). Los instantes del
reposo se reconstruyen como en `campana.ventana`: el reposo termina 2 s antes del arranque del generador,
que es la apertura menos la rampa. La historia del drenaje guarda solo sus últimas entradas: si no cubre los
10 s, esos segundos no pueden dar el drenaje por alcanzado (no consta que la cola estuviera vacía) y, si
la regla no se cumple en ningún segundo con la cola registrada, se marca `cola_parcial`.
"""

import argparse
import gzip
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

RABBIT_VIEJA = 0.05
TOPE_SEGUNDO = 0.25
SUELO_T = 0.13
MARGEN_T = 0.05
REPOSO_MEDIA_S = 25
DRENAJE_MEDIA_S = 10
DRENAJE_MAX_S = 120
RABBIT_MEMORIA_MAX = 300 * 2**20


def epoca(texto):
    return datetime.fromisoformat(texto.replace("Z", "+00:00")).replace(tzinfo=timezone.utc).timestamp()


def leer_muestras(ruta):
    out = []
    with gzip.open(ruta, "rt") as f:
        for linea in f:
            if linea.strip():
                out.append(json.loads(linea))
    return out


def serie_copia(muestras, copia):
    """[(t, núcleos)] de la copia, ordenada."""
    return sorted((m["t"], m["extra"][copia]) for m in muestras if isinstance(m.get("extra"), dict) and m["extra"].get(copia) is not None)


def tramo(serie, t0, t1):
    return [v for t, v in serie if t0 <= t <= t1]


def referencia(registro):
    """Media de `cores_por_copia` de los pasos de reposo; None si no hay."""
    valores = []
    for paso in registro["steps"].values():
        if isinstance(paso, dict) and paso.get("type") == "idle":
            valores += list((paso.get("cores_por_copia") or {}).values())
    return statistics.fmean(valores) if valores else None


def umbral(ref):
    return max((ref or 0) + MARGEN_T, SUELO_T)


def memoria_rabbit(fila):
    for pod in ((fila.get("lecturas") or {}).get("pods") or {}).values():
        if pod.get("servicio") == "rabbitmq":
            return ((pod.get("memoria") or {}).get("inicio") or {}).get("current")
    return None


def reposo_propuesto(fila, serie, t, parametros):
    abre = epoca(fila["utc_open"])
    fin = abre - parametros["rampa_s"] - 2.0
    valores = tramo(serie, fin - REPOSO_MEDIA_S, fin)
    memoria = memoria_rabbit(fila)
    razones = []
    if not valores:
        razones.append("sin muestras del reposo")
    else:
        media = statistics.fmean(valores)
        if media > t:
            razones.append(f"media {media:.3f} > T {t:.3f}")
        if max(valores) > TOPE_SEGUNDO:
            razones.append(f"muestra {max(valores):.3f} > {TOPE_SEGUNDO}")
    if memoria is not None and memoria > RABBIT_MEMORIA_MAX:
        razones.append(f"rabbitmq {memoria / 2**20:.0f} MiB > 300")
    return {"ok": not razones, "razones": razones, "media": round(statistics.fmean(valores), 4) if valores else None,
            "maximo": round(max(valores), 4) if valores else None, "n": len(valores),
            "rabbit_mib": round(memoria / 2**20, 1) if memoria is not None else None}


def cola_en(historia, desde, hasta):
    """Mensajes registrados en la historia del drenaje entre `desde` y `hasta` s tras el cierre."""
    return [m for s, _, m in historia if desde <= s <= hasta]


def drenaje_propuesto(fila, serie, t):
    cierre = epoca(fila["utc_close"])
    drenaje = fila.get("drain") or {}
    historia = [tuple(h) for h in drenaje.get("historia_completa") or drenaje.get("history") or []]
    por_segundo = [(tt - cierre, v) for tt, v in serie if cierre < tt <= cierre + DRENAJE_MAX_S]
    sin_cola = False
    for i in range(len(por_segundo)):
        s = por_segundo[i][0]
        if s < DRENAJE_MEDIA_S:
            continue
        ventana = [v for ss, v in por_segundo if s - DRENAJE_MEDIA_S < ss <= s]
        if len(ventana) < DRENAJE_MEDIA_S - 1:
            continue
        cola = cola_en(historia, s - DRENAJE_MEDIA_S, s)
        if len(cola) < DRENAJE_MEDIA_S - 1:
            # La historia del drenaje guarda solo sus últimas entradas: sin la cola de esos segundos no se
            # puede afirmar que estuvo vacía, y la regla no da el drenaje por alcanzado en ellos.
            sin_cola = True
            continue
        if any(m is None or m > 0 for m in cola):
            continue
        if statistics.fmean(ventana) <= t and max(ventana) <= TOPE_SEGUNDO:
            return {"ok": True, "drenaje_s": round(s, 1), "cola_parcial": False}
    return {"ok": False, "drenaje_s": None, "cola_parcial": sin_cola}


def generador_vieja(fila):
    gen = fila.get("generator") or {}
    return {"ok": not gen.get("aborted") and bool(gen.get("sustained")), "razon": gen.get("rate_ratio"), "retraso_p99_s": gen.get("start_delay_p99_s")}


def generador_propuesta(fila, parametros):
    """`generator.regla_emision` de la fila o, si no está, recalculada desde el registro del generador; None sin datos."""
    gen = fila.get("generator") or {}
    if fila.get("idle_level"):
        return {"ok": True, "sin_carga": True}
    if isinstance(gen.get("regla_emision"), dict):
        return dict(gen["regla_emision"], origen="fila")
    ruta = fila.get("generator_log")
    if not ruta or not Path(ruta).is_file() or not fila.get("rate") or gen.get("seed") is None:
        return None
    if __package__ and "." in __package__:
        from . import generador_abierto as ga
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from entorno import generador_abierto as ga

    registros = ga.leer_registro(ruta)
    if not registros:
        return None
    rampa, medida = parametros["rampa_s"], parametros.get("medida_s", 180)
    instantes = ga.programa(fila["rate"], rampa + medida, gen["seed"], gen.get("process") or "poisson")
    primera = registros[0]
    if primera.get("i") is None or primera["i"] >= len(instantes):
        return None
    inicio = primera["t_prog"] - instantes[primera["i"]]
    return dict(ga.regla_emision(registros, inicio + rampa, inicio + rampa + medida, fila["rate"], instantes, inicio), origen="registro_generador")


def aborto_generador(filas, regla, seguidas=2):
    """Id de la ventana en que el criterio «el generador falla en `seguidas` ventanas seguidas» abortaría, o None."""
    racha = 0
    for f in filas:
        if f["fase"] != "bloques":
            continue
        resultado = f[regla]
        racha = racha + 1 if (resultado is not None and not resultado["ok"]) else 0
        if racha >= seguidas:
            return f["id"]
    return None


def capacidad(pares):
    """C de la escalera con cada regla del generador; `pares`: (fila, evaluación) de la fase de capacidad."""
    if __package__ and "." in __package__:
        from . import campana
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from entorno import campana
    filas = []
    for fila, f in pares:
        gen = dict(fila.get("generator") or {})
        propuesta = f["generador_propuesta"]
        if propuesta is not None and not propuesta.get("sin_carga"):
            gen["regla_emision"] = {k: v for k, v in propuesta.items() if k != "origen"}
        filas.append(dict(fila, generator=gen))
    if not filas:
        return None
    return {"vieja": campana.capacidad_escalera(filas, "razon"), "propuesta": campana.capacidad_escalera(filas, "emision")}


def evaluar(registro, muestras, ref=None):
    """Filas por ventana con las dos versiones de cada regla y el resumen por fase."""
    parametros = dict({"reposo_s": 30, "rampa_s": 30, "medida_s": 180}, **((registro["meta"].get("params") or {}).get("ventana") or {}))
    ref = referencia(registro) if ref is None else ref
    t = umbral(ref)
    filas, escalera = [], []
    for sid, paso in registro["steps"].items():
        if not isinstance(paso, dict) or paso.get("type") != "window":
            continue
        fila = paso["attempts"][-1]
        serie = serie_copia(muestras, fila["namespace"])
        rabbit = fila.get("rabbit_idle_cores")
        filas.append({
            "id": sid,
            "nivel": fila.get("level"),
            "fase": "capacidad" if fila.get("label") == "capacidad" else ("bloques" if fila.get("block") is not None else fila.get("label")),
            "otras_razones": [r for r in fila.get("reasons") or [] if not r.startswith(("rabbitmq_reposo", "drenaje"))],
            "reposo_vieja": {"ok": rabbit is not None and rabbit < RABBIT_VIEJA, "rabbit_nucleos": rabbit},
            "reposo_propuesta": reposo_propuesto(fila, serie, t, parametros),
            "drenaje_vieja": {"ok": bool((fila.get("drain") or {}).get("ok")), "drenaje_s": (fila.get("drain") or {}).get("drain_s")},
            "drenaje_propuesta": drenaje_propuesto(fila, serie, t),
            "generador_vieja": generador_vieja(fila),
            "generador_propuesta": generador_propuesta(fila, parametros),
        })
        if filas[-1]["fase"] == "capacidad":
            escalera.append((fila, filas[-1]))
    resumen = {}
    for f in filas:
        r = resumen.setdefault(f["fase"], {"ventanas": 0, "reposo_vieja": 0, "reposo_propuesta": 0, "drenaje_vieja": 0, "drenaje_propuesta": 0,
                                           "generador_vieja": 0, "generador_propuesta": 0, "generador_propuesta_sin_datos": 0})
        r["ventanas"] += 1
        for regla in ("reposo_vieja", "reposo_propuesta", "drenaje_vieja", "drenaje_propuesta", "generador_vieja"):
            r[regla] += not f[regla]["ok"]
        if f["generador_propuesta"] is None:
            r["generador_propuesta_sin_datos"] += 1
        else:
            r["generador_propuesta"] += not f["generador_propuesta"]["ok"]
    return {"ref_nucleos": ref, "T_nucleos": t, "ventanas": filas, "invalidas_por_fase": resumen,
            "aborto_vieja": aborto_generador(filas, "generador_vieja"), "aborto_propuesta": aborto_generador(filas, "generador_propuesta"),
            "capacidad": capacidad(escalera)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--registro", required=True)
    parser.add_argument("--muestras")
    parser.add_argument("--ref-registro", help="registro con los pasos de reposo de la parte B, si no están en --registro")
    parser.add_argument("--salida")
    args = parser.parse_args(argv)
    registro = json.loads(Path(args.registro).read_text())
    muestras_ruta = args.muestras or str(Path(args.registro).with_suffix("")) + "Muestras.jsonl.gz"
    ref = referencia(json.loads(Path(args.ref_registro).read_text())) if args.ref_registro else None
    resultado = evaluar(registro, leer_muestras(muestras_ruta), ref)
    texto = json.dumps(resultado, indent=1, ensure_ascii=False)
    if args.salida:
        Path(args.salida).write_text(texto + "\n")
    print(json.dumps({"ref": resultado["ref_nucleos"], "T": resultado["T_nucleos"], "invalidas": resultado["invalidas_por_fase"],
                      "capacidad": resultado["capacidad"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
