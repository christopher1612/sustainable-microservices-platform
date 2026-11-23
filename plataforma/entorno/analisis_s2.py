"""S2: análisis inscrito (protocoloS2.md §6) de R2 descompuesto, factorial 2 × 2 por bandera en una sola copia.

    python3 plataforma/entorno/analisis_s2.py                 # escribe documentacion/solucion/s2Resultados.json
    python3 plataforma/entorno/analisis_s2.py --check         # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_s2.py --versionar DIR # copia el registro de DIR (anonimizado) a documentacion/solucion

Unidad: bloque × nivel con sus cuatro ventanas (`ref`, `ld`, `r2`, `r2ld`) válidas; un bloque incompleto se
sustituye por su repetición (`retry_of`) si esta está completa. Contrastes por unidad (§6.1):

- agregación: ½ [log(y_r2 / y_ref) + log(y_r2ld / y_ld)];
- corrección: ½ [log(y_ld / y_ref) + log(y_r2ld / y_r2)];
- interacción: log y_r2ld − log y_r2 − log y_ld + log y_ref;
- efecto simple de la agregación: log(y_r2 / y_ref).

Estimador de Hodges–Lehmann con su intervalo al 95 % por los promedios de Walsh; prueba de aleatorización por
cambio de signo de la suma de los contrastes (exacta, por partición en dos mitades), unilateral en la dirección
predicha para H1, H2 y H4 y bilateral para H3; Holm entre H1–H4 sobre la métrica principal y, dentro de cada
hipótesis rechazada, la jerarquía principal → energía → par al mismo nivel de Holm. Controles negativos (TOST
al 90 %, ±2 %), no inferioridad de la latencia p95 (+5 %), equivalencia de la tasa lograda (±2 %),
descomposición por servicio, efectos por nivel y sensibilidad (modelo con todas las ventanas válidas y sin el
primer bloque).
"""

import argparse
import bisect
import gzip
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno.analisis_e1 import anonimizar, critico_wilcoxon, leer, ols, walsh

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "s2Resultados.json"
REGISTRO = "s2Registro.json.gz"
BRAZOS = ("ref", "ld", "r2", "r2ld")
HIPOTESIS = {"H1": ("agregacion", "menor"), "H2": ("correccion", "menor"), "H3": ("interaccion", "bilateral"), "H4": ("simple_agregacion", "menor")}
JERARQUIA = ("cpu_namespace", "rapl_package", "cpu_par")
ALFA = 0.05


def _r(x, n=6):
    return round(x, n) if isinstance(x, float) else x


def _p(x):
    """Un valor p con tres cifras significativas (el mínimo exacto con 22 unidades es 2^-22 ≈ 2,4·10⁻⁷)."""
    return float(f"{x:.3g}")


def versionar(origen, destino=SOLUCION):
    datos = gzip.compress(anonimizar((Path(origen) / "s2.json").read_text()).encode(), compresslevel=9, mtime=0)
    (Path(destino) / REGISTRO).write_bytes(datos)
    return {REGISTRO: len(datos)}


# Métricas por ventana ------------------------------------------------------------------------------

def metricas(f):
    ns = f["namespace"]
    pedidos = f["journeys"]["orders_in_window"]
    cpu = f["counters"]["cpu"][ns]
    perf = (f.get("perf") or {}).get("por_servicio") or {}

    def servicio(nombre):
        return (cpu.get(nombre) or {}).get("cpu_s", 0.0) / pedidos

    return {
        "cpu_namespace": cpu["_total"]["cpu_s"] / pedidos,
        "rapl_package": f["counters"]["rapl_j"]["package"] / pedidos,
        "cpu_par": servicio("orders") + servicio("user"),
        "instrucciones_namespace": f["perf"]["por_pedido"]["_total"]["instructions"],
        "instrucciones_par": sum((perf.get(s) or {}).get("instructions", 0) for s in ("orders", "user")) / pedidos,
        "cpu_orders": servicio("orders"), "cpu_user": servicio("user"), "cpu_user_db": servicio("user-db"), "cpu_front_end": servicio("front-end"),
        "latencia_p95": f["journeys"]["journey_latency_p95_s"],
        "tasa_lograda": f["generator"]["rate_achieved_per_s"],
    }


def ventanas(registro):
    return [p["attempts"][-1] for p in registro["steps"].values() if isinstance(p, dict) and p.get("type") == "window"]


def unidades(registro):
    """(completas, descartadas): unidades bloque × nivel con sus cuatro brazos válidos (originales o repetición)."""
    grupos = {}
    for f in ventanas(registro):
        grupos.setdefault((f["level"], f["block"]), []).append(f)
    completas, incompletas = [], []
    for (nivel, bloque), filas in sorted(grupos.items()):
        por_brazo = {f["arm"]: f for f in filas if f.get("valid")}
        entrada = {"nivel": nivel, "bloque": bloque, "original": filas[0].get("retry_of") or bloque, "brazos": por_brazo,
                   "validas": len(por_brazo)}
        (completas if all(b in por_brazo for b in BRAZOS) else incompletas).append(entrada)
    hechas = {(u["nivel"], u["original"]) for u in completas}
    descartadas = [{"nivel": u["nivel"], "bloque": u["bloque"], "original": u["original"], "validas": u["validas"]} for u in incompletas]
    return completas, descartadas, hechas


def contrastes(u, metrica):
    y = {b: math.log(metricas(u["brazos"][b])[metrica]) for b in BRAZOS}
    return {
        "agregacion": 0.5 * ((y["r2"] - y["ref"]) + (y["r2ld"] - y["ld"])),
        "correccion": 0.5 * ((y["ld"] - y["ref"]) + (y["r2ld"] - y["r2"])),
        "interaccion": y["r2ld"] - y["r2"] - y["ld"] + y["ref"],
        "simple_agregacion": y["r2"] - y["ref"],
        "ld_vs_ref": y["ld"] - y["ref"], "r2ld_vs_ref": y["r2ld"] - y["ref"],
    }


# Estadística ---------------------------------------------------------------------------------------

def hl_ic(ds, confianza):
    w = walsh(ds)
    k = critico_wilcoxon(len(ds), (1 - confianza) / 2)
    return statistics.median(w), (w[k] if k >= 0 else None), (w[len(w) - 1 - k] if k >= 0 else None)


def _sumas(xs):
    sumas = [0.0]
    for x in xs:
        sumas = [s + x for s in sumas] + [s - x for s in sumas]
    return sorted(sumas)


def p_signo(ds, cola, desplazamiento=0.0):
    """p exacto de la prueba por cambio de signo de Σ(d − desplazamiento): «menor», «mayor» o «bilateral»."""
    x = [abs(d - desplazamiento) for d in ds]
    obs = sum(d - desplazamiento for d in ds)
    mitad = len(x) // 2
    izq, der = _sumas(x[:mitad]), _sumas(x[mitad:])
    total = len(izq) * len(der)
    eps = 1e-12

    def cuenta_menor_igual(v):
        return sum(bisect.bisect_right(der, v - s + eps) for s in izq)

    if cola == "menor":
        return cuenta_menor_igual(obs) / total
    if cola == "mayor":
        return cuenta_menor_igual(-obs) / total  # simetría de la distribución
    return min(1.0, 2 * min(cuenta_menor_igual(obs), cuenta_menor_igual(-obs)) / total)


def resumen(ds, confianza=0.95):
    hl, bajo, alto = hl_ic(ds, confianza)
    return {"n": len(ds), "hl_relativo": _r(math.exp(hl) - 1), f"ic{int(confianza * 100)}_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)]}


def tost(ds, margen):
    hl, bajo, alto = hl_ic(ds, 0.90)
    li, ls = math.log(1 - margen), math.log(1 + margen)
    return {"hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)], "margen": margen,
            "p_tost": [_p(p_signo(ds, "mayor", li)), _p(p_signo(ds, "menor", ls))], "equivalente": li <= bajo and alto <= ls}


def holm(ps, alfa=ALFA):
    """{nombre: (rechaza, nivel)} por Holm: el k-ésimo p más pequeño se compara con α / (m − k + 1)."""
    orden = sorted(ps, key=lambda k: ps[k])
    out, sigue = {}, True
    for i, nombre in enumerate(orden):
        nivel = alfa / (len(orden) - i)
        rechaza = sigue and ps[nombre] <= nivel
        sigue = sigue and rechaza
        out[nombre] = (rechaza, nivel)
    return out


def modelo(registro, metrica="cpu_namespace"):
    filas = [f for f in ventanas(registro) if f.get("valid")]
    celdas = sorted({(f["level"], f["block"]) for f in filas})
    x, y = [], []
    for f in filas:
        fila = [1.0] + [1.0 if f["arm"] == b else 0.0 for b in BRAZOS[1:]] + [1.0 if f["position"] == p else 0.0 for p in (2, 3, 4)]
        fila += [1.0 if (f["level"], f["block"]) == c else 0.0 for c in celdas[1:]]
        x.append(fila)
        y.append(math.log(metricas(f)[metrica]))
    beta = ols(x, y)
    return {"ventanas": len(filas), **{f"{b}_vs_ref": _r(math.exp(beta[i + 1]) - 1) for i, b in enumerate(BRAZOS[1:])}}


# Análisis --------------------------------------------------------------------------------------------

def bloque_principal(completas, metrica):
    return [contrastes(u, metrica) for u in completas]


def analizar(directorio=SOLUCION):
    reg = leer(Path(directorio) / REGISTRO)
    completas, descartadas, _ = unidades(reg)
    todas = ventanas(reg)
    por_metrica = {m: bloque_principal(completas, m) for m in JERARQUIA + ("instrucciones_namespace", "instrucciones_par")}
    principal = por_metrica["cpu_namespace"]
    ps = {h: p_signo([c[contraste] for c in principal], cola) for h, (contraste, cola) in HIPOTESIS.items()}
    decision = holm(ps)
    hipotesis = {}
    for h, (contraste, cola) in HIPOTESIS.items():
        rechaza, nivel = decision[h]
        fila = {"contraste": contraste, "cola": cola, "nivel_holm": _r(nivel), "metricas": {}}
        sigue = True
        for i, m in enumerate(JERARQUIA):
            ds = [c[contraste] for c in por_metrica[m]]
            p = p_signo(ds, cola)
            contrastada = sigue
            rech = contrastada and p <= nivel and (i > 0 or rechaza)
            fila["metricas"][m] = dict(resumen(ds), p=_p(p), contrastada=contrastada, rechaza=rech)
            sigue = rech
        for m in ("instrucciones_namespace", "instrucciones_par"):
            fila["metricas"][m] = resumen([c[contraste] for c in por_metrica[m]])
        hipotesis[h] = fila
    controles = {
        "front_end_agregacion": tost([c["agregacion"] for c in bloque_principal(completas, "cpu_front_end")], 0.02),
        "front_end_correccion": tost([c["correccion"] for c in bloque_principal(completas, "cpu_front_end")], 0.02),
        "orders_correccion": tost([c["correccion"] for c in bloque_principal(completas, "cpu_orders")], 0.02),
    }
    latencia, tasa = {}, {}
    for brazo in BRAZOS[1:]:
        lat = [math.log(metricas(u["brazos"][brazo])["latencia_p95"] / metricas(u["brazos"]["ref"])["latencia_p95"]) for u in completas]
        hl, bajo, alto = hl_ic(lat, 0.90)
        latencia[brazo] = {"hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)],
                           "margen": 0.05, "no_inferior": math.exp(alto) - 1 <= 0.05}
        tasa[brazo] = tost([math.log(metricas(u["brazos"][brazo])["tasa_lograda"] / metricas(u["brazos"]["ref"])["tasa_lograda"]) for u in completas], 0.02)
    servicios = {}
    for m in ("cpu_orders", "cpu_user", "cpu_user_db", "cpu_front_end"):
        cs = bloque_principal(completas, m)
        servicios[m] = {k: resumen([c[k] for c in cs]) for k in ("agregacion", "correccion", "interaccion", "r2ld_vs_ref")}
    total = statistics.median([c["r2ld_vs_ref"] for c in principal])
    fraccion = {k: _r(statistics.median([c[k] for c in principal]) / total) for k in ("agregacion", "correccion")} if total else None
    por_nivel = {n: {k: resumen([c[k] for c, u in zip(principal, completas) if u["nivel"] == n]) for k in ("agregacion", "correccion", "interaccion", "simple_agregacion")}
                 for n in ("L40", "L75")}
    sin_primero = [c for c, u in zip(principal, completas) if u["original"] != 1]
    manipulacion = {}
    for b in BRAZOS:
        filas = [u["brazos"][b] for u in completas]
        manipulacion[b] = {
            "peticiones_user_por_pedido": _r(statistics.median((f["structural"]["diferencias"]["user_peticiones_total"]["por_pedido"] or {}).get("total", 0) for f in filas), 4),
            "consultas_user_db_por_pedido": {k: _r(statistics.median((f["structural"]["diferencias"]["user_db"]["por_pedido"] or {}).get(k, 0) for f in filas), 4)
                                             for k in ("customers", "addresses", "cards")},
        }
    return {
        "esquema": "s2/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloS2.md",
        "ventanas": {"total": len(todas), "validas": sum(1 for f in todas if f.get("valid")),
                     "invalidas": sorted(f"{f['level']}-b{f['block']}-{f['position']} {f['arm']}: {'; '.join(f['reasons'])}" for f in todas if not f.get("valid"))},
        "unidades": {"completas": len(completas), "por_nivel": {n: sum(1 for u in completas if u["nivel"] == n) for n in ("L40", "L75")},
                     "descartadas": descartadas,
                     "repeticiones_usadas": [{"nivel": u["nivel"], "original": u["original"], "repeticion": u["bloque"]} for u in completas if u["original"] != u["bloque"]]},
        "hipotesis": hipotesis, "p_principal": {h: _p(p) for h, p in ps.items()},
        "controles_negativos": controles, "latencia_p95_no_inferioridad": latencia, "tasa_lograda": tasa,
        "descomposicion": {"servicios": servicios, "fraccion_de_r2ld_vs_ref": fraccion, "por_nivel": por_nivel},
        "manipulacion_por_ventana": manipulacion,
        "sensibilidad": {"modelo": modelo(reg), "sin_primer_bloque": {k: resumen([c[k] for c in sin_primero]) for k in ("agregacion", "correccion", "interaccion", "simple_agregacion")}},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--registros", default=str(SOLUCION))
    parser.add_argument("--salida", default=str(RESULTADOS))
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar)))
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
