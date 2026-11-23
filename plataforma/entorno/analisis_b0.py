"""B0: análisis inscrito (protocoloB0.md §6) y decisión automática de seguir con B-E1.

    python3 plataforma/entorno/analisis_b0.py --versionar DIR   # registro anonimizado de DIR a documentacion/solucion y b0Resultados.json
    python3 plataforma/entorno/analisis_b0.py                   # recalcula b0Resultados.json desde el registro versionado
    python3 plataforma/entorno/analisis_b0.py --check           # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_b0.py --decidir         # sale con 0 si B-E1 puede inscribirse, con 3 si no
    python3 plataforma/entorno/analisis_b0.py --inscribir-be1 --imagenes plataforma/entorno/campana/imagenes-boutique.json

- **Rodilla** (§3): una ventana por tasa (pasos `rodilla-K*`). Una tasa pasa si el generador cumple la
  regla de emisión y la latencia p95 del viaje es menor que el doble de la de 10 viajes/s. La capacidad
  de trabajo C es la mayor tasa que pasa por debajo de la menor que falla, la misma regla de
  `campana.capacidad_escalera`. La validez de la ventana no interviene: en la rodilla una ventana puede
  caer por la frecuencia y seguir diciendo si el sistema sostiene la tasa. L40 y L75 son el 40 % y el
  75 % de C redondeados a 2,5 viajes/s.
- **A/A** (§6.1): por par ABBA, d = log(y_segundo / y_primero), con A2 frente a A en `ob-x` y Cb frente a Ca
  entre copias. Hodges–Lehmann e intervalo al 95 % por los promedios de Walsh, sin prueba.
- **Efecto mínimo detectable** (§6.2): (z_0,975 + z_0,80) · s / √n, con s la desviación típica de las
  unidades del A/A que imita a cada campaña y n sus unidades inscritas: B2, 16 unidades bloque × nivel
  (A/A en una copia, unidad = par); B3, 8 unidades bloque × nivel (A/A entre copias, unidad = bloque).
- **B-E1** (§6.3): semiancho previsto del IC 90 % con 12 bloques, t_0,95;11 · s_bloque / √12, con
  s_bloque la del A/A entre copias.
- **Decisión** de seguir con B-E1 (cadena B0 → B-E1). Se detiene si:
  - la rodilla no determina C: 10 viajes/s no pasa, o no falla ninguna tasa hasta 60;
  - L40 no es menor que L75;
  - alguna unidad bloque × nivel de los A/A queda incompleta;
  - más del 10 % de los intentos de ventana de los A/A son inválidos;
  - el IC 95 % del A/A en una copia excluye el 0 en la métrica principal (§7);
  - el semiancho previsto de B-E1 pasa de 0,5 %, la mitad de su margen.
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
from entorno.analisis_e1 import anonimizar, leer
from entorno.analisis_s2 import _r, hl_ic
from entorno.campana import generador_falla

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "b0Resultados.json"
REGISTRO = "b0Registro.json.gz"
PLAN_BE1 = RAIZ / "plataforma" / "entorno" / "campana" / "b-e1.json"
PROTOCOLO_BE1 = SOLUCION / "protocoloBE1.md"
PARES = {"par_b2": ("frontend", "productcatalogservice"), "par_b3": ("frontend", "checkoutservice", "currencyservice")}
METRICAS = ("cpu_namespace", "rapl_package", "par_b2", "par_b3", "instrucciones_namespace")
TASA_MAX = 60
PASO_NIVEL = 2.5
MAX_INVALIDOS = 0.10
SEMIANCHO_BE1_MAX = 0.005
Z_MDE = 1.959964 + 0.841621
T_95_11 = 1.795885


def versionar(origen, destino=SOLUCION):
    datos = gzip.compress(anonimizar((Path(origen) / "b0.json").read_text()).encode(), compresslevel=9, mtime=0)
    (Path(destino) / REGISTRO).write_bytes(datos)
    return {REGISTRO: len(datos)}


def metricas(f):
    ns = f["namespace"]
    viajes = f["journeys"]["orders_in_window"]
    cpu = f["counters"]["cpu"][ns]

    def servicios(nombres):
        return sum((cpu.get(n) or {}).get("cpu_s", 0.0) for n in nombres) / viajes

    return {"cpu_namespace": cpu["_total"]["cpu_s"] / viajes, "rapl_package": f["counters"]["rapl_j"]["package"] / viajes,
            **{k: servicios(v) for k, v in PARES.items()},
            "instrucciones_namespace": f["perf"]["por_pedido"]["_total"]["instructions"]}


def pasos(registro):
    return {sid: p for sid, p in registro["steps"].items() if isinstance(p, dict) and p.get("type") == "window"}


def rodilla(registro):
    filas = sorted((p["attempts"][-1] for sid, p in pasos(registro).items() if sid.startswith("rodilla-")), key=lambda f: f["rate"])
    base = next((f for f in filas if f["rate"] == 10), None)
    p95_base = (base or {}).get("journeys", {}).get("journey_latency_p95_s")
    out = []
    for f in filas:
        p95 = f["journeys"].get("journey_latency_p95_s")
        motivo = generador_falla(f, "emision")
        pasa = motivo is None and p95 is not None and p95_base is not None and p95 < 2 * p95_base
        out.append({"tasa": f["rate"], "pasa": pasa, "latencia_p95_s": p95, "generador": motivo, "valida": bool(f.get("valid")),
                    "razones": f.get("reasons") or []})
    fallan = [r["tasa"] for r in out if not r["pasa"]]
    techo = min(fallan) if fallan else math.inf
    pasan = [r["tasa"] for r in out if r["pasa"] and r["tasa"] < techo]
    c = max(pasan) if pasan else None
    niveles = None
    if c is not None:
        niveles = {"L40": PASO_NIVEL * math.floor(0.40 * c / PASO_NIVEL + 0.5), "L75": PASO_NIVEL * math.floor(0.75 * c / PASO_NIVEL + 0.5)}
    return {"tasas": out, "latencia_p95_base_s": p95_base, "capacidad": c, "techo": None if techo == math.inf else techo, "niveles": niveles}


def bloques_aa(registro, prefijo):
    """{(nivel, bloque): [filas por posición]} del paso de bloques `prefijo` (última tentativa de cada ventana)."""
    grupos, intentos, invalidos = {}, 0, 0
    for sid, p in pasos(registro).items():
        m = re.fullmatch(rf"{re.escape(prefijo)}-(.+)-b(\d+)-(\d+)", sid)
        if not m:
            continue
        intentos += len(p["attempts"])
        invalidos += sum(1 for a in p["attempts"] if not a.get("valid"))
        f = p["attempts"][-1]
        grupos.setdefault((f["level"], f.get("retry_of") or f["block"], f["block"]), []).append(f)
    return grupos, intentos, invalidos


def aa(registro, prefijo, brazos):
    """Pares y bloques de un A/A: d = log(y[brazos[1]] / y[brazos[0]])."""
    grupos, intentos, invalidos = bloques_aa(registro, prefijo)
    por_original = {}
    for (nivel, original, bloque), filas in grupos.items():
        completo = len(filas) == 4 and all(f.get("valid") for f in filas)
        if completo or (nivel, original) not in por_original:
            por_original[(nivel, original)] = (completo, sorted(filas, key=lambda f: f["position"]))
    pares = {m: [] for m in METRICAS}
    bloques = {m: [] for m in METRICAS}
    incompletas = []
    for (nivel, original), (completo, filas) in sorted(por_original.items()):
        if not completo:
            incompletas.append({"nivel": nivel, "bloque": original})
            continue
        for m in METRICAS:
            y = [metricas(f)[m] for f in filas]
            for i in (0, 2):
                a, b = filas[i], filas[i + 1]
                ya, yb = y[i], y[i + 1]
                pares[m].append(math.log(yb / ya) if a["arm"] == brazos[0] else math.log(ya / yb))
            media = {br: statistics.mean(v for f, v in zip(filas, y) if f["arm"] == br) for br in brazos}
            bloques[m].append(math.log(media[brazos[1]] / media[brazos[0]]))
    return {"pares": pares, "bloques": bloques, "incompletas": incompletas, "intentos": intentos, "invalidos": invalidos}


def resumen(ds):
    hl, bajo, alto = hl_ic(ds, 0.95)
    return {"n": len(ds), "hl_relativo": _r(math.exp(hl) - 1),
            "ic95_relativo": [_r(math.exp(bajo) - 1) if bajo is not None else None, _r(math.exp(alto) - 1) if alto is not None else None],
            "semiancho_ic95": _r((alto - bajo) / 2) if bajo is not None else None, "sd": _r(statistics.stdev(ds)) if len(ds) > 1 else None}


def analizar(directorio=SOLUCION):
    reg = leer(Path(directorio) / REGISTRO)
    r = rodilla(reg)
    x = aa(reg, "aa-x", ("A", "A2"))
    ab = aa(reg, "aa-ab", ("Ca", "Cb"))
    out = {
        "esquema": "b0/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloB0.md",
        "kernel": sorted({(p.get("valores") or {}).get("kernel") for p in reg["meta"].get("precondiciones") or []} - {None}),
        "rodilla": r,
        "aa_una_copia": {"pares": {m: resumen(v) for m, v in x["pares"].items() if len(v) > 1}, "incompletas": x["incompletas"],
                         "intentos": x["intentos"], "invalidos": x["invalidos"]},
        "aa_entre_copias": {"pares": {m: resumen(v) for m, v in ab["pares"].items() if len(v) > 1},
                            "bloques": {m: resumen(v) for m, v in ab["bloques"].items() if len(v) > 1},
                            "incompletas": ab["incompletas"], "intentos": ab["intentos"], "invalidos": ab["invalidos"]},
    }
    sd_b2 = statistics.stdev(x["pares"]["cpu_namespace"]) if len(x["pares"]["cpu_namespace"]) > 1 else None
    sd_bloque = statistics.stdev(ab["bloques"]["cpu_namespace"]) if len(ab["bloques"]["cpu_namespace"]) > 1 else None
    out["efecto_minimo_detectable"] = {
        "B2": {"unidades": 16, "relativo": _r(math.exp(Z_MDE * sd_b2 / math.sqrt(16)) - 1) if sd_b2 else None},
        "B3": {"unidades": 8, "relativo": _r(math.exp(Z_MDE * sd_bloque / math.sqrt(8)) - 1) if sd_bloque else None},
        "metodo": "(z_0,975 + z_0,80) * s / sqrt(n); B2 con la s de los pares del A/A en una copia, B3 con la de los bloques del A/A entre copias"}
    out["be1_semiancho_ic90_previsto"] = _r(T_95_11 * sd_bloque / math.sqrt(12)) if sd_bloque else None
    out["decision_be1"] = decidir(out)
    return out


def decidir(res):
    motivos = []
    r = res["rodilla"]
    base = next((t for t in r["tasas"] if t["tasa"] == 10), None)
    if not base or not base["pasa"]:
        motivos.append("la rodilla no pasa a 10 viajes/s")
    if r["capacidad"] is None or r["techo"] is None or r["techo"] > TASA_MAX:
        motivos.append(f"la rodilla no determina la capacidad (C = {r['capacidad']}, primera tasa que falla = {r['techo']})")
    niveles = r["niveles"]
    if not niveles or not niveles["L40"] < niveles["L75"]:
        motivos.append(f"niveles no utilizables: {niveles}")
    for nombre in ("aa_una_copia", "aa_entre_copias"):
        a = res[nombre]
        if a["incompletas"]:
            motivos.append(f"{nombre}: unidades incompletas {a['incompletas']}")
        if not a["intentos"] or a["invalidos"] / a["intentos"] > MAX_INVALIDOS:
            motivos.append(f"{nombre}: {a['invalidos']} de {a['intentos']} intentos de ventana inválidos (máximo {MAX_INVALIDOS:.0%})")
    principal = res["aa_una_copia"]["pares"].get("cpu_namespace")
    if not principal or None in principal["ic95_relativo"]:
        motivos.append("A/A en una copia sin intervalo de la métrica principal")
    elif not principal["ic95_relativo"][0] <= 0 <= principal["ic95_relativo"][1]:
        motivos.append(f"A/A en una copia: el IC 95 % de la métrica principal excluye el 0 {principal['ic95_relativo']} (§7: se investiga)")
    s = res["be1_semiancho_ic90_previsto"]
    if s is None or s > SEMIANCHO_BE1_MAX:
        motivos.append(f"semiancho previsto del IC 90 % de B-E1 con 12 bloques = {s} (máximo {SEMIANCHO_BE1_MAX})")
    return {"seguir": not motivos, "motivos": motivos, "niveles": niveles}


def _cambiar(texto, viejo, nuevo):
    if texto.count(viejo) != 1:
        raise SystemExit(f"no aparece exactamente una vez: {viejo[:70]}")
    return texto.replace(viejo, nuevo)


def inscribir_be1(res, imagenes, plan=PLAN_BE1, protocolo=PROTOCOLO_BE1):
    """Inscribe B-E1 con los niveles de B0 y los identificadores de las imágenes cargadas."""
    d = res["decision_be1"]
    if not d["seguir"]:
        raise SystemExit("B0 no permite inscribir B-E1: " + "; ".join(d["motivos"]))
    l40, l75 = d["niveles"]["L40"], d["niveles"]["L75"]
    t = Path(plan).read_text()
    t = _cambiar(t, '"borrador": true,', '"borrador": false,')
    t = _cambiar(t, ' Borrador: niveles provisionales hasta B0.', f' Niveles de B0: L40 = {l40:g} y L75 = {l75:g} viajes/s.')
    p = json.loads(t)
    tasas = {n["nombre"]: n["tasa"] for n in p["niveles"]}
    t = _cambiar(t, f'"nombre": "L40",\n   "tasa": {tasas["L40"]}', f'"nombre": "L40",\n   "tasa": {float(l40)}')
    t = _cambiar(t, f'"nombre": "L75",\n   "tasa": {tasas["L75"]}', f'"nombre": "L75",\n   "tasa": {float(l75)}')
    p = json.loads(t)
    assert {n["nombre"]: n["tasa"] for n in p["niveles"]} == {"L40": float(l40), "L75": float(l75)}
    Path(plan).write_text(t)

    def coma(x):
        return f"{x:g}".replace(".", ",")

    ids = "; ".join(f"`{i}` `{v['id']}`" for i, v in sorted(imagenes["imagenes"].items()))
    r = res["rodilla"]
    s = Path(protocolo).read_text()
    viejo = s[s.index("**Estado: borrador para inscribir.**"):s.index("Es el E1 de Sock Shop")]
    s = s.replace(viejo, (
        f"**Estado: inscrito el {imagenes['fecha_inscripcion']}, antes de capturar, en cuanto terminó B0 (cadena B0 → B-E1).** "
        f"Datos incorporados: los niveles de la rodilla de B0 (`b0Resultados.json`: capacidad de trabajo C = {coma(r['capacidad'])} viajes/s; "
        f"L40 = {coma(l40)} y L75 = {coma(l75)} viajes/s, el 40 % y el 75 % de C redondeados a 2,5); los identificadores de las imágenes cargadas "
        f"en los tres nodos ({ids}; `plataforma/entorno/campana/imagenes-boutique.json`); la frecuencia de referencia (2 507 475 kHz) y el umbral "
        f"de fallos mayores (10) de E0; Sock Shop (`sock-shop` y `ss-x`) y `ob-x` a cero y Prometheus a 0 réplicas, comprobado por el plan; kernel "
        f"{', '.join(res['kernel']) or 'el de B0'}. B0 dio el visto bueno automático de §6 de `analisis_b0.py`: unidades completas, intentos inválidos "
        f"por debajo del 10 %, A/A en una copia con el 0 dentro del intervalo y semiancho previsto del IC 90 % de B-E1 con 12 bloques de "
        f"{coma(round(100 * res['be1_semiancho_ic90_previsto'], 2))} % (máximo 0,5 %). "))
    s = _cambiar(s, "- **Niveles:** L40 y L75 (de B0; provisionalmente 20 y 35 viajes por segundo).",
                 f"- **Niveles:** L40 = {coma(l40)} y L75 = {coma(l75)} viajes por segundo (rodilla de B0).")
    Path(protocolo).write_text(s)
    return {"L40": l40, "L75": l75}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--decidir", action="store_true")
    parser.add_argument("--inscribir-be1", action="store_true")
    parser.add_argument("--imagenes", default=str(RAIZ / "plataforma" / "entorno" / "campana" / "imagenes-boutique.json"))
    parser.add_argument("--fecha", help="fecha de inscripción de B-E1 (AAAA-MM-DD)")
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar)))
    res = analizar()
    texto = json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = RESULTADOS.read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    if args.versionar or not RESULTADOS.exists() or not (args.decidir or args.inscribir_be1):
        RESULTADOS.write_text(texto)
    print(json.dumps({"capacidad": res["rodilla"]["capacidad"], **res["decision_be1"]}, ensure_ascii=False))
    if args.inscribir_be1:
        imagenes = json.loads(Path(args.imagenes).read_text())
        imagenes["fecha_inscripcion"] = args.fecha or imagenes.get("fecha_inscripcion") or "(fecha)"
        print(json.dumps(inscribir_be1(res, imagenes)))
        return 0
    if args.decidir:
        return 0 if res["decision_be1"]["seguir"] else 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
