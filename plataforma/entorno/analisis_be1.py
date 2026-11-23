"""B-E1: análisis inscrito (protocoloBE1.md §6), el de E1 (protocoloE1.md §6) aplicado a Online Boutique.

    python3 plataforma/entorno/analisis_be1.py --versionar DIR  # registro anonimizado de DIR a documentacion/solucion y be1Resultados.json
    python3 plataforma/entorno/analisis_be1.py                  # recalcula be1Resultados.json desde el registro versionado
    python3 plataforma/entorno/analisis_be1.py --check          # comprueba que el archivo versionado coincide

Unidad de análisis: el bloque (nivel × número de bloque dentro de su periodo de rotación, cuatro ventanas ABBA o
BAAB). Un bloque con alguna ventana inválida se sustituye por su repetición (`retry_of`) si esta está completa. Por
bloque, d = log(media_B / media_A) de las dos ventanas de cada brazo. La estadística es la de `analisis_e1`:

- Hodges–Lehmann e IC al 90 % por los promedios de Walsh con el valor crítico exacto de Wilcoxon;
- TOST ±1 % por aleatorización del cambio de signo, estratificada por nivel y orientación (`ob-a` con A = AB);
- equivalencia si el IC 90 % queda dentro de [log 0,99; log 1,01].

Principal: CPU-segundos del espacio de nombres activo por viaje completado. Secundarias (±1 %, sin elegir): CPU por
viaje de `frontend`, `checkoutservice`, `productcatalogservice` y `recommendationservice` y de los cuatro juntos;
RAPL `package` por viaje; instrucciones por viaje del espacio de nombres y de los cuatro servicios. No inferioridad
de la latencia p95 del viaje (+5 %) y equivalencia de la tasa lograda (±2 %). Efecto de copia (media de d por
orientación, descriptivo). Sensibilidad: sin el primer bloque de cada periodo de rotación, y el modelo
log(y) ~ brazo + posición + copia + bloque con todas las ventanas válidas. Se añade el resultado de las
comprobaciones de equivalencia funcional (`equiv-*`), que el plan registra como pasos de comprobación.
"""

import argparse
import gzip
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_e1 as e1
from entorno.analisis_b0 import metricas as metricas_b0
from entorno.analisis_e1 import _r, anonimizar, leer

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "be1Resultados.json"
ORIGEN = "b-e1.json"
REGISTRO = "be1Registro.json.gz"
COPIA_A, COPIA_B = "ob-a", "ob-b"
CON_BANDERA = ("frontend", "checkoutservice", "productcatalogservice", "recommendationservice")
MARGEN = 0.01


def versionar(origen, destino=SOLUCION):
    datos = gzip.compress(anonimizar((Path(origen) / ORIGEN).read_text()).encode(), compresslevel=9, mtime=0)
    (Path(destino) / REGISTRO).write_bytes(datos)
    return {REGISTRO: len(datos)}


def metricas(f):
    base = metricas_b0(f)
    viajes = f["journeys"]["orders_in_window"]
    cpu = f["counters"]["cpu"][f["namespace"]]
    perf = (f.get("perf") or {}).get("por_servicio") or {}
    out = {"cpu_namespace": base["cpu_namespace"], "rapl_package": base["rapl_package"],
           "instrucciones_namespace": base["instrucciones_namespace"],
           "cpu_con_bandera": sum((cpu.get(s) or {}).get("cpu_s", 0.0) for s in CON_BANDERA) / viajes,
           "instrucciones_con_bandera": sum((perf.get(s) or {}).get("instructions", 0) for s in CON_BANDERA) / viajes,
           "latencia_p95": f["journeys"]["journey_latency_p95_s"],
           "tasa_lograda": f["generator"]["rate_achieved_per_s"]}
    out.update({f"cpu_{s}": (cpu.get(s) or {}).get("cpu_s", 0.0) / viajes for s in CON_BANDERA})
    return out


SECUNDARIAS = tuple(f"cpu_{s}" for s in CON_BANDERA) + ("cpu_con_bandera", "rapl_package", "instrucciones_namespace", "instrucciones_con_bandera")


def diferencias(completos, metrica):
    return e1.diferencias(completos, metrica, metricas)


def primeros_de_periodo(completos):
    """{paso: menor número de bloque original del paso}: el primer bloque tras cada rotación."""
    out = {}
    for e in completos:
        out[e["paso"]] = min(out.get(e["paso"], e["original"]), e["original"])
    return out


def comprobaciones(registro, prefijo="equiv"):
    return {sid: {"ok": p.get("ok"), "codigo": p.get("codigo")} for sid, p in registro["steps"].items()
            if sid.startswith(prefijo) and isinstance(p, dict) and p.get("type") == "check"}


def analizar(directorio=SOLUCION):
    reg = leer(Path(directorio) / REGISTRO)
    completos, sin_sustituto, incompletos = e1.bloques(reg, COPIA_A)
    principal = diferencias(completos, "cpu_namespace")
    todas = e1.ventanas(reg)
    primeros = primeros_de_periodo(completos)
    # Los números de bloque originales son únicos en toda la campaña (1–6 repartidos entre periodos).
    sin_primero = [d for d in principal if d["original"] not in set(primeros.values())]
    por_orientacion = {o: [d["d"] for d in principal if d["orientacion"] == o] for o in ("AB", "BA")}
    medias = {o: statistics.fmean(v) if v else None for o, v in por_orientacion.items()}
    try:
        modelo = e1.modelo_sensibilidad(reg, "cpu_namespace", COPIA_B, metricas)
        modelo["efecto_copia_obb_relativo"] = modelo.pop("efecto_copia_ssb_relativo")
    except (ValueError, ZeroDivisionError) as exc:
        modelo = {"nota": f"modelo no estimable: {exc}"}
    niveles = sorted({e["nivel"] for e in completos})
    res = {
        "esquema": "be1/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloBE1.md",
        "kernel": sorted({(p.get("valores") or {}).get("kernel") for p in reg["meta"].get("precondiciones") or []} - {None}),
        "ventanas": {"total": len(todas), "validas": sum(1 for f in todas if f.get("valid")),
                     "invalidas": {f.get("step_id") or f"{f['_paso']}-{f['level']}-b{f['block']}-{f['position']}": f.get("reasons")
                                   for f in todas if not f.get("valid")}},
        "bloques": {"completos": len(completos), "incompletos_sin_repeticion_completa": [(e["nivel"], e["bloque"], e["paso"]) for e in sin_sustituto],
                    "incompletos": [{"nivel": e["nivel"], "bloque": e["bloque"], "paso": e["paso"]} for e in incompletos],
                    "sustituidos_por_repeticion": [{"nivel": e["nivel"], "original": e["original"], "repeticion": e["bloque"], "paso": e["paso"]}
                                                   for e in completos if e["original"] != e["bloque"]],
                    "estratos": {f"{n}-{o}": sum(1 for e in completos if e["nivel"] == n and e["orientacion"] == o)
                                 for n in ("L40", "L75") for o in ("AB", "BA")},
                    "primer_bloque_de_cada_periodo": primeros},
        "equivalencia_funcional": comprobaciones(reg),
        "principal": dict(e1.equivalencia(principal, MARGEN), por_bloque=[{k: _r(v) for k, v in d.items()} for d in principal]),
        "por_nivel": {n: e1.equivalencia([d for d in principal if d["nivel"] == n], MARGEN) for n in niveles},
        "secundarias": {m: e1.equivalencia(diferencias(completos, m), MARGEN) for m in SECUNDARIAS},
        "latencia_p95_no_inferioridad": no_inferioridad(diferencias(completos, "latencia_p95")),
        "tasa_lograda": e1.equivalencia(diferencias(completos, "tasa_lograda"), 0.02),
        "efecto_copia": {"media_d_AB": _r(medias["AB"]), "media_d_BA": _r(medias["BA"]),
                         "diferencia": _r(medias["AB"] - medias["BA"]) if None not in medias.values() else None,
                         "nota": "descriptivo; con A en ob-a (AB), d = efecto + copia; con A en ob-b (BA), d = efecto − copia"},
        "sensibilidad": {"sin_primer_bloque_de_cada_periodo": e1.equivalencia(sin_primero, MARGEN) if sin_primero else None,
                         "modelo": modelo},
    }
    res["veredicto"] = veredicto(res["principal"])
    return res


def no_inferioridad(filas):
    if e1.hodges_lehmann([f["d"] for f in filas])[1] is None:
        return {"n_bloques": len(filas), "nota": "sin intervalo al 90 % con tan pocos bloques"}
    return e1.no_inferioridad(filas)


def veredicto(p):
    """Lectura de §7: equivalencia, diferencia (IC fuera del margen) o sin decisión (IC que contiene un límite)."""
    if p["ic90_relativo"] is None:
        return "sin intervalo"
    bajo, alto = p["ic90_relativo"]
    if p["equivalente"]:
        return "equivalencia: B2 se mide por bandera en ob-x"
    if alto < -MARGEN or bajo > MARGEN:
        return "diferencia: B2 pasa a dos copias"
    return "no decide: el intervalo contiene un límite del margen"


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
    print(json.dumps({"salida": args.salida, "veredicto": res["veredicto"], "principal": {k: res["principal"][k] for k in ("hl_relativo", "ic90_relativo")}},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
