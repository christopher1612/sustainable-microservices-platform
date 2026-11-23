"""B3: análisis inscrito (protocoloB3.md §6) de R1 variante biblioteca (divisas en proceso, `currencyservice` retirado).

    python3 plataforma/entorno/analisis_b3.py --versionar DIR  # registro anonimizado y latencias por paso de DIR a documentacion/solucion, y b3Resultados.json
    python3 plataforma/entorno/analisis_b3.py                  # recalcula b3Resultados.json desde lo versionado
    python3 plataforma/entorno/analisis_b3.py --check          # comprueba que el archivo versionado coincide

Dos copias (`ob-a`, `ob-b`) y cuatro rotaciones (pasos `rotN-reposo` y `rotN-carga`). El tratamiento de cada
brazo es la clave `tratamiento` del plan guardado en el registro (`meta.params.brazos`); si falta, el prefijo
del nombre (`control_*`, `tratado_*`). Contraste por par ABBA (§6.1): log(y_tratado / y_control) en cada mitad
del bloque (posiciones 1–2 y 3–4).

- H1 (carga, L40 y L75): unidad bloque × nivel, la media de sus dos pares; métrica principal CPU-segundos del
  espacio de nombres por viaje, luego RAPL `package` por viaje y el par `frontend` + `checkoutservice` +
  `currencyservice` (este a 0 en el tratado); instrucciones por viaje junto a cada una.
- H2 (reposo): unidad el par ABBA de reposo; CPU del espacio de nombres por segundo y luego RAPL `package` por
  segundo; energía modelada ΔP = α · ΔCPU con la calibración del paso `cal` (bootstrap conjunto).
- H3 (reposo): memoria residente del espacio de nombres al cierre de la ventana, Σ `anon` de `memory.stat` de
  los pods de la copia medida (la memoria anónima es la residente propia de los procesos; `current`, que suma la
  caché de páginas, se informa al lado).
- Hodges–Lehmann con IC 95 % (§6.2); cambio de signo exacto unilateral (< 0) (§6.3; el cambio de signo es por
  unidad, así que estratificar por nivel y rotación no cambia la distribución de la suma); Holm entre H1–H3 sobre
  la principal y jerarquía dentro de cada hipótesis al nivel de Holm (§6.5).
- Efecto de copia (§6.4): log(y) ~ tratamiento + copia + rotación + posición (+ nivel en carga) con todas las
  ventanas válidas, junto al A/A entre copias de B0; si |copia| > |tratamiento| / 2, se marca que la estimación
  principal se acompaña de la del modelo.
- Controles negativos, TOST al 90 % ±2 % (§6.6): CPU por viaje de `productcatalogservice`, `cartservice`,
  `adservice` y `shippingservice`. No inferioridad de la latencia p95 (+5 %) y tasa lograda (±2 %) (§6.7).
- Descriptivo (§6.8): CPU por viaje de `frontend` y `checkoutservice`, balance frente al CPU de `currencyservice`
  que desaparece, memoria por pod en reposo, efecto por nivel y por rotación, comparación con el brazo `divisas`
  de B2 (`b2Resultados.json`, si existe) y la fracción del ahorro en carga que este no explica (§7).
"""

import argparse
import json
import math
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_b2 as b2
from entorno.analisis_campana2 import delta_energy
from entorno.analisis_e1 import leer, ols
from entorno.analisis_s2 import _p, _r, holm, p_signo
from entorno.analisis_s4 import absoluto, alfa, es_reposo, puntos_cal, relativo

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "b3Resultados.json"
ORIGEN = "b3.json"
REGISTRO = "b3Registro.json.gz"
LATENCIAS = "b3LatenciaPorPaso.json"
B0 = SOLUCION / "b0Resultados.json"
B2 = SOLUCION / "b2Resultados.json"
NIVELES = ("L40", "L75")
PAR = ("frontend", "checkoutservice", "currencyservice")
CONTROLES = ("productcatalogservice", "cartservice", "adservice", "shippingservice")
SERVICIOS = b2.SERVICIOS
REPLICAS = 10000
SEMILLA = 20261211


def versionar(origen, destino=SOLUCION):
    return b2.versionar(origen, destino, ORIGEN, REGISTRO, LATENCIAS)


# Ventanas y métricas ---------------------------------------------------------------------------------

def tratamientos(registro):
    brazos = ((registro.get("meta") or {}).get("params") or {}).get("brazos") or {}
    return {n: b["tratamiento"] for n, b in brazos.items() if isinstance(b, dict) and b.get("tratamiento")}


def tratamiento(f, tabla):
    t = tabla.get(f["arm"])
    if t is None:
        t = "control" if f["arm"].startswith("control") else "sin_divisas" if f["arm"].startswith("tratado") else None
    return "control" if t == "control" else "tratado" if t else None


def memoria(f):
    """(Σ anon, Σ current) al cierre de los pods de la copia medida, en bytes; None si falta alguno."""
    pods = [p for k, p in ((f.get("lecturas") or {}).get("pods") or {}).items() if k.startswith(f["namespace"] + "/")]
    fin = [(p.get("memoria") or {}).get("fin") or {} for p in pods]
    if not pods or any("current" not in x for x in fin):
        return None, None
    anon = [(x.get("stat") or {}).get("anon") for x in fin]
    return (None if None in anon else sum(anon)), sum(x["current"] for x in fin)


def memoria_por_pod(f):
    out = {}
    for k, p in ((f.get("lecturas") or {}).get("pods") or {}).items():
        if k.startswith(f["namespace"] + "/"):
            out[p.get("servicio")] = ((((p.get("memoria") or {}).get("fin") or {}).get("stat")) or {}).get("anon")
    return out


def metricas(f):
    cpu = f["counters"]["cpu"][f["namespace"]]
    duracion = f["counters"]["duration_s"]
    reposo = es_reposo(f)
    denominador = duracion if reposo else f["journeys"]["orders_in_window"]

    def s(nombre):
        return (cpu.get(nombre) or {}).get("cpu_s", 0.0)

    anon, current = memoria(f)
    out = {"cpu_namespace": cpu["_total"]["cpu_s"] / denominador, "rapl_package": f["counters"]["rapl_j"]["package"] / denominador,
           "cpu_par": sum(s(n) for n in PAR) / denominador, "nucleos_namespace": cpu["_total"]["cpu_s"] / duracion,
           "memoria_anon": anon, "memoria_current": current}
    out.update({f"cpu_{n}": s(n) / denominador for n in SERVICIOS})
    if not reposo:
        perf = (f.get("perf") or {}).get("por_servicio") or {}
        viajes = f["journeys"]["orders_in_window"]
        out.update({"instrucciones_namespace": f["perf"]["por_pedido"]["_total"]["instructions"],
                    "instrucciones_par": sum((perf.get(n) or {}).get("instructions", 0) for n in PAR) / viajes,
                    "latencia_p95": f["journeys"]["journey_latency_p95_s"], "tasa_lograda": f["generator"]["rate_achieved_per_s"]})
    return out


def bloques(registro):
    """[{paso, rotacion, nivel, bloque, original, filas (por posición), pares}] de los bloques completos y los incompletos."""
    tabla = tratamientos(registro)
    grupos = {}
    for sid, f in b2.ventanas_finales(registro).items():
        m = re.match(r"(rot(\d+)-[a-z]+)-", sid)
        if not m:
            continue
        grupos.setdefault((m.group(1), int(m.group(2)), f["level"], f["block"]), []).append(dict(f, _t=tratamiento(f, tabla), _rot=int(m.group(2))))
    completos, incompletos, hechos = [], [], set()
    for (paso, rot, nivel, bloque), filas in sorted(grupos.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][3])):
        filas = sorted(filas, key=lambda f: f["position"])
        original = filas[0].get("retry_of") or bloque
        e = {"paso": paso, "rotacion": rot, "nivel": nivel, "bloque": bloque, "original": original, "filas": filas}
        validas = len(filas) == 4 and all(f.get("valid") for f in filas)
        pares_ok = validas and all({filas[i]["_t"], filas[i + 1]["_t"]} == {"control", "tratado"} for i in (0, 2))
        if pares_ok and (paso, nivel, original) not in hechos:
            hechos.add((paso, nivel, original))
            e["pares"] = [(filas[i], filas[i + 1]) if filas[i]["_t"] == "control" else (filas[i + 1], filas[i]) for i in (0, 2)]
            completos.append(e)
        else:
            incompletos.append(e)
    descartados = [{"paso": e["paso"], "nivel": e["nivel"], "bloque": e["bloque"], "original": e["original"],
                    "sustituido": (e["paso"], e["nivel"], e["original"]) in hechos} for e in incompletos]
    return completos, descartados


def lr_par(par, m):
    c, t = metricas(par[0])[m], metricas(par[1])[m]
    return None if not c or t is None or t <= 0 else math.log(t / c)


def unidad_carga(e, m):
    ds = [lr_par(p, m) for p in e["pares"]]
    return None if None in ds else statistics.fmean(ds)


def serie_carga(carga, m):
    return [x for e in carga if (x := unidad_carga(e, m)) is not None]


def serie_reposo(reposo, m):
    return [x for e in reposo for p in e["pares"] if (x := lr_par(p, m)) is not None]


# Estadística -----------------------------------------------------------------------------------------

def jerarquia(series, orden, nivel, rechaza_principal=None):
    return b2.jerarquia(series, orden, nivel, rechaza_principal=rechaza_principal)


def modelo(registro, carga=True, metrica="cpu_namespace"):
    """log(y) ~ tratamiento + copia (ob-b) + rotación + posición (+ nivel en carga), con todas las ventanas válidas."""
    tabla = tratamientos(registro)
    filas = []
    for sid, f in b2.ventanas_finales(registro).items():
        m = re.match(r"rot(\d+)-", sid)
        if m and f.get("valid") and es_reposo(f) != carga and tratamiento(f, tabla):
            filas.append((int(m.group(1)), f))
    if not filas:
        return {"ventanas": 0, "nota": "sin ventanas válidas"}
    rots = sorted({r for r, _ in filas})
    posiciones = sorted({f["position"] for _, f in filas})
    niveles = sorted({f["level"] for _, f in filas})
    x, y = [], []
    for r, f in filas:
        v = metricas(f)[metrica]
        if not v or v <= 0:
            continue
        fila = [1.0, 1.0 if tratamiento(f, tabla) == "tratado" else 0.0, 1.0 if f["namespace"] == "ob-b" else 0.0]
        fila += [1.0 if r == k else 0.0 for k in rots[1:]] + [1.0 if f["position"] == p else 0.0 for p in posiciones[1:]]
        fila += [1.0 if f["level"] == n else 0.0 for n in niveles[1:]]
        x.append(fila)
        y.append(math.log(v))
    try:
        beta = ols(x, y)
    except (ValueError, IndexError) as exc:
        return {"ventanas": len(x), "nota": f"modelo no estimable: {exc}"}
    tr, co = beta[1], beta[2]
    return {"ventanas": len(x), "tratamiento_relativo": _r(math.exp(tr) - 1), "copia_obb_relativo": _r(math.exp(co) - 1),
            "copia_mayor_que_mitad_del_tratamiento": abs(co) > abs(tr) / 2}


def energia_modelada(reposo, puntos, replicas, semilla):
    """ΔP (mW) = α · HL(Δ núcleos del espacio de nombres) por par de reposo, bootstrap conjunto con la calibración."""
    ds = [metricas(t)["nucleos_namespace"] - metricas(c)["nucleos_namespace"] for e in reposo for c, t in e["pares"]]
    if len({p["host_cores"] for p in puntos}) < 2 or len(ds) < 2:
        return None
    e = delta_energy(ds, puntos, None, replicas, semilla)
    return {"delta_cpu_milinucleos": absoluto(ds, 1000.0), "delta_p_mw": _r(e["estimate_j_per_order"] * 1000.0, 3),
            "ic95_mw": [_r(v * 1000.0, 3) for v in e["ci"]], "replicas": replicas, "semilla": semilla}


def _leer_json(ruta):
    return json.loads(Path(ruta).read_text()) if Path(ruta).is_file() else None


def analizar(directorio=SOLUCION, replicas=REPLICAS, b0=B0, b2_resultados=B2):
    directorio = Path(directorio)
    reg = leer(directorio / REGISTRO)
    latencias = _leer_json(directorio / LATENCIAS)
    completos, descartados = bloques(reg)
    carga = [e for e in completos if e["nivel"] != "reposo"]
    reposo = [e for e in completos if e["nivel"] == "reposo"]
    todas = list(b2.ventanas_finales(reg).values())
    series = {"H1": {m: serie_carga(carga, m) for m in ("cpu_namespace", "rapl_package", "cpu_par", "instrucciones_namespace", "instrucciones_par")},
              "H2": {m: serie_reposo(reposo, m) for m in ("cpu_namespace", "rapl_package")},
              "H3": {m: serie_reposo(reposo, m) for m in ("memoria_anon", "memoria_current")}}
    principal = {"H1": "cpu_namespace", "H2": "cpu_namespace", "H3": "memoria_anon"}
    orden = {"H1": ("cpu_namespace", "rapl_package", "cpu_par"), "H2": ("cpu_namespace", "rapl_package"), "H3": ("memoria_anon",)}
    ps = {h: p_signo(series[h][principal[h]], "menor") if series[h][principal[h]] else 1.0 for h in series}
    decision = holm(ps)
    hipotesis = {}
    for h in series:
        rechaza, nivel = decision[h]
        fila = {"unidad": "bloque × nivel (media de sus dos pares)" if h == "H1" else "par ABBA de reposo", "cola": "menor", "nivel_holm": _r(nivel),
                "metricas": jerarquia(series[h], orden[h], nivel, rechaza_principal=rechaza)}
        for m in set(series[h]) - set(orden[h]):
            fila["metricas"][m] = relativo(series[h][m])
        hipotesis[h] = fila
    hipotesis["H2"]["metricas"]["cpu_namespace"]["unidades"] = "CPU-s por segundo"
    puntos, cal_final = puntos_cal(reg)
    hipotesis["H2"]["energia_modelada"] = energia_modelada(reposo, puntos, replicas, SEMILLA) if puntos else None
    hipotesis["H2"]["alfa"] = (alfa(puntos, replicas, SEMILLA) if puntos else None) or {"w_por_nucleo": None, "nota": "sin calibración en el registro"}

    modelos = {"carga": modelo(reg, True), "reposo": modelo(reg, False)}
    b0r = _leer_json(b0)
    efecto_copia = {"modelos": modelos, "aa_entre_copias_b0": ((b0r or {}).get("aa_entre_copias") or {}).get("bloques", {}).get("cpu_namespace")}

    def por(clave, valores, m="cpu_namespace"):
        return {str(v): relativo(serie_carga([e for e in carga if e[clave] == v], m)) for v in valores}

    df = [statistics.fmean(metricas(t)["cpu_frontend"] - metricas(c)["cpu_frontend"] for c, t in e["pares"]) for e in carga]
    dc = [statistics.fmean(metricas(t)["cpu_checkoutservice"] - metricas(c)["cpu_checkoutservice"] for c, t in e["pares"]) for e in carga]
    curr = [statistics.fmean(metricas(c)["cpu_currencyservice"] for c, _ in e["pares"]) for e in carga]
    subida = [a + b for a, b in zip(df, dc)]
    memoria_pods = {}
    for e in reposo:
        for c, t in e["pares"]:
            for clave, f in (("control", c), ("tratado", t)):
                for s, v in memoria_por_pod(f).items():
                    if v is not None:
                        memoria_pods.setdefault(s, {}).setdefault(clave, []).append(v / 2**20)
    b2r = _leer_json(b2_resultados)
    divisas_b2 = ((((b2r or {}).get("hipotesis") or {}).get("H2") or {}).get("metricas") or {}).get("cpu_namespace")
    h1_hl = hipotesis["H1"]["metricas"]["cpu_namespace"]["hl_relativo"]
    fraccion = None
    if divisas_b2 and divisas_b2.get("hl_relativo") is not None and h1_hl:
        fraccion = _r(1 - math.log1p(divisas_b2["hl_relativo"]) / math.log1p(h1_hl), 4)
    descriptivos = {
        "servicios": {s: relativo(serie_carga(carga, f"cpu_{s}")) for s in ("frontend", "checkoutservice", "recommendationservice", "emailservice", "paymentservice")},
        "balance": {"delta_frontend_us_por_viaje": absoluto(df, 1e6), "delta_checkoutservice_us_por_viaje": absoluto(dc, 1e6),
                    "delta_frontend_mas_checkoutservice_us_por_viaje": absoluto(subida, 1e6),
                    "cpu_currencyservice_control_us_por_viaje": _r(statistics.median(curr) * 1e6, 3) if curr else None},
        "memoria_por_pod_mib_reposo": {s: {k: _r(statistics.median(v), 2) for k, v in d.items()} for s, d in sorted(memoria_pods.items())},
        "por_nivel": por("nivel", NIVELES), "por_rotacion": por("rotacion", sorted({e["rotacion"] for e in carga})),
        "reposo_por_rotacion": {str(r): relativo(serie_reposo([e for e in reposo if e["rotacion"] == r], "cpu_namespace"))
                                for r in sorted({e["rotacion"] for e in reposo})},
        "b2_divisas_cpu_namespace": divisas_b2,
        "fraccion_del_ahorro_en_carga_no_explicada_por_b2_divisas": fraccion,
        "fraccion_nota": None if fraccion is not None else "falta b2Resultados.json o la estimación de H1",
    }
    return {
        "esquema": "b3/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloB3.md",
        "kernel": sorted({(p.get("valores") or {}).get("kernel") for p in reg["meta"].get("precondiciones") or []} - {None}),
        "ventanas": {"total": len(todas), "validas": sum(1 for f in todas if f.get("valid")),
                     "invalidas": sorted(f"{f.get('step_id')} {f['arm']}: {'; '.join(f.get('reasons') or [])}" for f in todas if not f.get("valid"))},
        "unidades": {"bloques_carga": len(carga), "por_nivel": {n: sum(1 for e in carga if e["nivel"] == n) for n in NIVELES},
                     "bloques_reposo": len(reposo), "pares_reposo": 2 * len(reposo), "descartados": descartados,
                     "repeticiones_usadas": [{"paso": e["paso"], "nivel": e["nivel"], "original": e["original"], "repeticion": e["bloque"]}
                                             for e in completos if e["original"] != e["bloque"]]},
        "calibracion": {"puntos": len(puntos), "final": cal_final},
        "censos": b2.censos(reg),
        "hipotesis": hipotesis, "p_principal": {h: _p(p) for h, p in ps.items()},
        "efecto_minimo_detectable_b0": ((b0r or {}).get("efecto_minimo_detectable") or {}).get("B3"),
        "efecto_copia": efecto_copia,
        "controles_negativos": {s: b2.tost(serie_carga(carga, f"cpu_{s}"), 0.02) for s in CONTROLES},
        "latencia_p95_no_inferioridad": b2.no_inferioridad(serie_carga(carga, "latencia_p95")),
        "tasa_lograda": b2.tost(serie_carga(carga, "tasa_lograda"), 0.02),
        "latencia_por_paso_p95": latencia_paso(carga, latencias),
        "latencia_por_paso_nota": None if latencias else f"falta {LATENCIAS}: la copia --versionar de los resúmenes del generador",
        "descriptivos": descriptivos,
    }


def latencia_paso(carga, latencias):
    if not latencias:
        return None
    por_paso = {}
    for e in carga:
        for c, t in e["pares"]:
            lc, lt = latencias.get(c.get("step_id")), latencias.get(t.get("step_id"))
            for paso in sorted(set(lc or {}) & set(lt or {})):
                if lc[paso].get("p95_s") and lt[paso].get("p95_s"):
                    por_paso.setdefault(paso, []).append(math.log(lt[paso]["p95_s"] / lc[paso]["p95_s"]))
    return {paso: relativo(ds) for paso, ds in por_paso.items()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--registros", default=str(SOLUCION))
    parser.add_argument("--salida", default=str(RESULTADOS))
    parser.add_argument("--replicas", type=int, default=REPLICAS)
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar, args.registros)))
    res = analizar(args.registros, args.replicas)
    texto = json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = Path(args.salida).read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    Path(args.salida).write_text(texto)
    print(json.dumps({"salida": args.salida, "p_principal": res["p_principal"],
                      **{h: res["hipotesis"][h]["metricas"][m] for h, m in (("H1", "cpu_namespace"), ("H2", "cpu_namespace"), ("H3", "memoria_anon"))}},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
