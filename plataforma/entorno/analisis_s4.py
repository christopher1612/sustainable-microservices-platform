"""S4: análisis inscrito (protocoloS4.md §6) de R3 sobre el caso construido «estado del envío».

    python3 plataforma/entorno/analisis_s4.py                 # escribe documentacion/solucion/s4Resultados.json
    python3 plataforma/entorno/analisis_s4.py --check         # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_s4.py --versionar DIR # copia el registro de DIR (anonimizado) a documentacion/solucion

Unidad: bloque × nivel con sus cuatro ventanas (`aviso`, `s1000`, `s200`, `s50`) válidas; de cada ventana se
toma su último intento válido; un bloque incompleto se sustituye por su repetición (`retry_of`) si esta está
completa. Métrica principal: CPU-segundos del espacio de nombres por segundo (reposo) o por pedido (L40).

- H1: por unidad de reposo, pendiente de Theil–Sen del CPU por segundo frente a f ∈ {0, 1, 5, 20} Hz;
  cambio de signo exacto, unilateral (> 0); costo por sondeo = Hodges–Lehmann de las pendientes, con IC 95 %
  por bootstrap de las unidades (y el de Walsh); igual para el par `seguimiento` + `envios` y para `rabbitmq`;
- H2: por unidad de reposo, log(y_aviso / y_s1000); Hodges–Lehmann, IC de Walsh, cambio de signo (< 0);
- H3: por unidad de L40, log(y_aviso / y_s1000) del CPU por pedido; bilateral;
- Holm entre H1–H3 sobre la principal y, dentro de cada hipótesis, la jerarquía principal → energía → par y
  `rabbitmq` al nivel de Holm (en reposo la energía es modelada y no se contrasta: el par sigue a la principal);
- energía en reposo modelada, ΔP = α · ΔCPU, con la α del paso `cal` y su intervalo por bootstrap conjunto
  (unidades y puntos de calibración); RAPL en reposo, descriptivo; α de E1 y S2 como contraste;
- punto de cruce λ* = c_sondeo · f / c_aviso con bootstrap conjunto de los bloques, y su contraste con H3;
- obsolescencia: retraso medio (`retraso_suma_ms` / `cambios_aplicados`) y cuantiles por cubeta por brazo en L40;
- descriptivos (servicios, s200 y s50 frente a aviso, contadores de manipulación) y sensibilidad sin el
  primer bloque.
"""

import argparse
import gzip
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno.analisis_campana2 import calibrate_alpha, calibration_points, delta_energy
from entorno.analisis_e1 import anonimizar, leer, walsh
from entorno.analisis_s2 import _p, _r, hl_ic, holm, p_signo
from entorno.analisis_s3 import theil_sen
from metricas.estadistica import bootstrap_joint, linear_fit
from refactor.s4.prueba import percentil_hist

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "s4Resultados.json"
REGISTRO = "s4Registro.json.gz"
CONTRASTE_ALFA = {"e1": "e1Registro.json.gz", "s2": "s2Registro.json.gz"}
BRAZOS = ("aviso", "s1000", "s200", "s50")
FRECUENCIA = {"aviso": 0.0, "s1000": 1.0, "s200": 5.0, "s50": 20.0}
PERIODO_MS = {"s1000": 1000, "s200": 200, "s50": 50}
NIVELES = ("reposo", "L40")
PAR = ("seguimiento", "envios")
# Jerarquía de la sección 1, por escalones: cada uno se contrasta solo si el anterior rechaza.
JERARQUIA = {"reposo": (("cpu_namespace",), ("cpu_par", "cpu_rabbitmq")),
             "L40": (("cpu_namespace",), ("rapl_package",), ("cpu_par", "cpu_rabbitmq"))}
HIPOTESIS = {"H1": ("reposo", "pendiente", "mayor"), "H2": ("reposo", "aviso_vs_s1000", "menor"), "H3": ("L40", "aviso_vs_s1000", "bilateral")}
REPLICAS = 10000
SEMILLA = 20261121


def versionar(origen, destino=SOLUCION):
    datos = gzip.compress(anonimizar((Path(origen) / "s4.json").read_text()).encode(), compresslevel=9, mtime=0)
    (Path(destino) / REGISTRO).write_bytes(datos)
    return {REGISTRO: len(datos)}


# Ventanas, métricas y unidades -----------------------------------------------------------------------

def ventanas(registro):
    """Por paso de ventana, su último intento válido (o el último, si ninguno lo es)."""
    out = []
    for p in registro["steps"].values():
        if isinstance(p, dict) and p.get("type") == "window" and p.get("attempts"):
            validos = [f for f in p["attempts"] if f.get("valid")]
            out.append((validos or p["attempts"])[-1])
    return out


def es_reposo(f):
    return bool(f.get("idle_level")) or f["level"] == "reposo"


def metricas(f):
    """En reposo, por segundo (núcleos y W); con carga, por pedido (CPU-s y J). `nucleos_*`, siempre por segundo."""
    cpu = f["counters"]["cpu"][f["namespace"]]
    duracion = f["counters"]["duration_s"]
    denominador = duracion if es_reposo(f) else f["journeys"]["orders_in_window"]

    def s(nombre):
        return (cpu.get(nombre) or {}).get("cpu_s", 0.0)

    crudo = {"cpu_namespace": cpu["_total"]["cpu_s"], "rapl_package": f["counters"]["rapl_j"]["package"],
             "cpu_par": sum(s(n) for n in PAR), "cpu_rabbitmq": s("rabbitmq"), "cpu_par_rabbitmq": sum(s(n) for n in PAR) + s("rabbitmq"),
             "cpu_seguimiento": s("seguimiento"), "cpu_envios": s("envios"), "cpu_shipping": s("shipping"), "cpu_orders": s("orders"),
             "cpu_front_end": s("front-end")}
    out = {k: v / denominador for k, v in crudo.items()}
    out.update({f"nucleos_{k[4:]}": v / duracion for k, v in crudo.items() if k.startswith("cpu_")})
    out["pedidos_por_s"] = (f["journeys"].get("orders_in_window") or 0) / duracion
    return out


def contador(f, nombre, clave, base):
    tabla = (((f.get("structural") or {}).get("diferencias") or {}).get(nombre) or {}).get(base)
    return None if tabla is None else tabla.get(clave, 0)


def unidades(registro):
    """(completas, descartadas): unidades bloque × nivel con los cuatro brazos válidos; por (nivel, original), la primera completa."""
    grupos = {}
    for f in ventanas(registro):
        grupos.setdefault((f["level"], f["block"]), []).append(f)
    completas, incompletas, hechas = [], [], set()
    for (nivel, bloque), filas in sorted(grupos.items()):
        por_brazo = {f["arm"]: f for f in filas if f.get("valid")}
        u = {"nivel": nivel, "bloque": bloque, "original": filas[0].get("retry_of") or bloque, "brazos": por_brazo, "validas": len(por_brazo)}
        if all(b in por_brazo for b in BRAZOS) and (nivel, u["original"]) not in hechas:
            hechas.add((nivel, u["original"]))
            completas.append(u)
        else:
            incompletas.append(u)
    descartadas = [{"nivel": u["nivel"], "bloque": u["bloque"], "original": u["original"], "validas": u["validas"],
                    "sustituida": (u["nivel"], u["original"]) in hechas} for u in incompletas]
    return completas, descartadas


def de_nivel(completas, nivel):
    return [u for u in completas if u["nivel"] == nivel]


def y(u, brazo, m):
    return metricas(u["brazos"][brazo])[m]


def log_razon(u, m, brazo, ref):
    return math.log(y(u, brazo, m) / y(u, ref, m))


def pendiente_unidad(u, m):
    return theil_sen([FRECUENCIA[b] for b in BRAZOS], [y(u, b, m) for b in BRAZOS])


# Estadística ------------------------------------------------------------------------------------------

def hl(ds):
    return statistics.median(walsh(ds))


def _exp1(x):
    return None if x is None else _r(math.exp(x) - 1)


def _escala(x, k, n=9):
    return None if x is None else _r(x * k, n)


def relativo(ds, confianza=0.95):
    """Hodges–Lehmann e IC de Walsh de log-razones, como cambio relativo (el IC es null si n es demasiado pequeño)."""
    if not ds:
        return {"n": 0, "hl_relativo": None, f"ic{int(confianza * 100)}_relativo": None}
    est, bajo, alto = hl_ic(ds, confianza)
    return {"n": len(ds), "hl_relativo": _exp1(est), f"ic{int(confianza * 100)}_relativo": [_exp1(bajo), _exp1(alto)]}


def absoluto(ds, escala=1.0, confianza=0.95):
    """Hodges–Lehmann e IC de Walsh de diferencias en sus unidades (multiplicadas por `escala`)."""
    if not ds:
        return {"n": 0, "hl": None, "ic95_walsh": None}
    est, bajo, alto = hl_ic(ds, confianza)
    return {"n": len(ds), "hl": _escala(est, escala), "ic95_walsh": [_escala(bajo, escala), _escala(alto, escala)]}


def bootstrap_hl(ds, escala, replicas, semilla):
    if len(ds) < 2:
        return None
    b = bootstrap_joint([list(ds)], lambda xs: hl(xs), replicas=replicas, seed=semilla)
    return [_escala(b["ci"][0], escala), _escala(b["ci"][1], escala)]


def costo_por_sondeo(reposo, m, replicas, semilla):
    """Pendiente por unidad (CPU-s por sondeo): HL en CPU-ms por sondeo, IC de Walsh y bootstrap de unidades."""
    ps = [pendiente_unidad(u, m) for u in reposo]
    return dict(absoluto(ps, 1000.0), ic95_bootstrap=bootstrap_hl(ps, 1000.0, replicas, semilla), unidad="CPU-ms por sondeo"), ps


def series(completas, h, m):
    nivel, contraste, _ = HIPOTESIS[h]
    us = de_nivel(completas, nivel)
    if contraste == "pendiente":
        return [pendiente_unidad(u, m) for u in us]
    return [log_razon(u, m, "aviso", "s1000") for u in us]


def contrastar(completas, h, nivel_holm, replicas, semilla, rechaza_holm=None):
    """`rechaza_holm`: decisión de Holm sobre la principal (no rechaza si el procedimiento se detuvo antes)."""
    nivel, contraste, cola = HIPOTESIS[h]
    fila, sigue = {"contraste": contraste, "cola": cola, "nivel_holm": _r(nivel_holm), "metricas": {}}, True
    for i, escalon in enumerate(JERARQUIA[nivel]):
        rechaza_escalon = False
        for m in escalon:
            ds = series(completas, h, m)
            p = p_signo(ds, cola) if ds else None
            rech = sigue and p is not None and p <= nivel_holm and (i > 0 or rechaza_holm is not False)
            if contraste == "pendiente":
                est = costo_por_sondeo(de_nivel(completas, nivel), m, replicas, semilla)[0]
            else:
                est = relativo(ds)
            fila["metricas"][m] = dict(est, p=None if p is None else _p(p), contrastada=sigue, rechaza=rech)
            rechaza_escalon = rechaza_escalon or rech
        sigue = rechaza_escalon
    if nivel == "reposo":
        fila["metricas"]["energia"] = {"modelada": True, "contrastada": False,
                                       "nota": "en reposo la energía es α · ΔCPU (sección 6.5): su signo es el de la principal y no se contrasta; "
                                               "el par y rabbitmq se contrastan si rechaza la principal"}
    return fila


# Calibración y energía modelada -----------------------------------------------------------------------

def puntos_cal(registro, paso="cal"):
    p = registro["steps"].get(paso) or {}
    if p.get("type") != "calibration":
        return [], False
    return [{"host_cores": x["host_cores"], "package_w": x["package_w"], "source": f"synthetic-{x['synthetic_cores']}"} for x in p.get("points") or []], bool(p.get("final"))


def alfa(puntos, replicas, semilla):
    if len({p["host_cores"] for p in puntos}) < 2:
        return None
    pares = [(p["host_cores"], p["package_w"]) for p in puntos]

    def pendiente(filas):
        xs = [x for x, _ in filas]
        return linear_fit(xs, [v for _, v in filas])["slope"] if len(set(xs)) >= 2 else None

    ajuste = linear_fit([x for x, _ in pares], [v for _, v in pares])
    b = bootstrap_joint([pares], pendiente, replicas=replicas, seed=semilla)
    forma = calibrate_alpha(puntos, replicas=min(replicas, 2000), seed=semilla) if len(puntos) >= 3 else None
    return {"w_por_nucleo": _r(ajuste["slope"], 4), "ic95_bootstrap": [_r(b["ci"][0], 4), _r(b["ci"][1], 4)], "p0_w": _r(ajuste["intercept"], 3),
            "r2": _r(ajuste["r2"], 5), "n": len(puntos), "no_lineal": None if forma is None else forma["nonlinear"],
            "puntos": [{"nucleos_anfitrion": _r(x, 4), "package_w": _r(v, 3)} for x, v in pares]}


def alfa_contraste(directorio, replicas, semilla):
    out = {}
    for nombre, archivo in CONTRASTE_ALFA.items():
        ruta = Path(directorio) / archivo if directorio else None
        if ruta is None or not ruta.is_file():
            out[nombre] = {"w_por_nucleo": None, "nota": f"falta {archivo}"}
            continue
        out[nombre] = alfa(calibration_points(leer(ruta), include_windows=False), replicas, semilla) or {"w_por_nucleo": None, "nota": "sin calibración"}
    return out


def energia_modelada(reposo, puntos, replicas, semilla):
    """ΔP (mW) = α · HL(ΔCPU en núcleos) frente a aviso, con bootstrap conjunto de unidades y puntos de calibración."""
    if len({p["host_cores"] for p in puntos}) < 2 or len(reposo) < 2:
        return None
    out = {}
    for ambito, m in (("namespace", "nucleos_namespace"), ("par", "nucleos_par")):
        for brazo in BRAZOS[1:]:
            ds = [y(u, brazo, m) - y(u, "aviso", m) for u in reposo]
            e = delta_energy(ds, puntos, None, replicas, semilla)
            out.setdefault(ambito, {})[f"{brazo}_vs_aviso"] = {"delta_cpu_milinucleos": _escala(hl(ds), 1000.0, 4),
                                                               "delta_p_mw": _escala(e["estimate_j_per_order"], 1000.0, 3),
                                                               "ic95_mw": [_escala(v, 1000.0, 3) for v in e["ci"]]}
        e = delta_energy([pendiente_unidad(u, m) for u in reposo], puntos, None, replicas, semilla)
        out[ambito]["por_sondeo_mj"] = {"estimacion": _escala(e["estimate_j_per_order"], 1000.0, 4), "ic95": [_escala(v, 1000.0, 4) for v in e["ci"]]}
    return out


# Punto de cruce y obsolescencia -----------------------------------------------------------------------

def cambios_por_s(f):
    """Cambios aplicados por segundo en una ventana con carga: pedidos por segundo × cambios aplicados por pedido."""
    por_pedido = contador(f, "seguimiento", "cambios_aplicados", "por_pedido")
    return metricas(f)["pedidos_por_s"] * (por_pedido if por_pedido is not None else 1.0)


def c_aviso(u_carga, u_reposo):
    """CPU-s del par + rabbitmq por cambio con aviso bajo carga, descontado el reposo del aviso del mismo bloque."""
    f = u_carga["brazos"]["aviso"]
    lam = cambios_por_s(f)
    return (metricas(f)["nucleos_par_rabbitmq"] - y(u_reposo, "aviso", "nucleos_par_rabbitmq")) / lam if lam else None


def punto_de_cruce(completas, h3_hl, replicas, semilla):
    reposo = {u["original"]: u for u in de_nivel(completas, "reposo")}
    pares = [(pendiente_unidad(reposo[u["original"]], "cpu_par"), c_aviso(u, reposo[u["original"]]))
             for u in de_nivel(completas, "L40") if u["original"] in reposo]
    pares = [(a, b) for a, b in pares if b is not None]
    if len(pares) < 2:
        return {"lambda_estrella_por_s": None, "nota": "menos de dos bloques con las dos unidades completas"}

    def razon(filas, f):
        num, den = hl([a for a, _ in filas]), hl([b for _, b in filas])
        return num * f / den if den > 0 else None

    c_s, c_a = hl([a for a, _ in pares]), hl([b for _, b in pares])
    estrella = {}
    for brazo in BRAZOS[1:]:
        f = FRECUENCIA[brazo]
        if c_a > 0:
            b = bootstrap_joint([pares], lambda filas, f=f: razon(filas, f), replicas=replicas, seed=semilla)
            estrella[brazo] = {"f_hz": f, "lambda_estrella_por_s": _r(c_s * f / c_a, 4), "ic95": [_r(b["ci"][0], 4), _r(b["ci"][1], 4)],
                               "replicas_degeneradas": b["skipped"]}
        else:
            estrella[brazo] = {"f_hz": f, "lambda_estrella_por_s": None, "nota": "c_aviso no positivo"}
    lam = statistics.median(cambios_por_s(u["brazos"]["aviso"]) for u in de_nivel(completas, "L40"))
    l1 = estrella["s1000"].get("lambda_estrella_por_s")
    predicho = None if l1 is None else ("aviso más caro" if lam > l1 else "aviso más barato")
    observado = None if h3_hl is None else ("aviso más caro" if h3_hl > 0 else "aviso más barato")
    return {"bloques": len(pares), "c_sondeo_cpu_ms": _r(c_s * 1000, 6), "c_aviso_cpu_ms_por_cambio": _r(c_a * 1000, 6),
            "c_sondeo_ambito": "par seguimiento + envios (pendiente en reposo)", "c_aviso_ambito": "par + rabbitmq, L40 con aviso menos el reposo del aviso del mismo bloque",
            "por_frecuencia": estrella,
            "contraste_h3": {"cambios_por_s_L40": _r(lam, 4), "signo_predicho_1hz": predicho, "signo_observado_h3": observado,
                             "coinciden": None if predicho is None or observado is None else predicho == observado},
            "nota": "c_aviso incluye todo el trabajo por pedido del par y de rabbitmq con aviso (también el consumo de shipping-task, que el sondeo "
                    "también hace): es el costo por cambio de la sección 6.6, no un costo marginal del aviso"}


def _orden_cubeta(k):
    return float("inf") if k == "inf" else float(k)


def obsolescencia(carga):
    out = {}
    for brazo in BRAZOS:
        medios, hist = [], {}
        for u in carga:
            f = u["brazos"][brazo]
            n = contador(f, "seguimiento", "cambios_aplicados", "delta")
            suma = contador(f, "seguimiento", "retraso_suma_ms", "delta")
            if n:
                medios.append(suma / n)
            for k, v in (((f.get("structural") or {}).get("diferencias") or {}).get("seguimiento") or {}).get("delta", {}).items():
                if k.startswith("retraso_hist."):
                    hist[k.split(".", 1)[1]] = hist.get(k.split(".", 1)[1], 0) + v
        hist = {k: hist[k] for k in sorted(hist, key=_orden_cubeta)}
        out[brazo] = {"ventanas": len(medios), "retraso_medio_ms_mediana": _r(statistics.median(medios), 3) if medios else None,
                      "retraso_medio_ms_por_ventana": [_r(x, 3) for x in medios],
                      "esperado_ms": PERIODO_MS[brazo] / 2 if brazo in PERIODO_MS else 1.0,
                      "cubeta_p50_ms": percentil_hist(hist, 0.5), "cubeta_p95_ms": percentil_hist(hist, 0.95), "cubeta_p99_ms": percentil_hist(hist, 0.99),
                      "histograma": hist}
    return out


# Descriptivos -----------------------------------------------------------------------------------------

def mediana_brazos(us, extraer, n=6):
    out = {}
    for b in BRAZOS:
        vs = [v for v in (extraer(u["brazos"][b]) for u in us) if v is not None]
        out[b] = _r(statistics.median(vs), n) if vs else None
    return out


def descriptivos(completas):
    out = {}
    for nivel in NIVELES:
        us = de_nivel(completas, nivel)
        if not us:
            out[nivel] = None
            continue
        escala = 1000.0
        comparaciones = {"aviso_vs_s1000": ("aviso", "s1000"), "s200_vs_aviso": ("s200", "aviso"), "s50_vs_aviso": ("s50", "aviso")}
        servicios = {}
        for m in ("cpu_namespace", "rapl_package", "cpu_par", "cpu_seguimiento", "cpu_envios", "cpu_rabbitmq", "cpu_shipping", "cpu_orders", "cpu_front_end"):
            servicios[m] = {c: absoluto([y(u, a, m) - y(u, b, m) for u in us], escala) for c, (a, b) in comparaciones.items()}
        relativos = {c: {m: relativo([log_razon(u, m, a, b) for u in us]) for m in ("cpu_namespace", "cpu_par", "rapl_package")}
                     for c, (a, b) in comparaciones.items()}
        base = "segundo"
        out[nivel] = {
            "unidad": "milinúcleos (CPU) y mW (RAPL)" if nivel == "reposo" else "CPU-ms y mJ (RAPL) por pedido",
            "diferencias": servicios, "relativos": relativos,
            "mediana_por_brazo": {m: mediana_brazos(us, lambda f, m=m: metricas(f)[m] * escala, 4)
                                  for m in ("cpu_namespace", "cpu_par", "cpu_rabbitmq", "rapl_package")},
            "manipulacion": {
                "sondeos_por_s": mediana_brazos(us, lambda f: contador(f, "seguimiento", "sondeos", f"por_{base}"), 4),
                "sondeos_sin_cambio_por_s": mediana_brazos(us, lambda f: contador(f, "seguimiento", "sondeos_sin_cambio", f"por_{base}"), 4),
                "consultas_por_s": mediana_brazos(us, lambda f: contador(f, "envios", "consultas", f"por_{base}"), 4),
                "consultas_sin_cambio_por_s": mediana_brazos(us, lambda f: contador(f, "envios", "consultas_sin_cambio", f"por_{base}"), 4),
                **({"cambios_aplicados_por_pedido": mediana_brazos(us, lambda f: contador(f, "seguimiento", "cambios_aplicados", "por_pedido"), 4),
                    "mensajes_consumidos_por_pedido": mediana_brazos(us, lambda f: contador(f, "envios", "mensajes_consumidos", "por_pedido"), 4),
                    "avisos_publicados_por_pedido": mediana_brazos(us, lambda f: contador(f, "envios", "avisos_publicados", "por_pedido"), 4),
                    "avisos_recibidos_por_pedido": mediana_brazos(us, lambda f: contador(f, "seguimiento", "avisos_recibidos", "por_pedido"), 4),
                    "tasa_lograda": mediana_brazos(us, lambda f: f["generator"].get("rate_achieved_per_s"), 4)} if nivel == "L40" else {})},
        }
    return out


def nucleo_hipotesis(completas):
    """H1–H3 sobre la principal, sin jerarquía ni Holm (para la sensibilidad)."""
    out = {}
    for h, (_, contraste, cola) in HIPOTESIS.items():
        ds = series(completas, h, "cpu_namespace")
        est = absoluto(ds, 1000.0) if contraste == "pendiente" else relativo(ds)
        out[h] = dict(est, p=_p(p_signo(ds, cola)) if ds else None)
    return out


# Análisis ---------------------------------------------------------------------------------------------

def analizar(directorio=SOLUCION, replicas=REPLICAS, contraste=SOLUCION):
    reg = leer(Path(directorio) / REGISTRO)
    completas, descartadas = unidades(reg)
    todas = ventanas(reg)
    reposo, carga = de_nivel(completas, "reposo"), de_nivel(completas, "L40")
    ps = {h: p_signo(series(completas, h, "cpu_namespace"), HIPOTESIS[h][2]) for h in HIPOTESIS if de_nivel(completas, HIPOTESIS[h][0])}
    decision = holm(ps)
    hipotesis = {h: contrastar(completas, h, decision[h][1], replicas, SEMILLA, rechaza_holm=decision[h][0]) for h in ps}
    puntos, cal_final = puntos_cal(reg)
    a = alfa(puntos, replicas, SEMILLA)
    energia = energia_modelada(reposo, puntos, replicas, SEMILLA) if a else None
    h3_hl = hl(series(completas, "H3", "cpu_namespace")) if carga else None
    rapl_reposo = {f"{b}_vs_aviso_mw": absoluto([y(u, b, "rapl_package") - y(u, "aviso", "rapl_package") for u in reposo], 1000.0) for b in BRAZOS[1:]}
    costos = {m: costo_por_sondeo(reposo, m, replicas, SEMILLA)[0] for m in ("cpu_namespace", "cpu_par", "cpu_rabbitmq")} if reposo else None
    return {
        "esquema": "s4/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloS4.md",
        "plan_sha256": reg["meta"].get("plan_sha256"), "arranques": len(reg["meta"].get("arranques") or []),
        "kernel": sorted({(p.get("valores") or {}).get("kernel") for p in reg["meta"].get("precondiciones") or []} - {None}),
        "ventanas": {"total": len(todas), "validas": sum(1 for f in todas if f.get("valid")),
                     "invalidas_por_brazo": {b: sum(1 for f in todas if f["arm"] == b and not f.get("valid")) for b in BRAZOS},
                     "invalidas": sorted(f"{f['level']}-b{f['block']}-{f['position']} {f['arm']}: {'; '.join(f.get('reasons') or [])}" for f in todas if not f.get("valid"))},
        "unidades": {"completas": len(completas), "por_nivel": {n: len(de_nivel(completas, n)) for n in NIVELES}, "descartadas": descartadas,
                     "repeticiones_usadas": [{"nivel": u["nivel"], "original": u["original"], "repeticion": u["bloque"]} for u in completas if u["original"] != u["bloque"]]},
        "hipotesis": hipotesis, "p_principal": {h: _p(p) for h, p in ps.items()},
        "costo_por_sondeo_reposo": costos,
        "alfa": dict(a, paso="cal", final=cal_final) if a else {"w_por_nucleo": None, "nota": "el registro no tiene el paso cal con dos o más puntos"},
        "alfa_contraste": alfa_contraste(contraste, replicas, SEMILLA),
        "energia_reposo_modelada": energia if energia else {"nota": "sin α de la campaña no se modela la energía en reposo"},
        "rapl_reposo_descriptivo": rapl_reposo,
        "punto_de_cruce": punto_de_cruce(completas, h3_hl, replicas, SEMILLA) if reposo and carga else {"nota": "faltan unidades de algún nivel"},
        "obsolescencia_L40": obsolescencia(carga) if carga else None,
        "descriptivos": descriptivos(completas),
        "sensibilidad": {"sin_primer_bloque": nucleo_hipotesis([u for u in completas if u["original"] != 1])},
        "no_calculado": {
            "rapl_reposo_contraste": "la sección 6.5 fija la energía en reposo modelada; RAPL en reposo solo es descriptivo",
            "cuantiles_retraso": "el arnés registra el histograma por cubetas, no los retrasos individuales: los cuantiles son la cota superior de su cubeta",
        },
        "replicas_bootstrap": replicas, "semilla_bootstrap": SEMILLA,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--registros", default=str(SOLUCION))
    parser.add_argument("--salida", default=str(RESULTADOS))
    parser.add_argument("--replicas", type=int, default=REPLICAS)
    parser.add_argument("--contraste", default=str(SOLUCION), help="directorio con e1Registro.json.gz y s2Registro.json.gz (α de contraste)")
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar)))
    texto = json.dumps(analizar(args.registros, args.replicas, args.contraste), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = Path(args.salida).read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    Path(args.salida).write_text(texto)
    print(args.salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
