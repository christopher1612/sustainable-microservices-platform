"""E1: análisis inscrito (protocoloE1.md §6) de la equivalencia de la imagen con banderas por defecto.

    python3 plataforma/entorno/analisis_e1.py                 # escribe documentacion/solucion/e1Resultados.json
    python3 plataforma/entorno/analisis_e1.py --check         # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_e1.py --versionar DIR # copia los registros de DIR (anonimizados) a documentacion/solucion

Unidad de análisis: el bloque (nivel × número de bloque, cuatro ventanas ABBA o BAAB). Un bloque con alguna ventana
inválida se sustituye por su repetición (`retry_of`) si esta está completa. Por bloque, d = log(media_B / media_A)
de las dos ventanas de cada brazo. Para cada métrica:

- estimador de Hodges–Lehmann (mediana de los promedios de Walsh de los d) y su intervalo al 90 % por los
  promedios de Walsh con el valor crítico exacto del rango con signo de Wilcoxon;
- TOST con margen ±m: las dos pruebas unilaterales de aleatorización por cambio de signo de la suma de
  d ∓ log(1 ± m), estratificadas por nivel y orientación (enumeración exacta);
- veredicto: equivalencia si el intervalo al 90 % queda dentro de [log(1 − m), log(1 + m)].

Principal: CPU del espacio de nombres activo por pedido, m = 1 %. Secundarias (m = 1 %): CPU por pedido de `orders`,
`user` y del par, RAPL `package` por pedido, instrucciones por pedido del espacio de nombres y del par. No
inferioridad de la latencia p95 del viaje (cota superior ≤ +5 %) y equivalencia de la tasa lograda (±2 %). Efecto
de copia (diferencia media de d entre orientaciones) y sensibilidad: sin el primer bloque tras cada rotación, y
un modelo log(y) ~ brazo + posición + copia + bloque sobre todas las ventanas válidas.
"""

import argparse
import gzip
import itertools
import json
import math
import re
import statistics
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "e1Resultados.json"
REGISTROS = {"e1": "e1Registro.json.gz", "e1-intento1": "e1RegistroIntento1.json.gz"}
MARGEN = 0.01


def _r(x, n=6):
    return round(x, n) if isinstance(x, float) else x


def leer(ruta):
    ruta = Path(ruta)
    datos = gzip.decompress(ruta.read_bytes()) if ruta.suffix == ".gz" else ruta.read_bytes()
    return json.loads(datos)


def anonimizar(texto):
    texto = re.sub(r'"comm": ?"[^"]*"', lambda m: m.group(0).split(":")[0] + ': "ajeno"', texto)
    # El mensaje de la precondición de procesos ajenos también los nombra: «por encima del límite: nombre(pid) 0.72».
    return re.sub(r"(por encima del l(?:í|\\u00ed)mite: )([^\"]*)", lambda m: m.group(1) + re.sub(r"[^\s,;()]+\((\d+)\)", r"ajeno(\1)", m.group(2)), texto)


def versionar(origen, destino=SOLUCION):
    salida = {}
    for nombre, archivo in REGISTROS.items():
        datos = gzip.compress(anonimizar((Path(origen) / f"{nombre}.json").read_text()).encode(), compresslevel=9, mtime=0)
        (Path(destino) / archivo).write_bytes(datos)
        salida[nombre] = len(datos)
    return salida


# Métricas por ventana ------------------------------------------------------------------------------

def metricas(f):
    ns = f["namespace"]
    pedidos = f["journeys"]["orders_in_window"]
    cpu = f["counters"]["cpu"][ns]
    perf = (f.get("perf") or {}).get("por_servicio") or {}
    par_instr = sum((perf.get(s) or {}).get("instructions", 0) for s in ("orders", "user"))
    return {
        "cpu_namespace": cpu["_total"]["cpu_s"] / pedidos,
        "cpu_orders": cpu["orders"]["cpu_s"] / pedidos,
        "cpu_user": cpu["user"]["cpu_s"] / pedidos,
        "cpu_par": (cpu["orders"]["cpu_s"] + cpu["user"]["cpu_s"]) / pedidos,
        "rapl_package": f["counters"]["rapl_j"]["package"] / pedidos,
        "instrucciones_namespace": f["perf"]["por_pedido"]["_total"]["instructions"],
        "instrucciones_par": par_instr / pedidos,
        "latencia_p95": f["journeys"]["journey_latency_p95_s"],
        "tasa_lograda": f["generator"]["rate_achieved_per_s"],
    }


def ventanas(registro):
    """Filas finales de las ventanas, con `_paso` (el paso de bloques que las produjo: p1…p5)."""
    return [dict(p["attempts"][-1], _paso=sid.split("-")[0]) for sid, p in registro["steps"].items()
            if isinstance(p, dict) and p.get("type") == "window"]


def orientacion(filas, copia_a="ss-a"):
    a = next(f for f in filas if f["arm"] == "A")
    return "AB" if a["namespace"] == copia_a else "BA"


def bloques(registro, copia_a="ss-a"):
    """[{nivel, bloque, original, orientacion, a, b}] de los bloques completos (originales o su repetición)."""
    # Las repeticiones se numeran dentro de cada periodo (paso de bloques), así que dos periodos pueden dar el
    # mismo número a repeticiones distintas: el bloque se identifica por (paso, nivel, número).
    grupos = {}
    for f in ventanas(registro):
        grupos.setdefault((f["_paso"], f["level"], f["block"]), []).append(f)
    completos, incompletos = [], []
    for (_, nivel, bloque), filas in sorted(grupos.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
        validas = [f for f in filas if f.get("valid")]
        a = [f for f in validas if f["arm"] == "A"]
        b = [f for f in validas if f["arm"] == "B"]
        original = filas[0].get("retry_of") or bloque
        entrada = {"nivel": nivel, "bloque": bloque, "original": original, "orientacion": orientacion(filas, copia_a), "paso": filas[0]["_paso"],
                   "fase": filas[0].get("phase"), "a": a, "b": b}
        (completos if len(a) == 2 and len(b) == 2 else incompletos).append(entrada)
    hechos = {(e["nivel"], e["original"]) for e in completos}
    return completos, [e for e in incompletos if (e["nivel"], e["original"]) not in hechos], incompletos


def diferencias(completos, metrica, metricas=metricas):
    out = []
    for e in completos:
        ma = statistics.fmean(metricas(f)[metrica] for f in e["a"])
        mb = statistics.fmean(metricas(f)[metrica] for f in e["b"])
        out.append({"nivel": e["nivel"], "bloque": e["bloque"], "original": e["original"], "orientacion": e["orientacion"], "a": ma, "b": mb, "d": math.log(mb / ma)})
    return out


# Estadística ---------------------------------------------------------------------------------------

def walsh(ds):
    return sorted((ds[i] + ds[j]) / 2 for i in range(len(ds)) for j in range(i, len(ds)))


def critico_wilcoxon(n, alfa_una_cola):
    """Mayor k tal que P(W+ ≤ k) ≤ alfa bajo H0 (distribución exacta del rango con signo)."""
    total = n * (n + 1) // 2
    cuentas = [0] * (total + 1)
    cuentas[0] = 1
    for r in range(1, n + 1):
        for s in range(total, r - 1, -1):
            cuentas[s] += cuentas[s - r]
    acumulado, k = 0, -1
    for s in range(total + 1):
        acumulado += cuentas[s]
        if acumulado / 2**n <= alfa_una_cola:
            k = s
        else:
            break
    return k


def hodges_lehmann(ds, confianza=0.90):
    w = walsh(ds)
    hl = statistics.median(w)
    k = critico_wilcoxon(len(ds), (1 - confianza) / 2)
    if k < 0:
        return hl, None, None
    return hl, w[k], w[len(w) - 1 - k]


def p_signo_estratificado(filas, desplazamiento, cola):
    """p unilateral de la prueba de aleatorización por cambio de signo de Σ(d − desplazamiento), por estratos.

    `cola` = "mayor": H1 media > desplazamiento; "menor": H1 media < desplazamiento. El cambio de signo es por
    bloque; la estratificación (nivel × orientación) no cambia la distribución de la suma con signo libre por
    bloque, pero se conserva para seguir el protocolo y el registro de los estratos.
    """
    x = [f["d"] - desplazamiento for f in filas]
    observado = sum(x)
    n, cuenta = len(x), 0
    for signos in itertools.product((1, -1), repeat=n):
        s = sum(si * abs(xi) for si, xi in zip(signos, x))
        if (cola == "mayor" and s >= observado - 1e-15) or (cola == "menor" and s <= observado + 1e-15):
            cuenta += 1
    return cuenta / 2**n


def equivalencia(filas, margen=MARGEN):
    ds = [f["d"] for f in filas]
    hl, bajo, alto = hodges_lehmann(ds)
    li, ls = math.log(1 - margen), math.log(1 + margen)
    p_inf = p_signo_estratificado(filas, li, "mayor")
    p_sup = p_signo_estratificado(filas, ls, "menor")
    return {
        "n_bloques": len(ds), "hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)] if bajo is not None else None,
        "margen": margen, "p_tost": [_r(p_inf), _r(p_sup)], "equivalente": bajo is not None and li <= bajo and alto <= ls,
    }


def no_inferioridad(filas, margen=0.05):
    ds = [f["d"] for f in filas]
    hl, bajo, alto = hodges_lehmann(ds)
    return {"hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)],
            "margen": margen, "no_inferior": math.exp(alto) - 1 <= margen}


def ols(xs, ys):
    """Mínimos cuadrados por ecuaciones normales (Gauss–Jordan); devuelve los coeficientes."""
    k = len(xs[0])
    a = [[sum(x[i] * x[j] for x in xs) for j in range(k)] + [sum(x[i] * y for x, y in zip(xs, ys))] for i in range(k)]
    for c in range(k):
        piv = max(range(c, k), key=lambda r: abs(a[r][c]))
        a[c], a[piv] = a[piv], a[c]
        if abs(a[c][c]) < 1e-12:
            raise ValueError("matriz singular")
        for r in range(k):
            if r != c:
                factor = a[r][c] / a[c][c]
                a[r] = [vr - factor * vc for vr, vc in zip(a[r], a[c])]
    return [a[i][k] / a[i][i] for i in range(k)]


def modelo_sensibilidad(registro, metrica="cpu_namespace", copia_b="ss-b", metricas=metricas):
    filas = [f for f in ventanas(registro) if f.get("valid")]
    bloques_id = sorted({(f["_paso"], f["level"], f["block"]) for f in filas})
    x, y = [], []
    for f in filas:
        fila = [1.0, 1.0 if f["arm"] == "B" else 0.0, 1.0 if f["namespace"] == copia_b else 0.0]
        fila += [1.0 if f["position"] == p else 0.0 for p in (2, 3, 4)]
        fila += [1.0 if (f["_paso"], f["level"], f["block"]) == b else 0.0 for b in bloques_id[1:]]
        x.append(fila)
        y.append(math.log(metricas(f)[metrica]))
    beta = ols(x, y)
    return {"ventanas": len(filas), "efecto_brazo_relativo": _r(math.exp(beta[1]) - 1), "efecto_copia_ssb_relativo": _r(math.exp(beta[2]) - 1)}


# Análisis --------------------------------------------------------------------------------------------

SECUNDARIAS = ("cpu_orders", "cpu_user", "cpu_par", "rapl_package", "instrucciones_namespace", "instrucciones_par")


def analizar(directorio=SOLUCION):
    directorio = Path(directorio)
    reg = leer(directorio / REGISTROS["e1"])
    intento1 = leer(directorio / REGISTROS["e1-intento1"])
    completos, sin_sustituto, incompletos = bloques(reg)
    principal = diferencias(completos, "cpu_namespace")
    todas = ventanas(reg)
    sin_primero = [d for d in principal if d["original"] not in (1, 3, 5, 7, 9)]
    por_orientacion = {o: statistics.fmean(d["d"] for d in principal if d["orientacion"] == o) for o in ("AB", "BA")}
    return {
        "esquema": "e1/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloE1.md",
        "ventanas": {"total": len(todas), "validas": sum(1 for f in todas if f.get("valid")),
                     "invalidas": {f.get("step_id") or f"{f['level']}-b{f['block']}-{f['position']}": f["reasons"] for f in todas if not f.get("valid")}},
        "bloques": {"completos": len(completos), "incompletos_sin_repeticion_completa": [(e["nivel"], e["bloque"]) for e in sin_sustituto],
                    "incompletos": [{"nivel": e["nivel"], "bloque": e["bloque"], "paso": e["paso"]} for e in incompletos],
                    "sustituidos_por_repeticion": [{"nivel": e["nivel"], "original": e["original"], "repeticion": e["bloque"]} for e in completos if e["original"] != e["bloque"]],
                    "estratos": {f"{n}-{o}": sum(1 for e in completos if e["nivel"] == n and e["orientacion"] == o) for n in ("L40", "L75") for o in ("AB", "BA")}},
        "principal": dict(equivalencia(principal), por_bloque=[{k: _r(v) for k, v in d.items()} for d in principal]),
        "por_nivel": {n: equivalencia([d for d in principal if d["nivel"] == n]) for n in ("L40", "L75")},
        "secundarias": {m: equivalencia(diferencias(completos, m)) for m in SECUNDARIAS},
        "latencia_p95_no_inferioridad": no_inferioridad(diferencias(completos, "latencia_p95")),
        "tasa_lograda": equivalencia(diferencias(completos, "tasa_lograda"), 0.02),
        "efecto_copia": {"media_d_AB": _r(por_orientacion["AB"]), "media_d_BA": _r(por_orientacion["BA"]),
                         "diferencia": _r(por_orientacion["AB"] - por_orientacion["BA"])},
        "sensibilidad": {"sin_primer_bloque_tras_rotacion": equivalencia(sin_primero), "modelo": modelo_sensibilidad(reg)},
        "intento1": {"ventanas": len(ventanas(intento1)), "validas": sum(1 for f in ventanas(intento1) if f.get("valid"))},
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
