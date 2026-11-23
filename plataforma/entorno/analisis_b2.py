"""B2: análisis inscrito (protocoloB2.md §6) de R2 por lotes (`GetProducts`) por bandera en `ob-x`.

    python3 plataforma/entorno/analisis_b2.py --versionar DIR  # registro anonimizado y latencias por paso de DIR a documentacion/solucion, y b2Resultados.json
    python3 plataforma/entorno/analisis_b2.py                  # recalcula b2Resultados.json desde lo versionado
    python3 plataforma/entorno/analisis_b2.py --check          # comprueba que el archivo versionado coincide

Unidad: bloque × nivel con sus tres ventanas (`ref`, `lote`, `divisas`) válidas; un bloque incompleto se sustituye
por su repetición (`retry_of`) si esta está completa. Contrastes por unidad (§6.1): H1 = log(y_lote / y_ref) y
H2 = log(y_divisas / y_ref).

- Hodges–Lehmann con IC 95 % por los promedios de Walsh, como porcentaje (§6.2);
- prueba exacta por cambio de signo, unilateral (< 0) (§6.3). El cambio de signo es por unidad: estratificar por
  nivel no cambia la distribución de la suma (la misma observación de `analisis_e1.p_signo_estratificado`);
- Holm entre H1 y H2 sobre la métrica principal y, dentro de cada hipótesis, la jerarquía principal → energía →
  par al nivel de Holm con que rechazó la principal (§6.4); par de H1 = `frontend` + `productcatalogservice` +
  `checkoutservice`, de H2 = `frontend` + `checkoutservice` + `currencyservice`; instrucciones junto a cada una;
- controles negativos, TOST al 90 % ±2 % (§6.5): `cartservice`, `adservice` y `shippingservice` en los dos brazos;
  `currencyservice` con `lote`;
- no inferioridad de la latencia p95 del viaje (+5 %) y equivalencia de la tasa lograda (±2 %) (§6.6); latencia
  por paso descriptiva, de los resúmenes del generador que `--versionar` copia (`b2LatenciaPorPaso.json`);
- descriptivo (§6.7): CPU por viaje de cada servicio, balance `frontend` frente a `productcatalogservice`, efecto
  por nivel, CPU por llamada eliminada (con las llamadas por viaje de los contadores);
- sensibilidad (§6.8): log(y) ~ brazo + posición + bloque × nivel con todas las ventanas válidas; sin el primer bloque.
- censos con trazado (`censo-*`) y equivalencia funcional, tal como los registra el arnés.
"""

import argparse
import gzip
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno.analisis_e1 import anonimizar, leer, ols
from entorno.analisis_s2 import _p, _r, hl_ic, holm, p_signo
from entorno.analisis_s4 import absoluto, relativo

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "b2Resultados.json"
ORIGEN = "b2.json"
REGISTRO = "b2Registro.json.gz"
LATENCIAS = "b2LatenciaPorPaso.json"
B0 = SOLUCION / "b0Resultados.json"
BRAZOS = ("ref", "lote", "divisas")
NIVELES = ("L40", "L75")
SERVICIOS = ("frontend", "productcatalogservice", "checkoutservice", "currencyservice", "recommendationservice", "cartservice",
             "adservice", "shippingservice", "paymentservice", "emailservice", "redis-cart")
PARES = {"H1": ("frontend", "productcatalogservice", "checkoutservice"), "H2": ("frontend", "checkoutservice", "currencyservice")}
HIPOTESIS = {"H1": "lote", "H2": "divisas"}
CONTROLES = {"lote": ("cartservice", "adservice", "shippingservice", "currencyservice"), "divisas": ("cartservice", "adservice", "shippingservice")}
ALFA = 0.05


# Versionado ------------------------------------------------------------------------------------------

def ventanas_finales(registro):
    """{paso: fila} del último intento de cada paso de ventana."""
    return {sid: p["attempts"][-1] for sid, p in registro["steps"].items()
            if isinstance(p, dict) and p.get("type") == "window" and p.get("attempts")}


def latencias_por_paso(origen, registro):
    """{paso: latencia_por_paso} de los resúmenes del generador junto al registro (`<n>-viajes/<paso>.json`)."""
    out = {}
    for sid, f in sorted(ventanas_finales(registro).items()):
        candidatos = [Path(origen) / Path(f.get("generator_log") or "").parent.name / f"{sid}.json"]
        if f.get("generator_log"):
            candidatos.append(RAIZ / str(f["generator_log"]).replace(".jsonl.gz", ".json"))
        ruta = next((c for c in candidatos if c.is_file()), None)
        if ruta is not None:
            out[sid] = json.loads(ruta.read_text()).get("latencia_por_paso")
    return out


def versionar(origen, destino=SOLUCION, origen_nombre=ORIGEN, registro_nombre=REGISTRO, latencias_nombre=LATENCIAS):
    texto = (Path(origen) / origen_nombre).read_text()
    datos = gzip.compress(anonimizar(texto).encode(), compresslevel=9, mtime=0)
    (Path(destino) / registro_nombre).write_bytes(datos)
    lat = latencias_por_paso(origen, json.loads(texto))
    (Path(destino) / latencias_nombre).write_text(json.dumps(lat, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    return {registro_nombre: len(datos), latencias_nombre: len(lat)}


# Métricas y unidades ---------------------------------------------------------------------------------

def cpu_servicio(f, nombre):
    return ((f["counters"]["cpu"][f["namespace"]].get(nombre) or {}).get("cpu_s", 0.0))


def instrucciones_servicio(f, nombre):
    return (((f.get("perf") or {}).get("por_servicio") or {}).get(nombre) or {}).get("instructions", 0)


def llamadas_por_viaje(f):
    """Llamadas cliente por viaje de `frontend` y `checkoutservice` según los contadores (sin rec→pcat), o None."""
    dif = (f.get("structural") or {}).get("diferencias") or {}
    tablas = [(dif.get(n) or {}).get("por_pedido") for n in ("f_llamadas", "co_llamadas")]
    if any(t is None for t in tablas):
        return None
    return {f"{n}.{k}": v for n, t in zip(("f_llamadas", "co_llamadas"), tablas) for k, v in t.items()}


def metricas(f):
    viajes = f["journeys"]["orders_in_window"]
    out = {"cpu_namespace": f["counters"]["cpu"][f["namespace"]]["_total"]["cpu_s"] / viajes,
           "rapl_package": f["counters"]["rapl_j"]["package"] / viajes,
           "instrucciones_namespace": f["perf"]["por_pedido"]["_total"]["instructions"],
           "latencia_p95": f["journeys"]["journey_latency_p95_s"],
           "tasa_lograda": f["generator"]["rate_achieved_per_s"]}
    for s in SERVICIOS:
        out[f"cpu_{s}"] = cpu_servicio(f, s) / viajes
    for h, par in PARES.items():
        out[f"cpu_par_{h}"] = sum(cpu_servicio(f, s) for s in par) / viajes
        out[f"instrucciones_par_{h}"] = sum(instrucciones_servicio(f, s) for s in par) / viajes
    return out


def ventanas(registro):
    return list(ventanas_finales(registro).values())


def unidades(registro, brazos=BRAZOS):
    """(completas, descartadas): unidades bloque × nivel con todos sus brazos válidos; por (nivel, original), la primera completa."""
    grupos = {}
    for f in ventanas(registro):
        grupos.setdefault((f["level"], f["block"]), []).append(f)
    completas, incompletas, hechas = [], [], set()
    for (nivel, bloque), filas in sorted(grupos.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        por_brazo = {f["arm"]: f for f in filas if f.get("valid")}
        u = {"nivel": nivel, "bloque": bloque, "original": filas[0].get("retry_of") or bloque, "brazos": por_brazo, "validas": len(por_brazo)}
        if all(b in por_brazo for b in brazos) and (nivel, u["original"]) not in hechas:
            hechas.add((nivel, u["original"]))
            completas.append(u)
        else:
            incompletas.append(u)
    descartadas = [{"nivel": u["nivel"], "bloque": u["bloque"], "original": u["original"], "validas": u["validas"],
                    "sustituida": (u["nivel"], u["original"]) in hechas} for u in incompletas]
    return completas, descartadas


def lr(u, m, brazo, ref="ref"):
    return math.log(metricas(u["brazos"][brazo])[m] / metricas(u["brazos"][ref])[m])


def dif(u, m, brazo, ref="ref"):
    return metricas(u["brazos"][brazo])[m] - metricas(u["brazos"][ref])[m]


# Estadística -----------------------------------------------------------------------------------------

def tost(ds, margen):
    if len(ds) < 2 or hl_ic(ds, 0.90)[1] is None:
        return {"n": len(ds), "equivalente": None, "nota": "sin intervalo al 90 % con tan pocas unidades"}
    hl, bajo, alto = hl_ic(ds, 0.90)
    li, ls = math.log(1 - margen), math.log(1 + margen)
    return {"n": len(ds), "hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)], "margen": margen,
            "p_tost": [_p(p_signo(ds, "mayor", li)), _p(p_signo(ds, "menor", ls))], "equivalente": li <= bajo and alto <= ls}


def no_inferioridad(ds, margen=0.05):
    if len(ds) < 2 or hl_ic(ds, 0.90)[1] is None:
        return {"n": len(ds), "no_inferior": None, "nota": "sin intervalo al 90 % con tan pocas unidades"}
    hl, bajo, alto = hl_ic(ds, 0.90)
    return {"n": len(ds), "hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)],
            "margen": margen, "p": _p(p_signo(ds, "menor", math.log(1 + margen))), "no_inferior": math.exp(alto) - 1 <= margen}


def jerarquia(series, metricas_orden, nivel, cola="menor", rechaza_principal=None):
    """Contrasta en orden; cada métrica solo si la anterior rechazó al nivel dado.

    `rechaza_principal` es la decisión de Holm sobre la primera métrica: si el procedimiento se detuvo en una
    hipótesis con p menor, esta no rechaza aunque su p quede bajo su propio nivel.
    """
    out, sigue = {}, True
    for i, m in enumerate(metricas_orden):
        ds = series[m]
        p = p_signo(ds, cola) if ds else None
        rech = sigue and p is not None and p <= nivel and (i > 0 or rechaza_principal is not False)
        out[m] = dict(relativo(ds), p=_p(p) if p is not None else None, contrastada=sigue, rechaza=rech)
        sigue = rech
    return out


def modelo(registro, brazos=BRAZOS, metrica="cpu_namespace"):
    filas = [f for f in ventanas(registro) if f.get("valid") and f["arm"] in brazos]
    celdas = sorted({(f["level"], f["block"]) for f in filas})
    posiciones = sorted({f["position"] for f in filas})
    x, y = [], []
    for f in filas:
        fila = [1.0] + [1.0 if f["arm"] == b else 0.0 for b in brazos[1:]] + [1.0 if f["position"] == p else 0.0 for p in posiciones[1:]]
        fila += [1.0 if (f["level"], f["block"]) == c else 0.0 for c in celdas[1:]]
        x.append(fila)
        y.append(math.log(metricas(f)[metrica]))
    try:
        beta = ols(x, y)
    except (ValueError, IndexError) as exc:
        return {"ventanas": len(filas), "nota": f"modelo no estimable: {exc}"}
    return {"ventanas": len(filas), **{f"{b}_vs_{brazos[0]}": _r(math.exp(beta[i + 1]) - 1) for i, b in enumerate(brazos[1:])}}


# Censos y comprobaciones -------------------------------------------------------------------------------

def censos(registro, prefijo="censo"):
    """Resumen de cada paso de censo: admitidos, llamadas por viaje y por arista (trazas y contadores), errores."""
    out = {}
    for sid, p in registro["steps"].items():
        if not (sid.startswith(prefijo) and isinstance(p, dict) and p.get("type") == "census"):
            continue
        traza = p.get("traza") or {}
        out[sid] = {"ok": p.get("ok"), "variante": p.get("variante"), "viajes": p.get("viajes"), "admitidos": p.get("pedidos_admitidos"),
                    "llamadas_por_viaje_trazas": traza.get("llamadas_por_viaje"), "aristas_trazas": traza.get("aristas"),
                    "por_arista_trazas": traza.get("por_arista"), "llamadas_por_viaje_contadores": p.get("contador_llamadas_por_viaje"),
                    "truncado": p.get("truncado"), "jaeger_estable": p.get("jaeger_estable"), "errores": p.get("errores"),
                    "archivo_trazas": p.get("archivo_trazas"), "sha256_trazas": p.get("sha256_trazas")}
    return out


def comprobaciones(registro, ids):
    return {sid: ({"ok": p.get("ok"), "codigo": p.get("codigo")} if isinstance(p := registro["steps"].get(sid), dict) else None) for sid in ids}


def latencia_paso(completas, latencias, brazos=BRAZOS[1:], ref="ref"):
    """Por brazo y paso del viaje, HL e IC 95 % de log(p95_brazo / p95_ref) por unidad; None si no hay resúmenes."""
    if not latencias:
        return None
    out = {}
    for b in brazos:
        por_paso = {}
        for u in completas:
            la, lr_ = latencias.get(u["brazos"][b].get("step_id")), latencias.get(u["brazos"][ref].get("step_id"))
            if not la or not lr_:
                continue
            for paso in sorted(set(la) & set(lr_)):
                if la[paso].get("p95_s") and lr_[paso].get("p95_s"):
                    por_paso.setdefault(paso, []).append(math.log(la[paso]["p95_s"] / lr_[paso]["p95_s"]))
        out[b] = {paso: relativo(ds) for paso, ds in por_paso.items()}
    return out


# Análisis --------------------------------------------------------------------------------------------

def mediana(xs, n=6):
    xs = [x for x in xs if x is not None]
    return _r(statistics.median(xs), n) if xs else None


def descriptivos(completas):
    servicios = {}
    for s in SERVICIOS:
        m = f"cpu_{s}"
        servicios[s] = {"cpu_ms_por_viaje": {b: mediana([metricas(u["brazos"][b])[m] * 1000 for u in completas], 4) for b in BRAZOS},
                        **{f"{b}_vs_ref": dict(relativo([lr(u, m, b) for u in completas if metricas(u["brazos"]["ref"])[m] > 0 and metricas(u["brazos"][b])[m] > 0]),
                                               delta_ms=absoluto([dif(u, m, b) for u in completas], 1000.0)) for b in BRAZOS[1:]}}
    llamadas = {b: None for b in BRAZOS}
    for b in BRAZOS:
        totales = [sum(t.values()) for u in completas if (t := llamadas_por_viaje(u["brazos"][b])) is not None]
        llamadas[b] = mediana(totales, 3)
    por_llamada = {}
    for b in BRAZOS[1:]:
        eliminadas = None if llamadas["ref"] is None or llamadas[b] is None else llamadas["ref"] - llamadas[b]
        delta = absoluto([dif(u, "cpu_namespace", b) for u in completas], 1e6)
        por_llamada[b] = {"llamadas_eliminadas_por_viaje": _r(eliminadas, 3), "delta_cpu_us_por_viaje": delta,
                          "cpu_us_por_llamada_eliminada": _r(delta["hl"] / eliminadas, 3) if delta["hl"] is not None and eliminadas else None,
                          "nota": "llamadas de frontend y checkoutservice por los contadores (sin rec→pcat, que no cambia)"}
    # Balance de H1 (§7): optimización neta si el CPU de productcatalogservice no sube más que lo que baja el de frontend.
    df = [dif(u, "cpu_frontend", "lote") for u in completas]
    dp = [dif(u, "cpu_productcatalogservice", "lote") for u in completas]
    suma = [a + b for a, b in zip(df, dp)]
    hf, hp = absoluto(df, 1e6)["hl"], absoluto(dp, 1e6)["hl"]
    lectura = None
    if hf is not None and hp is not None:
        lectura = "neta" if hp <= max(0.0, -hf) else "desplazamiento"
    balance = {"delta_frontend_us_por_viaje": absoluto(df, 1e6), "delta_productcatalogservice_us_por_viaje": absoluto(dp, 1e6),
               "delta_suma_us_por_viaje": absoluto(suma, 1e6), "lectura": lectura,
               "criterio": "neta si el aumento de productcatalogservice no supera la bajada de frontend (estimaciones HL)"}
    por_nivel = {n: {b: relativo([lr(u, "cpu_namespace", b) for u in completas if u["nivel"] == n]) for b in BRAZOS[1:]} for n in NIVELES}
    manip = {b: {k: mediana([(llamadas_por_viaje(u["brazos"][b]) or {}).get(k) for u in completas], 3)
                 for k in sorted({k for u in completas for k in (llamadas_por_viaje(u["brazos"][b]) or {})})} for b in BRAZOS}
    return {"servicios": servicios, "llamadas_por_viaje_contadores": llamadas, "cpu_por_llamada_eliminada": por_llamada,
            "balance_lote": balance, "por_nivel": por_nivel, "manipulacion_por_ventana": manip,
            "cpu_namespace_ms_por_viaje": {n: {b: mediana([metricas(u["brazos"][b])["cpu_namespace"] * 1000 for u in completas if u["nivel"] == n], 4)
                                               for b in BRAZOS} for n in NIVELES}}


def efecto_minimo_b0(ruta=B0, campana="B2"):
    if not Path(ruta).is_file():
        return None
    return (json.loads(Path(ruta).read_text()).get("efecto_minimo_detectable") or {}).get(campana)


def analizar(directorio=SOLUCION):
    directorio = Path(directorio)
    reg = leer(directorio / REGISTRO)
    latencias = json.loads((directorio / LATENCIAS).read_text()) if (directorio / LATENCIAS).is_file() else None
    completas, descartadas = unidades(reg)
    todas = ventanas(reg)
    series = {h: {m: [lr(u, m, b) for u in completas] for m in ("cpu_namespace", "rapl_package", f"cpu_par_{h}", "instrucciones_namespace", f"instrucciones_par_{h}")}
              for h, b in HIPOTESIS.items()}
    ps = {h: p_signo(series[h]["cpu_namespace"], "menor") if completas else 1.0 for h in HIPOTESIS}
    decision = holm(ps)
    hipotesis = {}
    for h, b in HIPOTESIS.items():
        rechaza, nivel = decision[h]
        fila = {"contraste": f"log({b}/ref)", "cola": "menor", "nivel_holm": _r(nivel),
                "metricas": jerarquia(series[h], ("cpu_namespace", "rapl_package", f"cpu_par_{h}"), nivel, rechaza_principal=rechaza)}
        for m in ("instrucciones_namespace", f"instrucciones_par_{h}"):
            fila["metricas"][m] = relativo(series[h][m])
        hipotesis[h] = fila
    controles = {f"cpu_{s}_{b}": tost([lr(u, f"cpu_{s}", b) for u in completas], 0.02) for b, ss in CONTROLES.items() for s in ss}
    sin_primero = [u for u in completas if u["original"] != 1]
    mde = efecto_minimo_b0()
    return {
        "esquema": "b2/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloB2.md",
        "kernel": sorted({(p.get("valores") or {}).get("kernel") for p in reg["meta"].get("precondiciones") or []} - {None}),
        "ventanas": {"total": len(todas), "validas": sum(1 for f in todas if f.get("valid")),
                     "invalidas": sorted(f"{f.get('step_id')} {f['arm']}: {'; '.join(f.get('reasons') or [])}" for f in todas if not f.get("valid"))},
        "unidades": {"completas": len(completas), "por_nivel": {n: sum(1 for u in completas if u["nivel"] == n) for n in NIVELES},
                     "descartadas": descartadas,
                     "repeticiones_usadas": [{"nivel": u["nivel"], "original": u["original"], "repeticion": u["bloque"]} for u in completas if u["original"] != u["bloque"]]},
        "censos": censos(reg), "equivalencia_funcional": comprobaciones(reg, ("equivalencia",)),
        "hipotesis": hipotesis, "p_principal": {h: _p(p) for h, p in ps.items()},
        "efecto_minimo_detectable_b0": mde,
        "controles_negativos": controles,
        "latencia_p95_no_inferioridad": {b: no_inferioridad([lr(u, "latencia_p95", b) for u in completas]) for b in BRAZOS[1:]},
        "tasa_lograda": {b: tost([lr(u, "tasa_lograda", b) for u in completas], 0.02) for b in BRAZOS[1:]},
        "latencia_por_paso_p95": latencia_paso(completas, latencias),
        "latencia_por_paso_nota": None if latencias else f"falta {LATENCIAS}: el registro de ventana no guarda la latencia por paso; la copia --versionar de los resúmenes del generador",
        "descriptivos": descriptivos(completas),
        "sensibilidad": {"modelo": modelo(reg),
                         "sin_primer_bloque": {b: relativo([lr(u, "cpu_namespace", b) for u in sin_primero]) for b in BRAZOS[1:]}},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--registros", default=str(SOLUCION))
    parser.add_argument("--salida", default=str(RESULTADOS))
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar, args.registros)))
    res = analizar(args.registros)
    texto = json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = Path(args.salida).read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    Path(args.salida).write_text(texto)
    print(json.dumps({"salida": args.salida, "p_principal": res["p_principal"],
                      "H1": res["hipotesis"]["H1"]["metricas"]["cpu_namespace"], "H2": res["hipotesis"]["H2"]["metricas"]["cpu_namespace"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
