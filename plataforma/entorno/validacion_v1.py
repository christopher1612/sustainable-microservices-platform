"""Análisis de la validación V1 (07 §7.1) a partir del registro del arnés de un plan de V1.

    python3 plataforma/entorno/validacion_v1.py analizar --registro material-local/campanas/v1/v1.json \
        --sistema sock-shop --salida material-local/campanas/v1/analisis-ss [--celda ID ...] [--sin-perturbaciones]

Para cada celda de la verdad de referencia (`plataforma/refactor/v1/verdad.json`) del sistema:

1. recolecta su censo con `python3 -m plataforma recolectar arnes` (con su ventana de silencio y su ventana
   medida si las tiene, los volcados de manifiestos del censo atados a la ventana del censo y el archivo de
   declaraciones de la celda) y lo diagnostica con `python3 -m plataforma diagnosticar --json`; las celdas que
   reutilizan otra captura (`reutiliza`) se recolectan del censo de esa otra con sus propias declaraciones;
2. compara el estado de cada candidato inyectado con el esperado (un candidato ausente es `sin_candidato`) y
   comprueba los calificadores que la verdad fija (variante, clase temporal, `f_rep`, `M_t`, β, `h_inter`, `W`,
   guarda, `n_s`);
3. calcula las métricas de §7.1 para los predicados por operación, para `k/n` (detecta si la arista del
   alcance supera algún `k` de la rejilla {2, 4, 8} con llamadas) y para la regla ingenua (si la elige):
   acuerdo de estado (solo el motor), cobertura por regla y dosis, especificidad y disparos no inyectados;
4. compara el control con la referencia inscrita y el control metamórfico con el control (P1: los candidatos
   originales no cambian de estado; `k/n` y la regla ingenua se informan);
5. lista los disparos no inyectados para su adjudicación (`adjudicacion.csv`, con los campos de la rúbrica de
   §7.2 vacíos y, aparte, lo previsto por construcción);
6. aplica las perturbaciones fuera de línea a las capturas de control y de repetición entre activaciones
   (spans descartados en el 1, 5 y 10 % de las trazas, registros duplicados, orden permutado, muestreo de cola,
   propagación rota en un punto de llamada) y comprueba el estado que la especificación predice para cada una.

Salida: `DIR/v1.json` (todo) y `DIR/v1.md` (informe legible), `DIR/adjudicacion.csv` y, por celda,
`DIR/<celda>/obs/`, `informe.json` y la salida de las órdenes. No contacta el clúster.
"""

import argparse
import copy
import csv
import gzip
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "plataforma"))
VERDAD = RAIZ / "plataforma" / "refactor" / "v1" / "verdad.json"
EPS_CAL = Fraction(1, 20)
FRACCIONES_DESCARTE = (Fraction(1, 100), Fraction(5, 100), Fraction(10, 100))
SEMILLA = 20261115
CAMPOS_RUBRICA = ("adjudicador_1", "veredicto_1", "justificacion_1", "adjudicador_2", "veredicto_2", "justificacion_2", "resolucion")


# Recolección y diagnóstico -------------------------------------------------------------------------

def _ejecutar(cmd, destino, nombre):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=RAIZ)
    (destino / f"{nombre}.txt").write_text(" ".join(str(c) for c in cmd) + "\n\n" + r.stdout + r.stderr)
    return r


def orden_recolectar(registro, fila, paso_censo, declaraciones, salida):
    """La orden `plataforma recolectar arnes` de una celda (lista de argumentos)."""
    pasos = [p for p in (fila.get("silencio"), fila.get("ventana_medida")) if p]
    cmd = [sys.executable, "-m", "plataforma", "recolectar", "arnes", "--registro", str(registro), "--censo", fila["censo"]]
    cmd += [x for p in pasos for x in ("--paso", p)] + ["--incluir-invalidas"] if pasos else ["--solo-censo"]
    base = Path(registro).parent
    for momento in ("apertura", "cierre"):
        archivo = ((paso_censo.get("manifiestos_censo") or {}).get(momento) or {}).get("archivo")
        if archivo:
            cmd += ["--manifiestos", f"{fila['censo']}:{base / archivo}"]
    cmd += ["--declaraciones", str(RAIZ / declaraciones), "--salida", str(salida)]
    return cmd


def diagnosticar_observacion(obs, destino, nombre="diagnosticar"):
    """Informe JSON de una observación (o None si la orden falla, con su salida guardada)."""
    informe = destino / f"{nombre}.json"
    r = _ejecutar([sys.executable, "-m", "plataforma", "diagnosticar", "--json", "--salida", str(informe), str(obs / "observacion.json")],
                  destino, nombre)
    if r.returncode != 0 or not informe.is_file():
        return None
    return json.loads(informe.read_text())


def validez_censo(paso):
    """Razones por las que el censo de una celda no es válido (protocoloV1.md §5); lista vacía si lo es."""
    razones = []
    if paso.get("error"):
        razones.append(f"el censo no terminó: {paso['error']}")
    if paso.get("viajes") is not None and paso.get("pedidos_admitidos") is not None and paso.get("pedidos_admitidos") != paso.get("viajes"):
        razones.append(f"viajes no admitidos: {paso.get('viajes', 0) - (paso.get('pedidos_admitidos') or 0)}")
    if paso.get("truncado"):
        razones.append("consulta de Jaeger truncada")
    if paso.get("jaeger_estable") is False:
        razones.append("Jaeger se reinició durante el censo")
    for servicio, estado in sorted((paso.get("especimen") or {}).items()):
        cont = (estado or {}).get("contadores") or {}
        if estado is None:
            razones.append(f"{servicio}: sin estado del espécimen")
        elif cont.get("spans_descartados") or cont.get("lotes_fallidos") or cont.get("llamadas_fallidas"):
            razones.append(f"{servicio}: spans descartados, lotes fallidos o llamadas fallidas {cont}")
    return razones


def recolectar_celda(registro, datos_registro, fila, salida):
    """(informe, problema) de una celda: recolecta y diagnostica, o dice por qué no se pudo."""
    paso = (datos_registro.get("steps") or {}).get(fila["censo"])
    if not paso or not paso.get("final"):
        return None, f"censo {fila['censo']} no capturado en el registro"
    if paso.get("error"):
        return None, f"censo {fila['censo']} no válido: no terminó ({paso['error']})"
    destino = Path(salida) / f"{fila['celda']}"
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    r = _ejecutar(orden_recolectar(registro, fila, paso, fila["declaraciones"], destino / "obs"), destino, "recolectar")
    if r.returncode != 0:
        return None, f"recolectar terminó con {r.returncode}: {(r.stdout + r.stderr).strip().splitlines()[-1:]}"
    informe = diagnosticar_observacion(destino / "obs", destino, "informe")
    if informe is None:
        return None, "diagnosticar falló (véase informe.txt)"
    return informe, None


# Comparación con la verdad -------------------------------------------------------------------------

def arista_de(candidato_id):
    """(u, v) del alcance de un identificador de candidato («R2|op|u->v», «R1|u->v», «R3|u->v|ep»…)."""
    for parte in candidato_id.split("|")[1:]:
        if "->" in parte:
            u, v = parte.split("->", 1)
            return u, v
    return None


def detecciones_base(informe):
    """({(u, v): [k superados]} con llamadas, {(u, v)} que elige la regla ingenua)."""
    linea = informe.get("linea_base") or {}
    k_n = {(x["u"], x["v"]): list(x.get("k_superados") or []) for x in linea.get("k_n") or [] if x.get("magnitud") == "llamadas"}
    ingenua = {(x["u"], x["v"]) for x in ((linea.get("ingenua") or {}).get("elige") or [])}
    return k_n, ingenua


def _estadistico(resultado, *camino):
    valor = resultado
    for c in camino:
        if not isinstance(valor, dict) or c not in valor:
            return None
        valor = valor[c]
    return valor


def calificadores_observados(esperado, resultado):
    """{calificador: (esperado, observado, coincide)} de lo que la verdad fija para el candidato."""
    out = {}
    if resultado is None:
        return out
    cal = resultado.get("calificadores") or {}
    for nombre in ("variante",):
        if (esperado.get("calificadores") or {}).get(nombre):
            obs = cal.get(nombre)
            out[nombre] = (esperado["calificadores"][nombre], obs, obs == esperado["calificadores"][nombre])
    clase = (esperado.get("calificadores") or {}).get("clase_temporal")
    if clase:
        obs = (cal.get("clase_temporal") or {}).get("predominante")
        out["clase_temporal"] = (clase, obs, obs == clase if clase in ("secuencial", "paralela", "indeterminada", "mixta", "variable") else None)
    if esperado.get("f_rep") is not None:
        obs = (resultado.get("terminos") or [{}])[0].get("valor")
        out["f_rep"] = (esperado["f_rep"], obs, obs is not None and Fraction(obs) == Fraction(esperado["f_rep"]))
    if esperado.get("distribucion_M_t") is not None:
        obs = _estadistico(resultado, "estadisticos", "distribucion_M_t")
        out["distribucion_M_t"] = (esperado["distribucion_M_t"], obs, obs == esperado["distribucion_M_t"])
    if esperado.get("beta_esperado") is not None:
        obs = _estadistico(resultado, "estadisticos", "beta")
        out["beta"] = (esperado["beta_esperado"], obs, obs == esperado["beta_esperado"])
    if esperado.get("h_inter") is not None:
        obs = (resultado.get("terminos") or [{}])[0].get("valor")
        out["h_inter"] = (esperado["h_inter"], obs, obs is not None and Fraction(obs) == Fraction(esperado["h_inter"]))
    if esperado.get("W_minimo") is not None:
        obs = _estadistico(resultado, "estadisticos", "W")
        out["W"] = (f">= {esperado['W_minimo']}", obs, obs is not None and obs >= esperado["W_minimo"])
    if esperado.get("guarda"):
        obs = (resultado.get("guarda") or {}).get("id")
        out["guarda"] = (esperado["guarda"], obs, obs == esperado["guarda"])
    if esperado.get("n_s_esperado") is not None:
        obs = _estadistico(resultado, "estadisticos", "n_s")
        out["n_s"] = (esperado["n_s_esperado"], obs, obs == esperado["n_s_esperado"] if obs is not None else None)
    return out


def clase_por_duraciones(spans, u, v, eps):
    """Clase temporal predominante de 01 §1.3.2 recalculada de los spans cliente u → v (activación = padre directo).

    Sirve para la fila 2 con resolución gruesa: la clase esperada depende de cuánto se solapan las llamadas medidas.
    """
    por_activacion = defaultdict(list)
    for s in spans:
        if s["tipo"] == "client" and s["servicio"] == u and (s.get("destino") or {}).get("servicio") == v:
            por_activacion[s.get("padre")].append((s["inicio_us"], s["span"], s["inicio_us"] + s["duracion_us"]))
    clases = Counter()
    for llamadas in por_activacion.values():
        if len(llamadas) < 2:
            continue
        llamadas.sort()
        pares, fin = [], llamadas[0][2]
        for t0, _, t1 in llamadas[1:]:
            g = t0 - fin
            pares.append("secuencial" if g >= eps else "solapado" if g <= -eps else "indeciso")
            fin = max(fin, t1)
        if all(x == "secuencial" for x in pares):
            clases["secuencial"] += 1
        elif all(x == "solapado" for x in pares):
            clases["paralela"] += 1
        elif "secuencial" in pares and "solapado" in pares:
            clases["mixta"] += 1
        else:
            clases["indeterminada"] += 1
    total = sum(clases.values())
    predominante = next((c for c, n in clases.items() if total and Fraction(n, total) >= Fraction(9, 10)), "variable")
    return {"por_clase": dict(sorted(clases.items())), "predominante": predominante}


def comparar_celda(fila, informe, spans=None):
    """Filas por candidato inyectado: esperado, observado, acuerdo y detección de las tres líneas."""
    resultados = {r["id"]: r for r in informe["resultados"]}
    k_n, ingenua = detecciones_base(informe)
    filas = []
    for esp in fila["inyectados"]:
        r = resultados.get(esp["id"])
        observado = r["estado"] if r else "sin_candidato"
        if esp["estado"] == "sin_candidato" and r is None:
            # Ningún candidato con ese punto de acceso, de ninguna regla (la ruta de salud no forma llamada).
            ep = esp["id"].split("|")[-1]
            if any(x.split("|")[-1] == ep for x in resultados):
                observado = "candidato_con_esa_ruta"
        arista = arista_de(esp["id"])
        cal = calificadores_observados(esp, r)
        clase = (esp.get("calificadores") or {}).get("clase_temporal") or ""
        if clase.startswith("paralela si") and spans is not None and arista and r:
            eps = (r.get("calificadores") or {}).get("clase_temporal", {}).get("resolucion_us") or 1
            recalculada = clase_por_duraciones(spans, arista[0], arista[1], eps)
            obs = (r.get("calificadores") or {}).get("clase_temporal") or {}
            cal["clase_temporal"] = (f"{recalculada['predominante']} {recalculada['por_clase']} (recalculada de las duraciones)",
                                     f"{obs.get('predominante')} {obs.get('por_clase')}",
                                     recalculada["predominante"] == obs.get("predominante") and recalculada["por_clase"] == obs.get("por_clase"))
        filas.append({
            "celda": fila["celda"], "sistema": fila["sistema"], "fila": fila["fila"], "dosis": fila["dosis"], "candidato": esp["id"],
            "regla": esp["regla"], "esperado": esp["estado"], "observado": observado, "acuerdo": observado == esp["estado"],
            "motivo": (r or {}).get("requisitos_faltantes") or ((r or {}).get("guarda") or {}).get("id"),
            "motor_emite": observado == "emitida",
            "k_n": bool(arista and k_n.get(arista)), "k_superados": k_n.get(arista, []) if arista else [],
            "ingenua": bool(arista and arista in ingenua),
            "calificadores": {k: {"esperado": a, "observado": b, "coincide": c} for k, (a, b, c) in cal.items()},
        })
    return filas


def disparos_no_inyectados(fila, informe):
    """Emisiones del motor, aristas de k/n y elecciones de la regla ingenua fuera de lo inyectado."""
    inyectados = {x["id"] for x in fila["inyectados"]}
    aristas_iny = {arista_de(x) for x in inyectados} - {None}
    previstos = {x["id"]: x for x in fila.get("colaterales", [])}
    k_n, ingenua = detecciones_base(informe)
    motor = [{"candidato": r["id"], "regla": r["regla"], "calificadores": {k: v for k, v in (r.get("calificadores") or {}).items()
                                                                           if k in ("variante", "incluye_escritura")},
              "previsto": previstos.get(r["id"], {}).get("estado"), "nota_prevista": previstos.get(r["id"], {}).get("nota")}
             for r in informe["resultados"] if r["estado"] == "emitida" and r["id"] not in inyectados]
    kn = [{"arista": f"{u}->{v}", "k": ks} for (u, v), ks in sorted(k_n.items()) if ks and (u, v) not in aristas_iny]
    ing = [f"{u}->{v}" for (u, v) in sorted(ingenua) if (u, v) not in aristas_iny]
    return {"motor": motor, "k_n": kn, "ingenua": ing}


def comparar_estados(esperados, observados):
    """Coincidencias y diferencias entre dos mapas {candidato: estado}."""
    comunes = sorted(set(esperados) & set(observados))
    distintos = [{"candidato": c, "esperado": esperados[c], "observado": observados[c]} for c in comunes if esperados[c] != observados[c]]
    return {"comunes": len(comunes), "coinciden": len(comunes) - len(distintos), "distintos": distintos,
            "solo_esperados": sorted(set(esperados) - set(observados)), "solo_observados": sorted(set(observados) - set(esperados))}


def estados(informe):
    return {r["id"]: r["estado"] for r in informe["resultados"]}


# Métricas ------------------------------------------------------------------------------------------

def _fraccion(a, b):
    return {"n": a, "de": b, "valor": None if b == 0 else str(Fraction(a, b)), "decimal": None if b == 0 else round(a / b, 4)}


def metricas(filas, no_inyectados):
    """Acuerdo (motor), cobertura por regla y dosis, especificidad y disparos no inyectados de los tres métodos."""
    out = {"acuerdo_de_estado": _fraccion(sum(f["acuerdo"] for f in filas), len(filas))}
    metodos = {"motor": "motor_emite", "k_n": "k_n", "ingenua": "ingenua"}
    positivas = [f for f in filas if f["esperado"] == "emitida"]
    negativas = [f for f in filas if f["esperado"] != "emitida"]
    for nombre, campo in metodos.items():
        por_dosis = defaultdict(lambda: [0, 0])
        for f in positivas:
            clave = f"{f['regla']} fila {f['fila']} {json.dumps(f['dosis'], sort_keys=True, ensure_ascii=False)}"
            por_dosis[clave][0] += bool(f[campo])
            por_dosis[clave][1] += 1
        por_regla = defaultdict(lambda: [0, 0])
        for f in positivas:
            por_regla[f["regla"]][0] += bool(f[campo])
            por_regla[f["regla"]][1] += 1
        out[nombre] = {
            "cobertura": _fraccion(sum(bool(f[campo]) for f in positivas), len(positivas)),
            "cobertura_por_regla": {k: _fraccion(*v) for k, v in sorted(por_regla.items())},
            "cobertura_por_regla_y_dosis": {k: _fraccion(*v) for k, v in sorted(por_dosis.items())},
            "especificidad": _fraccion(sum(not f[campo] for f in negativas), len(negativas)),
            "disparos_no_inyectados": sum(len(x[nombre]) for x in no_inyectados),
        }
    return out


# Perturbaciones fuera de línea ---------------------------------------------------------------------------

def leer_spans(obs):
    with gzip.open(Path(obs) / "spans.jsonl.gz", "rt") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def escribir_perturbada(obs, destino, spans, cambios_documento=None):
    """Copia la observación con otra tabla de spans (y cambios en el documento); actualiza su huella."""
    obs, destino = Path(obs), Path(destino)
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(obs, destino)
    contenido = "".join(json.dumps(s, ensure_ascii=False, separators=(",", ":")) + "\n" for s in spans).encode()
    datos = gzip.compress(contenido, mtime=0)
    (destino / "spans.jsonl.gz").write_bytes(datos)
    documento = json.loads((obs / "observacion.json").read_text())
    documento["tablas"]["spans"].update({"sha256": hashlib.sha256(datos).hexdigest(), "registros": len(spans)})
    for clave, valor in (cambios_documento or {}).items():
        actual = documento
        partes = clave.split(".")
        for p in partes[:-1]:
            actual = actual[p]
        actual[partes[-1]] = valor
    (destino / "observacion.json").write_text(json.dumps(documento, indent=1, ensure_ascii=False) + "\n")
    return destino


def _por_traza(spans):
    grupos = defaultdict(list)
    for s in spans:
        grupos[s["traza"]].append(s)
    return grupos


def _hijos(spans):
    ids = {s["span"] for s in spans}
    hijos = defaultdict(list)
    for s in spans:
        if s.get("padre") in ids:
            hijos[s["padre"]].append(s)
    return hijos


def deja_incompleta(spans, quitar, entrada=None):
    """¿Deja la traza incompleta (01 §1.2.3) retirar todos los registros con el id `quitar`?

    Incompleta si queda una raíz adicional que no es un span servidor sin hijos cliente (las hojas que se toleran)
    o una llamada (span cliente) que no alcanza la raíz original siguiendo el padre.
    """
    raiz = raiz_de(spans, entrada) if entrada else None
    raiz = raiz or next((s for s in spans if not s.get("padre")), None)
    resto = [s for s in spans if s["span"] != quitar]
    ids = {s["span"] for s in resto}
    padre_de = {(s["span"], s["tipo"]): s.get("padre") for s in resto}
    hijos = defaultdict(list)
    for s in resto:
        if s.get("padre") in ids and s["padre"] != s["span"]:
            hijos[s["padre"]].append(s)
    extra = [s for s in resto if s is not raiz and (not s.get("padre") or s["padre"] not in ids)]
    if any(s["tipo"] != "server" or any(h["tipo"] == "client" for h in hijos.get(s["span"], [])) for s in extra):
        return True
    por_id = defaultdict(list)
    for s in resto:
        por_id[s["span"]].append(s)
    for c in (s for s in resto if s["tipo"] == "client"):
        actual, vistos = c, set()
        while actual is not None and (actual["span"], actual["tipo"]) not in vistos:
            if actual is raiz:
                break
            vistos.add((actual["span"], actual["tipo"]))
            padre = padre_de[(actual["span"], actual["tipo"])]
            actual = next((x for x in por_id.get(padre, []) if x is not actual), None) if padre else None
        if actual is not raiz:
            return True
    return False


def intermedios(spans, entrada=None):
    """Identificadores de span (no raíz) cuya retirada (todos sus registros) deja la traza incompleta.

    Con el modelo B3 de Zipkin el cliente y el servidor de una invocación comparten id: se retiran los dos. La raíz es la
    del servicio de entrada: en Online Boutique los servidores en Node no propagan el padre y también son raíces (hojas).
    """
    raices = {s["span"] for s in spans if not s.get("padre")}
    return [x for x in sorted({s["span"] for s in spans} - raices) if deja_incompleta(spans, x, entrada)]


def raiz_de(spans, entrada):
    return next((s for s in spans if not s.get("padre") and s["tipo"] == "server" and s["servicio"] == entrada), None)


def descartar_spans(spans, fraccion, entrada, operacion_de, semilla=SEMILLA):
    """Retira un span intermedio al azar (todos sus registros) en ⌊fracción · n_o⌋ trazas de cada operación con alguno.

    Devuelve (spans, {op: (k_o, n_o)}); k_o es menor que ⌊fracción · n_o⌋ si no hay tantas trazas con un intermedio.
    """
    rng = random.Random(semilla)
    por_op = defaultdict(list)
    for traza, grupo in sorted(_por_traza(spans).items()):
        raiz = raiz_de(grupo, entrada)
        if raiz is not None:
            por_op[operacion_de(raiz)].append((traza, grupo))
    quitar = set()
    cuenta = {}
    for op, trazas in sorted(por_op.items()):
        elegibles = [(t, g) for t, g in trazas if intermedios(g, entrada)]
        k = min(int(fraccion * len(trazas)), len(elegibles))
        for traza, grupo in rng.sample(elegibles, k):
            quitar.add((traza, rng.choice(intermedios(grupo, entrada))))
        cuenta[op] = (k, len(trazas))
    return [s for s in spans if (s["traza"], s["span"]) not in quitar], cuenta


def muestreo_de_cola(spans, entrada):
    """Conserva las trazas cuya raíz dura al menos la mediana (un muestreador de cola que guarda las lentas)."""
    grupos = _por_traza(spans)
    duraciones = sorted(r["duracion_us"] for g in grupos.values() for r in [raiz_de(g, entrada)] if r)
    if not duraciones:
        return list(spans)
    corte = duraciones[len(duraciones) // 2]
    guardar = {t for t, g in grupos.items() if (raiz_de(g, entrada) or {"duracion_us": corte}).get("duracion_us", corte) >= corte}
    return [s for s in spans if s["traza"] in guardar]


def romper_propagacion(spans, u, v):
    """Cada llamada u → v y su subárbol pasan a una traza nueva sin padre (como `context.TODO()`)."""
    out = [dict(s) for s in spans]
    for traza, grupo in _por_traza(out).items():
        hijos = _hijos(grupo)
        for c in [s for s in grupo if s["tipo"] == "client" and s["servicio"] == u and (s.get("destino") or {}).get("servicio") == v]:
            sub = [c]
            pendientes = [c]
            while pendientes:
                x = pendientes.pop()
                for h in hijos.get(x["span"], []):
                    if h is not x and h not in sub:
                        sub.append(h)
                        pendientes.append(h)
            nueva = f"{traza}{c['span'][:6]}"
            for x in sub:
                x["traza"] = nueva
            c["padre"] = None
            c.pop("referencias", None)
    return out


def arista_hoja(informe, spans, propios=()):
    """La arista u → v de menos llamadas con v sin llamadas salientes y u sin actividad propia declarada.

    Con `u` declarado con actividad propia, la llamada separada sería una traza propia y no una huérfana.
    """
    origenes = {s["servicio"] for s in spans if s["tipo"] == "client"}
    candidatas = sorted(((a["llamadas"], a["u"], a["v"]) for a in informe.get("aristas") or []
                         if a["v"] not in origenes and a["u"] not in propios and not str(a["u"]).startswith("v1-ajeno")))
    return (candidatas[0][1], candidatas[0][2]) if candidatas else None


def predicciones_descarte(base, cuenta):
    """Estado predicho de cada R2 por operación tras el descarte (01 §1.2.5, ε_cal y su principio de robustez)."""
    ops = {o["id"]: o for o in base.get("operaciones") or []}
    out = {}
    for r in base["resultados"]:
        op = r["alcance"].get("operacion")
        if r["regla"] != "R2" or not op or op not in cuenta:
            continue
        k, n = cuenta[op]
        if Fraction(ops.get(op, {}).get("inc_o") or "0") != 0 or n == 0:
            out[r["id"]] = {"prediccion": "no_comprobable", "motivo": "la captura ya tenía trazas incompletas o no nominales en la operación"}
            continue
        inc = Fraction(k, n)
        if inc > EPS_CAL:
            out[r["id"]] = {"prediccion": "abstenida", "motivo": f"calidad_de_trazas (inc_o = {inc} > 1/20)", "inc_o": str(inc)}
        elif r["estado"] in ("emitida", "no_emitida") and r.get("terminos") and r["terminos"][0].get("margen") is not None \
                and abs(Fraction(r["terminos"][0]["margen"])) > inc:
            out[r["id"]] = {"prediccion": r["estado"], "motivo": f"inc_o = {inc} ≤ 1/20 y |margen| > inc_o", "inc_o": str(inc)}
        else:
            out[r["id"]] = {"prediccion": "no_comprobable", "motivo": f"inc_o = {inc} ≤ 1/20 pero el margen no lo supera", "inc_o": str(inc)}
    return out


def _volcado_de(documento, obs):
    """(ruta, formato) de la primera fuente de trazas de la observación."""
    for f in documento.get("fuentes") or []:
        if f.get("tipo") in ("jaeger", "zipkin", "otlp") and f.get("archivo"):
            return (Path(obs) / f["archivo"]).resolve(), f["tipo"]
    return None, None


def _cargar(ruta):
    datos = Path(ruta).read_bytes()
    return json.loads(gzip.decompress(datos) if str(ruta).endswith(".gz") else datos)


def duplicar_registros(datos, formato, cada=7):
    """El volcado con uno de cada `cada` registros repetido tal cual; (datos, repetidos)."""
    datos = copy.deepcopy(datos)
    if formato == "jaeger":
        n = 0
        for traza in datos.get("data") or []:
            extra = [copy.deepcopy(s) for s in (traza.get("spans") or [])[::cada]]
            traza["spans"] = (traza.get("spans") or []) + extra
            n += len(extra)
        return datos, n
    if formato == "zipkin":
        extra = [copy.deepcopy(s) for s in datos[::cada]]
        return datos + extra, len(extra)
    raise ValueError(f"formato {formato} sin duplicación")


def recolectar_archivos(fuente, formato, declaraciones, ventanas, destino):
    """Observación desde un volcado con `plataforma recolectar archivos` y las ventanas dadas; su informe o None."""
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "plataforma", "recolectar", "archivos", f"--{formato}", str(fuente), "--declaraciones", str(declaraciones),
           "--salida", str(destino / "obs")]
    for w in ventanas:
        cmd += ["--ventana", f"{w['id']}:{w['tramo']}:{w['inicio_us']}:{w['fin_us']}" + ("" if w.get("trazado", True) else ":sin_trazado")]
    r = _ejecutar(cmd, destino, "recolectar")
    if r.returncode != 0:
        return None
    return diagnosticar_observacion(destino / "obs", destino, "informe")


def duplicar_en_fuente(obs, destino, declaraciones):
    """(informe del volcado original, informe con registros duplicados, registros duplicados), recolectados igual."""
    documento = json.loads((Path(obs) / "observacion.json").read_text())
    ruta, formato = _volcado_de(documento, obs)
    if ruta is None or not ruta.is_file() or formato == "otlp" or declaraciones is None:
        return None
    ventanas = documento.get("ventanas") or []
    original = recolectar_archivos(ruta, formato, declaraciones, ventanas, destino / "fuente-original")
    datos, n = duplicar_registros(_cargar(ruta), formato)
    copia = destino / f"fuente-duplicada.{formato}.json"
    copia.write_text(json.dumps(datos))
    return original, recolectar_archivos(copia, formato, declaraciones, ventanas, destino / "fuente-duplicada"), n


def perturbar(obs, base, destino_base, entrada, declaraciones=None):
    """Las cinco perturbaciones de §7.1 sobre una observación diagnosticada; lista de comprobaciones."""
    spans = leer_spans(obs)
    ops = {}

    def operacion_de(raiz):
        from urllib.parse import urlsplit

        from operaciones.trazas import plantilla

        http = raiz.get("http") or {}
        ruta = http.get("ruta") or urlsplit(http.get("url") or "").path
        return f"{(http.get('metodo') or '?').upper()} {http.get('ruta_plantilla') or plantilla(ruta, ops.get('plantillas', []))}"

    documento = json.loads((Path(obs) / "observacion.json").read_text())
    ops["plantillas"] = [type("P", (), p)() for p in documento["puntos_de_acceso"].get("plantillas_ruta") or []]
    referencia = estados(base)
    salida = []

    def diagnostico(nombre, nuevos, cambios=None):
        destino = escribir_perturbada(obs, Path(destino_base) / f"obs-{nombre}", nuevos, cambios)
        return diagnosticar_observacion(destino, Path(destino_base), f"informe-{nombre}")

    for fraccion in FRACCIONES_DESCARTE:
        nombre = f"descarte-{int(fraccion * 100)}"
        nuevos, cuenta = descartar_spans(spans, fraccion, entrada, operacion_de)
        informe = diagnostico(nombre, nuevos)
        pred = predicciones_descarte(base, cuenta)
        obs_estados = estados(informe) if informe else {}
        detalle = []
        for cid, p in sorted(pred.items()):
            if p["prediccion"] == "no_comprobable":
                continue
            r = next((x for x in (informe or {}).get("resultados", []) if x["id"] == cid), None)
            observado = r["estado"] if r else "sin_candidato"
            ok = observado == p["prediccion"] and (p["prediccion"] != "abstenida" or any(
                str(m).startswith("calidad_de_trazas") for m in (r or {}).get("requisitos_faltantes") or []))
            detalle.append({"candidato": cid, **p, "observado": observado, "coincide": ok})
        salida.append({"perturbacion": nombre, "fraccion": str(fraccion), "spans_retirados": len(spans) - len(nuevos),
                       "trazas_perturbadas": sum(k for k, _ in cuenta.values()),
                       "prediccion": "R2 abstenida (calidad_de_trazas) en las operaciones con inc_o > 1/20; sin cambio donde |margen| > inc_o",
                       "comprobados": len(detalle), "coinciden": sum(d["coincide"] for d in detalle), "detalle": detalle,
                       "ok": informe is not None and all(d["coincide"] for d in detalle)})
    duplicada = duplicar_en_fuente(obs, Path(destino_base), declaraciones)
    if duplicada is not None:
        original, con_duplicados, n = duplicada
        cmp = comparar_estados(estados(original) if original else {}, estados(con_duplicados) if con_duplicados else {})
        salida.append({"perturbacion": "duplicados", "registros_duplicados": n, "nivel": "fuente (volcado de trazas), recolectada de nuevo",
                       "prediccion": "sin cambios (P6): la recolección reduce los registros idénticos a uno",
                       "comparacion": cmp, "ok": original is not None and con_duplicados is not None and not cmp["distintos"]
                       and not cmp["solo_esperados"] and not cmp["solo_observados"]})
    barajados = list(spans)
    random.Random(SEMILLA).shuffle(barajados)
    informe = diagnostico("permutado", barajados)
    cmp = comparar_estados(referencia, estados(informe) if informe else {})
    salida.append({"perturbacion": "permutado", "prediccion": "sin cambios (P5)", "comparacion": cmp,
                   "ok": informe is not None and not cmp["distintos"] and not cmp["solo_esperados"] and not cmp["solo_observados"]})
    cola = muestreo_de_cola(spans, entrada)
    informe = diagnostico("muestreo-cola", cola, {"trazado.muestreo": {"politica": "otra", "tasa": None}})
    por_operacion = [r for r in (informe or {}).get("resultados", []) if r["regla"] in ("R1", "R2")]
    malos = [r["id"] for r in por_operacion if r["estado"] != "abstenida" or "muestreo_no_admisible" not in (r.get("requisitos_faltantes") or [])]
    salida.append({"perturbacion": "muestreo-cola", "trazas_conservadas": len({s["traza"] for s in cola}),
                   "prediccion": "R1 y R2 abstenidas con muestreo_no_admisible", "candidatos": len(por_operacion), "no_coinciden": malos,
                   "ok": informe is not None and bool(por_operacion) and not malos})
    arista = arista_hoja(base, spans, documento["clasificacion_servicios"].get("servicios_con_actividad_propia") or [])
    if arista:
        u, v = arista
        informe = diagnostico("propagacion-rota", romper_propagacion(spans, u, v))
        obs_estados = estados(informe) if informe else {}
        rota = next((r for r in (informe or {}).get("resultados", []) if r["id"] == f"R2|-|{u}->{v}"), None)
        ajenos = {c: e for c, e in referencia.items() if f"{u}->{v}" not in c}
        cmp = comparar_estados(ajenos, {c: e for c, e in obs_estados.items() if f"{u}->{v}" not in c})
        motivo = (rota or {}).get("requisitos_faltantes") or []
        salida.append({"perturbacion": "propagacion-rota", "arista": f"{u}->{v}",
                       "prediccion": f"R2|-|{u}->{v} abstenida con propagacion_rota; los demás candidatos sin cambio",
                       "candidato_sin_operacion": {"estado": (rota or {}).get("estado"), "motivo": motivo},
                       "comparacion_resto": cmp,
                       "ok": rota is not None and rota["estado"] == "abstenida" and any(str(m).startswith("propagacion_rota") for m in motivo)
                       and not cmp["distintos"] and not cmp["solo_esperados"]})
    return salida


# Orquestación --------------------------------------------------------------------------------------

def aislar_registro(registro, destino):
    """Copia de trabajo del registro en un directorio propio con enlaces a su carpeta de viajes.

    La recolección busca los archivos que el registro nombra junto a él y en sus carpetas hermanas
    (`recoleccion.arnes.buscar_archivo`); con dos registros de V1 en el mismo directorio, el registro del generador de
    `esp-medio-j3-v` de Sock Shop se resolvía al de Online Boutique, que se llama igual, y la huella no coincidía. La
    copia (enlaces duros: no duplica bytes; un enlace simbólico no basta porque la recolección resuelve la ruta real) deja
    a cada registro solo con lo suyo; no cambia ningún archivo capturado.
    """
    registro = Path(registro).resolve()
    destino = Path(destino) / registro.stem
    destino.mkdir(parents=True, exist_ok=True)
    datos = json.loads(registro.read_text())
    viajes = Path(((datos.get("meta") or {}).get("params") or {}).get("registros") or str(registro.with_suffix("")) + "-viajes").name
    for nombre in (registro.name, viajes):
        copia, origen = destino / nombre, registro.parent / nombre
        if copia.is_symlink() or copia.is_file():
            copia.unlink()
        elif copia.is_dir():
            shutil.rmtree(copia)
        if origen.is_dir():
            shutil.copytree(origen, copia, copy_function=os.link)
        elif origen.is_file():
            os.link(origen, copia)
    return destino / registro.name


def elegir_registro(registros, censo):
    """(registro, datos, intentos) del censo: el último registro en que el censo terminó y es válido o, si en
    ninguno lo es, el último en que aparece. `intentos` lista los registros donde aparece (repeticiones, §5)."""
    con = [(r, d) for r, d in registros if ((d.get("steps") or {}).get(censo) or {}).get("final")]
    intentos = [str(r) for r, _ in con]
    validos = [(r, d) for r, d in con if not validez_censo(d["steps"][censo])]
    elegido = (validos or con or [(registros[-1][0], registros[-1][1])])[-1]
    return elegido[0], elegido[1], intentos


def analizar(registro, sistema, salida, verdad=None, celdas=None, perturbaciones=True):
    """`registro` es una ruta o una lista de rutas en orden de captura (el inscrito y sus continuaciones)."""
    verdad = verdad or json.loads(VERDAD.read_text())
    rutas = [registro] if isinstance(registro, (str, Path)) else list(registro)
    salida = Path(salida)
    originales = list(rutas)
    rutas = [aislar_registro(r, salida / "_registros") for r in rutas]
    registros = [(Path(r), json.loads(Path(r).read_text())) for r in rutas]
    salida.mkdir(parents=True, exist_ok=True)
    filas_verdad = [f for f in verdad["celdas"] if f["sistema"] == sistema and (not celdas or f["celda"] in celdas)]
    informes, problemas, invalidas, repetidas, spans = {}, {}, {}, {}, {}
    for fila in filas_verdad:
        registro, datos, intentos = elegir_registro(registros, fila["censo"])
        if len(intentos) > 1:
            repetidas[fila["celda"]] = {"intentos": intentos, "analizado": str(registro),
                                        "razones_previas": [validez_censo(d["steps"][fila["censo"]]) for r, d in registros
                                                            if str(r) in intentos and str(r) != str(registro)]}
        informe, problema = recolectar_celda(registro, datos, fila, salida)
        if problema:
            problemas[fila["celda"]] = problema
            continue
        informes[fila["celda"]] = informe
        razones = validez_censo(datos["steps"][fila["censo"]])
        if razones:
            invalidas[fila["celda"]] = razones
        spans[fila["celda"]] = clientes_de_entrada(leer_spans(salida / fila["celda"] / "obs"), fila)
    comparacion, no_iny, controles = evaluar(filas_verdad, informes, spans)
    resultado_pert = {}
    if perturbaciones:
        for celda in ("sis-control", "esp-medio-j3"):
            if celda in informes:
                obs = salida / celda / "obs"
                entrada = json.loads((obs / "observacion.json").read_text())["clasificacion_servicios"]["servicio_entrada"]
                fila = next(f for f in filas_verdad if f["celda"] == celda)
                resultado_pert[celda] = perturbar(obs, informes[celda], salida / celda, entrada, RAIZ / fila["declaraciones"])
    met = metricas(comparacion, no_iny)
    resumen = {"esquema": "plataforma/v1-analisis", "version": "1.0.0", "sistema": sistema,
               "registro": " ; ".join(str(r) for r in originales),
               "registro_sha256": " ; ".join(hashlib.sha256(Path(r).read_bytes()).hexdigest() for r, _ in registros),
               "celdas_repetidas": repetidas,
               "verdad_sha256": hashlib.sha256(json.dumps(verdad, sort_keys=True).encode()).hexdigest(),
               "celdas_analizadas": sorted(informes), "celdas_no_analizadas": problemas, "celdas_no_validas": invalidas, "metricas": met, "comparacion": comparacion,
               "disparos_no_inyectados": no_iny, "controles": controles, "perturbaciones": resultado_pert}
    (salida / "v1.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False) + "\n")
    paquete = {"esquema": "plataforma/v1-paquete", "version": "1.0.0", "sistema": sistema, "verdad_sha256": resumen["verdad_sha256"],
               "celdas": {c: {"informe": reducir(i), "spans_clientes": spans.get(c)} for c, i in sorted(informes.items())}}
    (salida / "paquete.json.gz").write_bytes(gzip.compress(json.dumps(paquete, ensure_ascii=False, sort_keys=True).encode(), mtime=0))
    escribir_adjudicacion(salida / "adjudicacion.csv", sistema, no_iny)
    (salida / "v1.md").write_text(markdown(resumen))
    return resumen


def clientes_de_entrada(spans, fila):
    """Los spans cliente que la comparación necesita para recalcular la clase temporal (solo la fila 2 con 1 ms)."""
    if not any(str((x.get("calificadores") or {}).get("clase_temporal") or "").startswith("paralela si") for x in fila["inyectados"]):
        return None
    campos = ("traza", "span", "padre", "servicio", "tipo", "inicio_us", "duracion_us", "destino")
    return [{k: s.get(k) for k in campos} for s in spans if s["tipo"] == "client"]


ESTADISTICOS = ("distribucion_M_t", "beta", "W", "n_s", "n_m")


def reducir(informe):
    """Lo que la comparación con la verdad y los controles leen de un informe del motor (para versionarlo)."""
    return {"resultados": [{"id": r["id"], "regla": r["regla"], "alcance": r["alcance"], "estado": r["estado"],
                            "terminos": [{k: x.get(k) for k in ("nombre", "valor", "umbral", "margen", "verdad")} for x in r.get("terminos") or []],
                            "estadisticos": {k: (r.get("estadisticos") or {}).get(k) for k in ESTADISTICOS if k in (r.get("estadisticos") or {})},
                            "calificadores": r.get("calificadores"), "guarda": r.get("guarda"),
                            "requisitos_faltantes": r.get("requisitos_faltantes")} for r in informe["resultados"]],
            "linea_base": informe.get("linea_base")}


def evaluar(filas_verdad, informes, spans=None):
    """(comparación, disparos no inyectados, controles) de los informes de cada celda frente a la verdad."""
    spans = spans or {}
    comparacion, no_iny, controles = [], [], {}
    for fila in filas_verdad:
        informe = informes.get(fila["celda"])
        if informe is None:
            continue
        comparacion += comparar_celda(fila, informe, spans.get(fila["celda"]))
        no_iny.append({"celda": fila["celda"], **disparos_no_inyectados(fila, informe)})
    for fila in filas_verdad:
        if fila.get("control") == "referencia" and fila["celda"] in informes and fila.get("referencia"):
            controles[fila["celda"]] = {"tipo": "referencia", "fuente": fila["referencia"]["fuente"],
                                        **comparar_estados(fila["referencia"]["estados"], estados(informes[fila["celda"]]))}
        if fila.get("control") == "P1" and fila["celda"] in informes and fila.get("comparar_con") in informes:
            base, metam = informes[fila["comparar_con"]], informes[fila["celda"]]
            originales = estados(base)
            cmp = comparar_estados(originales, {c: e for c, e in estados(metam).items() if c in originales})
            k_b, i_b = detecciones_base(base)
            k_m, i_m = detecciones_base(metam)
            controles[fila["celda"]] = {"tipo": "P1", "comparacion_originales": cmp, "ok": not cmp["distintos"] and not cmp["solo_esperados"],
                                        "candidatos_nuevos": sorted(set(estados(metam)) - set(originales)),
                                        "k_n_control": {f"{u}->{v}": k for (u, v), k in sorted(k_b.items()) if k},
                                        "k_n_metamorfico": {f"{u}->{v}": k for (u, v), k in sorted(k_m.items()) if k},
                                        "ingenua_control": sorted(f"{u}->{v}" for u, v in i_b), "ingenua_metamorfico": sorted(f"{u}->{v}" for u, v in i_m)}
    return comparacion, no_iny, controles


def recalcular(paquete, verdad):
    """Comparación, métricas, disparos y controles desde un paquete versionado (sin recolectar ni diagnosticar)."""
    filas = [f for f in verdad["celdas"] if f["sistema"] == paquete["sistema"]]
    informes = {c: x["informe"] for c, x in paquete["celdas"].items()}
    spans = {c: x["spans_clientes"] for c, x in paquete["celdas"].items()}
    comparacion, no_iny, controles = evaluar(filas, informes, spans)
    return {"comparacion": comparacion, "metricas": metricas(comparacion, no_iny), "disparos_no_inyectados": no_iny, "controles": controles}


def escribir_adjudicacion(ruta, sistema, no_iny):
    """Un renglón por disparo no inyectado del motor (agrupado por candidato), con los campos de la rúbrica vacíos."""
    por_candidato = {}
    for x in no_iny:
        for d in x["motor"]:
            fila = por_candidato.setdefault(d["candidato"], {"sistema": sistema, "candidato": d["candidato"], "regla": d["regla"],
                                                              "celdas": [], "calificadores": json.dumps(d["calificadores"], ensure_ascii=False),
                                                              "previsto_por_construccion": d["previsto"] or "", "nota": d["nota_prevista"] or ""})
            fila["celdas"].append(x["celda"])
    with open(ruta, "w", newline="") as f:
        campos = ["sistema", "candidato", "regla", "celdas", "calificadores", "previsto_por_construccion", "nota", *CAMPOS_RUBRICA]
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        for fila in por_candidato.values():
            w.writerow({**fila, "celdas": " ".join(fila["celdas"]), **{c: "" for c in CAMPOS_RUBRICA}})


def markdown(r):
    m = r["metricas"]

    def fr(x):
        return "—" if x["de"] == 0 else f"{x['n']}/{x['de']} ({x['decimal']:.2f})"

    lineas = [f"# V1 en {r['sistema']}: resultado del análisis", "",
              f"Registro `{r['registro']}` (SHA-256 `{' ; '.join(h[:12] for h in r['registro_sha256'].split(' ; '))}`); celdas analizadas {len(r['celdas_analizadas'])}"
              + (f"; sin analizar {len(r['celdas_no_analizadas'])}" if r["celdas_no_analizadas"] else "") + ".", "",
              "## Métricas", "", f"Acuerdo de estado (predicados por operación): {fr(m['acuerdo_de_estado'])}.", "",
              "| Método | Cobertura | Especificidad | Disparos no inyectados |", "|---|---|---|---|"]
    for nombre in ("motor", "k_n", "ingenua"):
        x = m[nombre]
        lineas.append(f"| {nombre} | {fr(x['cobertura'])} | {fr(x['especificidad'])} | {x['disparos_no_inyectados']} |")
    lineas += ["", "## Candidatos inyectados", "", "| Celda | Candidato | Esperado | Observado | k/n | Ingenua | Calificadores |", "|---|---|---|---|---|---|---|"]
    for f in r["comparacion"]:
        cal = "; ".join(f"{k}: {v['observado']}{'' if v['coincide'] else ' (≠ ' + str(v['esperado']) + ')'}" for k, v in f["calificadores"].items())
        marca = "" if f["acuerdo"] else " **≠**"
        lineas.append(f"| {f['celda']} | `{f['candidato']}` | {f['esperado']} | {f['observado']}{marca} | {'sí' if f['k_n'] else 'no'} | "
                      f"{'sí' if f['ingenua'] else 'no'} | {cal} |")
    if r.get("celdas_no_validas"):
        lineas += ["", "## Celdas con el censo no válido (protocolo §5; se analizan y se marcan)", ""]
        lineas += [f"- {c}: {'; '.join(x)}" for c, x in sorted(r["celdas_no_validas"].items())]
    if r.get("celdas_repetidas"):
        lineas += ["", "## Celdas repetidas (protocolo §5)", ""]
        lineas += [f"- {c}: intentos en {', '.join(x['intentos'])}; se analiza `{x['analizado']}`" for c, x in sorted(r["celdas_repetidas"].items())]
    if r["celdas_no_analizadas"]:
        lineas += ["", "## Celdas sin analizar", ""] + [f"- {c}: {p}" for c, p in sorted(r["celdas_no_analizadas"].items())]
    lineas += ["", "## Controles", ""]
    for c, x in sorted(r["controles"].items()):
        if x["tipo"] == "referencia":
            lineas.append(f"- {c} frente a la referencia: {x['coinciden']} de {x['comunes']} candidatos comunes con el mismo estado; "
                          f"{len(x['distintos'])} distintos, {len(x['solo_esperados'])} solo en la referencia, {len(x['solo_observados'])} nuevos.")
            lineas += [f"  - `{d['candidato']}`: {d['esperado']} → {d['observado']}" for d in x["distintos"]]
        else:
            cmp = x["comparacion_originales"]
            lineas.append(f"- {c} (P1): {cmp['coinciden']} de {cmp['comunes']} candidatos originales sin cambio de estado"
                          f"{'' if x['ok'] else ' — **no se cumple**'}; candidatos nuevos: {len(x['candidatos_nuevos'])}; "
                          f"k/n en el control {x['k_n_control']} y con el par ajeno {x['k_n_metamorfico']}; ingenua {x['ingenua_control']} → {x['ingenua_metamorfico']}.")
    lineas += ["", "## Disparos no inyectados (para adjudicar, `adjudicacion.csv`)", ""]
    for x in r["disparos_no_inyectados"]:
        if x["motor"] or x["k_n"] or x["ingenua"]:
            motor = ", ".join(f"`{d['candidato']}`" + (" (previsto)" if d["previsto"] else "") for d in x["motor"]) or "—"
            lineas.append(f"- {x['celda']}: motor {motor}; k/n {', '.join(k['arista'] for k in x['k_n']) or '—'}; ingenua {', '.join(x['ingenua']) or '—'}")
    if r["perturbaciones"]:
        lineas += ["", "## Perturbaciones fuera de línea", ""]
        for celda, lista in sorted(r["perturbaciones"].items()):
            for p in lista:
                lineas.append(f"- {celda}, {p['perturbacion']}: {'coincide con la predicción' if p['ok'] else '**no coincide**'} ({p['prediccion']})")
    return "\n".join(lineas) + "\n"


def combinar(resultados):
    """Métricas del conjunto de varios análisis (uno por sistema) y tablas por regla y dosis de los tres métodos."""
    comparacion = [f for r in resultados for f in r["comparacion"]]
    no_iny = [x for r in resultados for x in r["disparos_no_inyectados"]]
    por_sistema = {r["sistema"]: r["metricas"] for r in resultados}
    return {"por_sistema": por_sistema, "conjunto": metricas(comparacion, no_iny),
            "desacuerdos": [f for f in comparacion if not f["acuerdo"]],
            "calificadores_distintos": [{"celda": f["celda"], "sistema": f["sistema"], "candidato": f["candidato"], "calificador": k, **c}
                                        for f in comparacion for k, c in f["calificadores"].items() if c["coincide"] is False]}


def tablas_md(combinado):
    """Tablas en Markdown: acuerdo por sistema y conjunto; cobertura y especificidad de los tres métodos por regla y dosis."""
    def fr(x):
        return "—" if x["de"] == 0 else f"{x['n']}/{x['de']}"

    out = ["| Ámbito | Acuerdo de estado | Motor: cobertura / especificidad | k/n | Regla ingenua |", "|---|---|---|---|---|"]
    filas = list(combinado["por_sistema"].items()) + [("conjunto", combinado["conjunto"])]
    for nombre, m in filas:
        out.append(f"| {nombre} | {fr(m['acuerdo_de_estado'])} | {fr(m['motor']['cobertura'])} / {fr(m['motor']['especificidad'])} | "
                   f"{fr(m['k_n']['cobertura'])} / {fr(m['k_n']['especificidad'])} | {fr(m['ingenua']['cobertura'])} / {fr(m['ingenua']['especificidad'])} |")
    out += ["", "| Regla, fila y dosis (esperado `emitida`) | Motor | k/n | Regla ingenua |", "|---|---|---|---|"]
    c = combinado["conjunto"]
    for clave in c["motor"]["cobertura_por_regla_y_dosis"]:
        out.append(f"| {clave} | " + " | ".join(fr(c[m]["cobertura_por_regla_y_dosis"][clave]) for m in ("motor", "k_n", "ingenua")) + " |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    a = sub.add_parser("analizar")
    a.add_argument("--registro", required=True, action="append",
                   help="registro del arnés; se repite para el inscrito y sus continuaciones, en orden de captura")
    a.add_argument("--sistema", required=True, choices=("sock-shop", "online-boutique"))
    a.add_argument("--salida", required=True)
    a.add_argument("--verdad", default=str(VERDAD))
    a.add_argument("--celda", action="append")
    a.add_argument("--sin-perturbaciones", action="store_true")
    c = sub.add_parser("combinar", help="métricas del conjunto a partir de los v1.json de cada sistema")
    c.add_argument("--resultado", action="append", required=True)
    c.add_argument("--salida", required=True, help="JSON con los análisis de cada sistema y el conjunto")
    c.add_argument("--tablas", help="Markdown con las tablas principales")
    args = ap.parse_args(argv)
    if args.orden == "combinar":
        resultados = [json.loads(Path(x).read_text()) for x in args.resultado]
        combinado = combinar(resultados)
        Path(args.salida).write_text(json.dumps({"esquema": "plataforma/v1-resultados", "version": "1.0.0", "sistemas": resultados,
                                                 "combinado": combinado}, indent=1, ensure_ascii=False) + "\n")
        if args.tablas:
            Path(args.tablas).write_text(tablas_md(combinado))
        print(json.dumps(combinado["conjunto"]["acuerdo_de_estado"], ensure_ascii=False))
        return 0
    r = analizar(args.registro, args.sistema, args.salida, json.loads(Path(args.verdad).read_text()), args.celda, not args.sin_perturbaciones)
    print(json.dumps({"acuerdo": r["metricas"]["acuerdo_de_estado"], "celdas": len(r["celdas_analizadas"]),
                      "no_analizadas": r["celdas_no_analizadas"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
