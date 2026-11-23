"""S3: análisis inscrito (protocoloS3.md §6) de R4 nativo con dosis-respuesta, ocho brazos por bandera en una copia.

    python3 plataforma/entorno/analisis_s3.py                 # escribe documentacion/solucion/s3Resultados.json
    python3 plataforma/entorno/analisis_s3.py --check         # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_s3.py --versionar DIR # copia el registro de DIR (anonimizado) a documentacion/solucion

Unidad: el bloque con sus ocho ventanas (c0…c64, p0…p64) válidas; un bloque incompleto se sustituye por su
repetición (`retry_of`) si esta está completa. Por bloque, d_S = log(y_pS / y_cS) y x_S = KiB que la proyección
deja de transferir por pedido (0,436; 4,448; 16,448; 64,448).

- H1: TOST ±0,5 % sobre d_0 con el intervalo al 90 % de Hodges–Lehmann (y el par con ±1 %);
- H2: pendiente por bloque de d_S frente a x_S (mínimos cuadrados), Hodges–Lehmann con IC 95 % y prueba
  exacta por cambio de signo unilateral (< 0); convertida a tiempo de CPU y a energía por KiB y pedido;
- H3: d_4, d_16 y d_64 por cambio de signo unilateral con Holm entre las tres;
- jerarquía principal → energía → par dentro de cada hipótesis, al nivel con que rechazó la principal;
- secundarias: costo del relleno (pendiente de log(y_cS / y_c0) frente a la dosis), control negativo
  (log(y_pS / y_p0), TOST ±1 %), no inferioridad de la latencia p95 (+5 % frente a c0), tasa lograda (±2 %),
  pendientes por servicio y RAPL, residuos por dosis;
- sensibilidad: Theil–Sen, modelo con todas las ventanas válidas, los ocho primeros bloques y, por la
  reanudación tras el corte de luz con otro núcleo del anfitrión, los bloques anteriores y posteriores.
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

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "s3Resultados.json"
REGISTRO = "s3Registro.json.gz"
DOSIS = (0, 4, 16, 64)
X_KIB = {0: 0.436, 4: 4.448, 16: 16.448, 64: 64.448}
BRAZOS = tuple(f"{p}{s}" for p in ("c", "p") for s in DOSIS)
JERARQUIA = ("cpu_namespace", "rapl_package", "cpu_par")


def versionar(origen, destino=SOLUCION):
    datos = gzip.compress(anonimizar((Path(origen) / "s3.json").read_text()).encode(), compresslevel=9, mtime=0)
    (Path(destino) / REGISTRO).write_bytes(datos)
    return {REGISTRO: len(datos)}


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
        "cpu_orders": servicio("orders"), "cpu_user": servicio("user"),
        "latencia_p95": f["journeys"]["journey_latency_p95_s"],
        "tasa_lograda": f["generator"]["rate_achieved_per_s"],
    }


def ventanas(registro):
    return [p["attempts"][-1] for p in registro["steps"].values() if isinstance(p, dict) and p.get("type") == "window"]


def kernel_por_bloque(registro):
    """Núcleo del anfitrión en la comprobación de precondiciones previa a cada bloque (en orden)."""
    return [(p["t"], (p.get("valores") or {}).get("kernel")) for p in registro["meta"].get("precondiciones") or []]


def bloques(registro):
    grupos = {}
    for f in ventanas(registro):
        grupos.setdefault(f["block"], []).append(f)
    comprobaciones = kernel_por_bloque(registro)
    completos, incompletos = [], []
    for bloque, filas in sorted(grupos.items()):
        por_brazo = {f["arm"]: f for f in filas if f.get("valid")}
        apertura = min(f["utc_open"] for f in filas)
        from datetime import datetime

        t0 = datetime.fromisoformat(apertura.replace("Z", "+00:00")).timestamp()
        kernel = None
        for t, k in comprobaciones:
            if t <= t0:
                kernel = k
        entrada = {"bloque": bloque, "original": filas[0].get("retry_of") or bloque, "brazos": por_brazo, "validas": len(por_brazo),
                   "apertura": apertura, "kernel": kernel}
        (completos if all(b in por_brazo for b in BRAZOS) else incompletos).append(entrada)
    return completos, incompletos


def d(u, metrica, s):
    return math.log(metricas(u["brazos"][f"p{s}"])[metrica] / metricas(u["brazos"][f"c{s}"])[metrica])


def pendiente(xs, ys):
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def pendientes_bloque(completos, metrica):
    return [pendiente([X_KIB[s] for s in DOSIS], [d(u, metrica, s) for s in DOSIS]) for u in completos]


def resumen(ds, confianza=0.95, escala=None):
    hl, bajo, alto = hl_ic(ds, confianza)
    if escala is None:
        return {"n": len(ds), "hl_relativo": _r(math.exp(hl) - 1), f"ic{int(confianza * 100)}_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)]}
    return {"n": len(ds), "hl": _r(hl, 9), f"ic{int(confianza * 100)}": [_r(bajo, 9), _r(alto, 9)]}


def tost(ds, margen):
    hl, bajo, alto = hl_ic(ds, 0.90)
    li, ls = math.log(1 - margen), math.log(1 + margen)
    return {"hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)], "margen": margen,
            "p_tost": [_p(p_signo(ds, "mayor", li)), _p(p_signo(ds, "menor", ls))], "equivalente": li <= bajo and alto <= ls}


def theil_sen(xs, ys):
    pares = [(ys[j] - ys[i]) / (xs[j] - xs[i]) for i in range(len(xs)) for j in range(i + 1, len(xs)) if xs[j] != xs[i]]
    return statistics.median(pares)


def h2(completos, metrica):
    ps = pendientes_bloque(completos, metrica)
    hl, bajo, alto = hl_ic(ps, 0.95)
    base = statistics.fmean(metricas(u["brazos"]["c0"])[metrica] for u in completos)
    return {"pendiente_log_por_kib": _r(hl, 9), "ic95": [_r(bajo, 9), _r(alto, 9)], "p": _p(p_signo(ps, "menor")),
            "por_kib_y_pedido": _r(hl * base, 12), "ic95_por_kib_y_pedido": [_r(bajo * base, 12), _r(alto * base, 12)], "n": len(ps)}


def modelo(registro, metrica="cpu_namespace", solo_bloques=None):
    filas = [f for f in ventanas(registro) if f.get("valid") and (solo_bloques is None or f["block"] in solo_bloques)]
    bloques_id = sorted({f["block"] for f in filas})
    posiciones = sorted({f["position"] for f in filas})
    x, y = [], []
    for f in filas:
        fila = [1.0] + [1.0 if f["arm"] == b else 0.0 for b in BRAZOS[1:]] + [1.0 if f["position"] == p else 0.0 for p in posiciones[1:]]
        fila += [1.0 if f["block"] == b else 0.0 for b in bloques_id[1:]]
        x.append(fila)
        y.append(math.log(metricas(f)[metrica]))
    beta = ols(x, y)
    return {"ventanas": len(filas), **{f"{b}_vs_c0": _r(math.exp(beta[i + 1]) - 1) for i, b in enumerate(BRAZOS[1:])}}


def nucleo_resumen(subconjunto):
    if len(subconjunto) < 2:
        return None
    return {"bloques": [u["bloque"] for u in subconjunto],
            "h1_d0": resumen([d(u, "cpu_namespace", 0) for u in subconjunto], 0.90),
            "h2": h2(subconjunto, "cpu_namespace"),
            "d64": resumen([d(u, "cpu_namespace", 64) for u in subconjunto]),
            "costo_relleno": resumen([pendiente(list(DOSIS), [math.log(metricas(u["brazos"][f"c{s}"])["cpu_namespace"] / metricas(u["brazos"]["c0"])["cpu_namespace"]) for s in DOSIS]) for u in subconjunto], escala=1)}


def analizar(directorio=SOLUCION):
    reg = leer(Path(directorio) / REGISTRO)
    completos, incompletos = bloques(reg)
    todas = ventanas(reg)
    # H1
    h1 = {"principal": tost([d(u, "cpu_namespace", 0) for u in completos], 0.005),
          "energia": tost([d(u, "rapl_package", 0) for u in completos], 0.005),
          "par": tost([d(u, "cpu_par", 0) for u in completos], 0.01),
          "instrucciones_namespace": resumen([d(u, "instrucciones_namespace", 0) for u in completos], 0.90)}
    # H2 con jerarquía (nivel 0,05: H2 es una sola hipótesis)
    h2_metricas, sigue = {}, True
    for m in JERARQUIA:
        r = h2(completos, m)
        r["contrastada"] = sigue
        r["rechaza"] = sigue and r["p"] <= 0.05
        sigue = r["rechaza"]
        h2_metricas[m] = r
    h2_metricas["instrucciones_namespace"] = h2(completos, "instrucciones_namespace")
    h2_metricas["instrucciones_par"] = h2(completos, "instrucciones_par")
    # H3 con Holm entre las tres dosis
    ps = {s: p_signo([d(u, "cpu_namespace", s) for u in completos], "menor") for s in (4, 16, 64)}
    decision = holm({str(s): p for s, p in ps.items()})
    h3 = {}
    for s in (4, 16, 64):
        rechaza, nivel = decision[str(s)]
        fila, sigue = {"nivel_holm": _r(nivel)}, True
        for i, m in enumerate(JERARQUIA):
            ds = [d(u, m, s) for u in completos]
            p = p_signo(ds, "menor")
            fila[m] = dict(resumen(ds), p=_p(p), contrastada=sigue, rechaza=sigue and p <= nivel and (i > 0 or rechaza))
            sigue = fila[m]["rechaza"]
        fila["instrucciones_namespace"] = resumen([d(u, "instrucciones_namespace", s) for u in completos])
        h3[f"S{s}"] = fila
    costo = {m: resumen([pendiente(list(DOSIS), [math.log(metricas(u["brazos"][f"c{s}"])[m] / metricas(u["brazos"]["c0"])[m]) for s in DOSIS]) for u in completos], escala=1)
             for m in ("cpu_namespace", "rapl_package", "cpu_par", "cpu_orders", "cpu_user")}
    control = {f"p{s}_vs_p0": tost([math.log(metricas(u["brazos"][f"p{s}"])["cpu_namespace"] / metricas(u["brazos"]["p0"])["cpu_namespace"]) for u in completos], 0.01)
               for s in (4, 16, 64)}
    latencia, tasa = {}, {}
    for b in BRAZOS[1:]:
        lat = [math.log(metricas(u["brazos"][b])["latencia_p95"] / metricas(u["brazos"]["c0"])["latencia_p95"]) for u in completos]
        hl, bajo, alto = hl_ic(lat, 0.90)
        latencia[b] = {"hl_relativo": _r(math.exp(hl) - 1), "ic90_relativo": [_r(math.exp(bajo) - 1), _r(math.exp(alto) - 1)], "no_inferior": math.exp(alto) - 1 <= 0.05}
        tasa[b] = tost([math.log(metricas(u["brazos"][b])["tasa_lograda"] / metricas(u["brazos"]["c0"])["tasa_lograda"]) for u in completos], 0.02)
    servicios = {m: {"pendiente": h2(completos, m), "d_por_dosis": {f"S{s}": resumen([d(u, m, s) for u in completos]) for s in DOSIS}}
                 for m in ("cpu_orders", "cpu_user", "cpu_namespace", "rapl_package")}
    pend = pendientes_bloque(completos, "cpu_namespace")
    residuos = {f"S{s}": _r(statistics.median([d(u, "cpu_namespace", s) - pend[i] * X_KIB[s] for i, u in enumerate(completos)]), 6) for s in DOSIS}
    theil = statistics.median([theil_sen([X_KIB[s] for s in DOSIS], [d(u, "cpu_namespace", s) for s in DOSIS]) for u in completos])
    ocho = [u for u in completos if u["original"] <= 8]
    antes = [u for u in completos if (u["kernel"] or "").startswith("7.2.3")]
    despues = [u for u in completos if (u["kernel"] or "").startswith("7.2.11")]
    return {
        "esquema": "s3/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloS3.md",
        "ventanas": {"total": len(todas), "validas": sum(1 for f in todas if f.get("valid")),
                     "invalidas": sorted(f"b{f['block']}-{f['position']} {f['arm']}: {'; '.join(f['reasons'])}" for f in todas if not f.get("valid"))},
        "bloques": {"completos": len(completos), "descartados": [{"bloque": u["bloque"], "validas": u["validas"], "kernel": u["kernel"]} for u in incompletos],
                    "repeticiones_usadas": [{"original": u["original"], "repeticion": u["bloque"]} for u in completos if u["original"] != u["bloque"]],
                    "kernel": {u["bloque"]: u["kernel"] for u in completos}},
        "h1": h1, "h2": h2_metricas, "h3": h3,
        "costo_relleno_por_kib_log": costo, "control_negativo": control,
        "latencia_p95_no_inferioridad": latencia, "tasa_lograda": tasa,
        "descomposicion": {"servicios": servicios, "residuos_por_dosis": residuos},
        "sensibilidad": {"theil_sen_pendiente_log_por_kib": _r(theil, 9), "modelo": modelo(reg),
                         "modelo_bloques_completos": modelo(reg, solo_bloques={u["bloque"] for u in completos}),
                         "ocho_primeros": nucleo_resumen(ocho), "kernel_7_2_3": nucleo_resumen(antes), "kernel_7_2_11": nucleo_resumen(despues)},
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
