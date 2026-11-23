"""S5: análisis inscrito (protocoloS5.md §6) de R5, caché del front-end a `catalogue`, por bandera en una copia.

    python3 plataforma/entorno/analisis_s5.py                 # escribe documentacion/solucion/s5Resultados.json
    python3 plataforma/entorno/analisis_s5.py --check         # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_s5.py --versionar DIR # copia el registro de DIR (anonimizado) a documentacion/solucion

Unidad: bloque × nivel con sus dos ventanas (`sin`, `cache`) válidas. Contraste log(y_cache / y_sin);
Hodges–Lehmann con IC 95 % por los promedios de Walsh; prueba exacta por cambio de signo, unilateral (H1 < 0),
con la jerarquía principal → energía → par (front-end + catalogue). H2: no inferioridad de la latencia p95
(+5 %, intervalo al 90 %); tasa lograda (±2 %). Controles negativos (TOST al 90 %, ±2 %): `orders`, `user` y
`carts`. Descriptivos: servicios, niveles, memoria del front-end, llamadas a `catalogue` por pedido y contadores
de la caché. Sensibilidad: modelo con todas las ventanas válidas y sin el primer bloque.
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
from entorno.analisis_s2 import _p, _r, hl_ic, p_signo

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "s5Resultados.json"
REGISTRO = "s5Registro.json.gz"
JERARQUIA = ("cpu_namespace", "rapl_package", "cpu_par")


def versionar(origen, destino=SOLUCION):
    datos = gzip.compress(anonimizar((Path(origen) / "s5.json").read_text()).encode(), compresslevel=9, mtime=0)
    (Path(destino) / REGISTRO).write_bytes(datos)
    return {REGISTRO: len(datos)}


def metricas(f):
    ns = f["namespace"]
    pedidos = f["journeys"]["orders_in_window"]
    cpu = f["counters"]["cpu"][ns]

    def servicio(nombre):
        return (cpu.get(nombre) or {}).get("cpu_s", 0.0) / pedidos

    memoria = next((p["memoria"] for p in (f.get("lecturas") or {}).get("pods", {}).values() if p.get("servicio") == "front-end"), {})
    muestras = [b for _, b in memoria.get("muestras_current") or []]
    return {
        "cpu_namespace": cpu["_total"]["cpu_s"] / pedidos,
        "rapl_package": f["counters"]["rapl_j"]["package"] / pedidos,
        "cpu_par": servicio("front-end") + servicio("catalogue"),
        "instrucciones_namespace": f["perf"]["por_pedido"]["_total"]["instructions"],
        "cpu_front_end": servicio("front-end"), "cpu_catalogue": servicio("catalogue"), "cpu_catalogue_db": servicio("catalogue-db"),
        "cpu_orders": servicio("orders"), "cpu_user": servicio("user"), "cpu_carts": servicio("carts"),
        "latencia_p95": f["journeys"]["journey_latency_p95_s"],
        "tasa_lograda": f["generator"]["rate_achieved_per_s"],
        "memoria_front_end_cierre": ((memoria.get("fin") or {}).get("current")),
        "memoria_front_end_max": max(muestras) if muestras else None,
    }


def ventanas(registro):
    return [p["attempts"][-1] for p in registro["steps"].values() if isinstance(p, dict) and p.get("type") == "window"]


def unidades(registro):
    grupos = {}
    for f in ventanas(registro):
        grupos.setdefault((f["level"], f["block"]), []).append(f)
    completas, incompletas = [], []
    for (nivel, bloque), filas in sorted(grupos.items()):
        por = {f["arm"]: f for f in filas if f.get("valid")}
        u = {"nivel": nivel, "bloque": bloque, "original": filas[0].get("retry_of") or bloque, "brazos": por}
        (completas if {"sin", "cache"} <= set(por) else incompletas).append(u)
    return completas, incompletas


def contraste(u, m):
    return math.log(metricas(u["brazos"]["cache"])[m] / metricas(u["brazos"]["sin"])[m])


def resumen(ds, confianza=0.95):
    hl, bajo, alto = hl_ic(ds, confianza)
    return {"n": len(ds), "hl_relativo": _r(math.exp(hl) - 1), f"ic{int(confianza * 100)}_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)]}


def tost(ds, margen):
    hl, bajo, alto = hl_ic(ds, 0.90)
    li, ls = math.log(1 - margen), math.log(1 + margen)
    return {"hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)], "margen": margen,
            "p_tost": [_p(p_signo(ds, "mayor", li)), _p(p_signo(ds, "menor", ls))], "equivalente": li <= bajo and alto <= ls}


def modelo(registro, metrica="cpu_namespace"):
    filas = [f for f in ventanas(registro) if f.get("valid")]
    celdas = sorted({(f["level"], f["block"]) for f in filas})
    x, y = [], []
    for f in filas:
        fila = [1.0, 1.0 if f["arm"] == "cache" else 0.0, 1.0 if f["position"] == 2 else 0.0]
        fila += [1.0 if (f["level"], f["block"]) == c else 0.0 for c in celdas[1:]]
        x.append(fila)
        y.append(math.log(metricas(f)[metrica]))
    beta = ols(x, y)
    return {"ventanas": len(filas), "cache_vs_sin": _r(math.exp(beta[1]) - 1)}


def mediana_por_brazo(completas, extraer):
    return {b: _r(statistics.median(extraer(u["brazos"][b]) for u in completas), 4) for b in ("sin", "cache")}


def analizar(directorio=SOLUCION):
    reg = leer(Path(directorio) / REGISTRO)
    completas, incompletas = unidades(reg)
    todas = ventanas(reg)
    h1, sigue = {}, True
    for m in JERARQUIA:
        ds = [contraste(u, m) for u in completas]
        p = p_signo(ds, "menor")
        h1[m] = dict(resumen(ds), p=_p(p), contrastada=sigue, rechaza=sigue and p <= 0.05)
        sigue = h1[m]["rechaza"]
    h1["instrucciones_namespace"] = resumen([contraste(u, "instrucciones_namespace") for u in completas])
    lat = [contraste(u, "latencia_p95") for u in completas]
    hl, bajo, alto = hl_ic(lat, 0.90)
    h2 = {"hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)], "margen": 0.05,
          "p": _p(p_signo(lat, "menor", math.log(1.05))), "no_inferior": math.exp(alto) - 1 <= 0.05}

    def contador(f, nombre, clave):
        return ((f["structural"]["diferencias"].get(nombre) or {}).get("por_pedido") or {}).get(clave, 0.0)

    return {
        "esquema": "s5/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloS5.md",
        "kernel": sorted({(p.get("valores") or {}).get("kernel") for p in reg["meta"].get("precondiciones") or []}),
        "ventanas": {"total": len(todas), "validas": sum(1 for f in todas if f.get("valid"))},
        "unidades": {"completas": len(completas), "incompletas": len(incompletas), "por_nivel": {n: sum(1 for u in completas if u["nivel"] == n) for n in ("L40", "L75")}},
        "h1": h1, "h2_latencia_no_inferioridad": h2,
        "tasa_lograda": tost([contraste(u, "tasa_lograda") for u in completas], 0.02),
        "controles_negativos": {m: tost([contraste(u, m) for u in completas], 0.02) for m in ("cpu_orders", "cpu_user", "cpu_carts")},
        "servicios": {m: resumen([contraste(u, m) for u in completas]) for m in ("cpu_front_end", "cpu_catalogue", "cpu_catalogue_db")},
        "por_nivel": {n: resumen([contraste(u, "cpu_namespace") for u in completas if u["nivel"] == n]) for n in ("L40", "L75")},
        "memoria_front_end_mib": {
            "cierre": mediana_por_brazo(completas, lambda f: metricas(f)["memoria_front_end_cierre"] / 2**20),
            "maximo": mediana_por_brazo(completas, lambda f: metricas(f)["memoria_front_end_max"] / 2**20)},
        "manipulacion_por_pedido": {
            "catalogue": mediana_por_brazo(completas, lambda f: contador(f, "catalogue", "total")),
            "cache_lecturas": mediana_por_brazo(completas, lambda f: contador(f, "cache", "lecturas")),
            "cache_aciertos": mediana_por_brazo(completas, lambda f: contador(f, "cache", "aciertos")),
            "cache_al_proveedor": mediana_por_brazo(completas, lambda f: contador(f, "cache", "al_proveedor"))},
        "cpu_namespace_ms_por_pedido": {n: {b: _r(statistics.median(metricas(u["brazos"][b])["cpu_namespace"] * 1000 for u in completas if u["nivel"] == n), 3) for b in ("sin", "cache")}
                                        for n in ("L40", "L75")},
        "sensibilidad": {"modelo": modelo(reg), "sin_primer_bloque": resumen([contraste(u, "cpu_namespace") for u in completas if u["original"] != 1])},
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
