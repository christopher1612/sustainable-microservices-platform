"""Celdas de la validación V1 (07 §7.1): una sola fuente para la verdad de referencia y los planes del arnés.

    python3 plataforma/refactor/v1/celdas.py escribir     # verdad.json, campana/v1.json y campana/v1-ob.json
    python3 plataforma/refactor/v1/celdas.py comprobar    # código 1 si alguno no está al día
    python3 plataforma/refactor/v1/celdas.py continuar --sistema S --registro R --nombre N --out O --plan P
        # plan con las celdas que el registro R no tiene completas y válidas

Cada celda es (inyección, dosis, sistema): sus banderas (las del espécimen y las del sistema), el censo que la
captura (viajes, tasa, semilla), si lleva ventana de silencio trazada (R3) o ventana medida (R1, por `cpu.stat`),
el archivo de declaraciones con que se recolecta y el estado esperado de cada candidato inyectado según la
tabla inscrita, más los colaterales previstos por construcción (otros candidatos del mismo espécimen cuyo
estado también se deduce de la especificación; no cuentan en las métricas de §7.1 y, si se emiten, se listan
para la adjudicación como cualquier otro disparo no inyectado).

Los cálculos previos que pide la tabla quedan en la verdad: `h_inter` de cada cardinalidad de claves con
la simulación de 01 §1.4.4 sobre el calendario determinista del generador (`generador_abierto.programa`
con la tasa, la duración y la semilla de la celda) y su sensibilidad a la duración de las lecturas y a la fase.
"""

import argparse
import copy
import json
import sys
from fractions import Fraction
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "plataforma"))
from entorno import generador_abierto as ga  # noqa: E402
from refactor.v1 import especimen as esp  # noqa: E402

AQUI = Path(__file__).resolve().parent
VERDAD = AQUI / "verdad.json"
REFERENCIAS = AQUI / "referencias.json"
CAMPANA = RAIZ / "plataforma" / "entorno" / "campana"
DECL = "plataforma/refactor/v1/declaraciones"
OP = "GET /v1/viaje"
TAU_S = 45.0
DURACION_LECTURA_S = 0.005
SEMILLA_BASE = 20261115

SISTEMAS = {
    "sock-shop": {
        "ns": "ss-x", "plan": "v1.json", "nodeport_especimen": 30113, "nodeport_sistema": 30103,
        "overlay": "plataforma/entorno/campana/v1-ss-x", "overlay_s4": "plataforma/entorno/campana/v1-ss-x-s4",
        "overlay_final": "plataforma/entorno/campana/ss-x",
        "banderas": [
            {"servicio": "orders", "puerto": 8080, "ruta": "/admin/brazo", "estado": "/admin/estado",
             "cuerpo": {"agregacion": False, "proyeccion": False}},
            {"servicio": "user", "puerto": 80, "ruta": "/admin/brazo", "estado": "/admin/estado",
             "cuerpo": {"lectura_descartada": True, "proyeccion": False, "relleno_kib": 0}},
        ],
        "control": {"viajes": 150, "tasa": 1.5, "silencio": True},
    },
    "online-boutique": {
        "ns": "ob-x", "plan": "v1-ob.json", "nodeport_especimen": 30114, "nodeport_sistema": 30110,
        "overlay": "plataforma/entorno/campana/v1-ob-x", "overlay_final": "plataforma/entorno/campana/ob-x",
        "banderas": [
            {"servicio": "frontend", "puerto": 8080, "ruta": "/admin/brazo", "estado": "/admin/estado",
             "cuerpo": {"lote": False, "divisas_en_proceso": False}},
            {"servicio": "checkoutservice", "puerto": 8081, "ruta": "/admin/brazo", "estado": "/admin/estado",
             "cuerpo": {"lote": False, "divisas_en_proceso": False}},
        ],
        "control": {"viajes": 40, "tasa": 2.0, "silencio": False},
    },
}
AMBOS = ("sock-shop", "online-boutique")

# Censos del espécimen: R2 y R4 120 viajes a 4/s (30 s; 120 es múltiplo de 4, la frontera de la rama es exacta);
# R1 a 2/s (con 15 ms de CPU por llamada el proveedor estrangulado queda al 60 % de su cuota); R3 con 120 s de
# meseta; R5 600 lecturas a 5/s (120 s), para que cada clave de K = 100 se lea 6 veces.
CENSO_R2 = {"viajes": 120, "tasa": 4.0}
CENSO_R1 = {"viajes": 120, "tasa": 2.0}
CENSO_R3 = {"viajes": 240, "tasa": 2.0}
CENSO_R5 = {"viajes": 600, "tasa": 5.0}


def r2(u, v, estado, **calificadores):
    return {"id": f"R2|{OP}|{u}->{v}", "regla": "R2", "estado": estado, "calificadores": calificadores}


def r3(u, v, ep, estado, **extra):
    return {"id": f"R3|{u}->{v}|{ep}", "regla": "R3", "estado": estado, **extra}


# Celdas ------------------------------------------------------------------------------------------

def celdas_tabla():
    """Las celdas en el orden de la tabla inscrita; cada una con los sistemas en que se realiza."""
    out = []

    def celda(id_, fila, nombre, dosis, realizacion, sistemas, **k):
        out.append({"id": id_, "fila": fila, "fila_nombre": nombre, "dosis": dosis, "realizacion": realizacion,
                    "sistemas": list(sistemas), **k})

    E, P = "v1-entrada", "v1-prov"
    for j in (2, 3, 6):
        celda(f"esp-bucle-j{j}", 1, "Bucle de lectura (lote, secuencial)", {"j": j}, "especimen", AMBOS,
              especimen={E: {"op": "bucle", "j": j}}, censo=CENSO_R2,
              inyectados=[r2(E, P, "emitida", variante="lote", clase_temporal="secuencial")])
    for j in (2, 6):
        for res in ("us", "ms"):
            clase = "paralela" if res == "us" else "paralela si los pares se solapan al menos 1 ms; indeterminada si no (§1.3.2)"
            celda(f"esp-par-j{j}-{res}", 2, "Bucle de lectura en paralelo", {"j": j, "resolucion": "1 µs" if res == "us" else "1 ms"},
                  "especimen", AMBOS, especimen={E: {"op": "bucle", "j": j, "paralelo": True, "resolucion_ms": res == "ms"}},
                  censo=CENSO_R2, inyectados=[r2(E, P, "emitida", variante="lote", clase_temporal=clase)])
    for j in (2, 3):
        celda(f"esp-comp-j{j}", 3, "Composición: j puntos de acceso distintos", {"j": j}, "especimen", AMBOS,
              especimen={E: {"op": "comp", "j": j}}, censo=CENSO_R2,
              inyectados=[r2(E, P, "emitida", variante="composicion", clase_temporal="secuencial")])
    celda("ss-comp-j1", 3, "Composición natural de Sock Shop con la agregación encendida (condición limpia)", {"j": 1},
          "sistema", ("sock-shop",), sistema={"orders": {"agregacion": True}}, censo={"viajes": 60, "tasa": 1.5},
          inyectados=[{"id": "R2|POST /orders|orders->user", "regla": "R2", "estado": "no_emitida",
                       "nota": "agregacion encendida: orders hace una sola lectura a user por pedido (M_t = 1)"}])
    celda("ss-comp-j3", 3, "Composición natural de Sock Shop (agregación apagada: cliente, dirección y tarjeta)", {"j": 3},
          "sistema", ("sock-shop",), reutiliza="sis-control",
          inyectados=[{"id": "R2|POST /orders|orders->user", "regla": "R2", "estado": "emitida",
                       "calificadores": {"variante": "composicion"}}])
    for cuartos in (1, 2, 3):
        celda(f"esp-rama-{cuartos}", 4, "Repetición en una rama", {"p": str(Fraction(cuartos, 4)), "j": 3}, "especimen", AMBOS,
              especimen={E: {"op": "rama", "j": 3, "cuartos": cuartos}}, censo=CENSO_R2,
              inyectados=[dict(r2(E, P, "no_emitida" if cuartos == 1 else "emitida"), f_rep=str(Fraction(cuartos, 4)),
                               nota="frontera exacta con p = 1/2: perder una sola traza con la rama la deja en no_emitida" if cuartos == 2 else None)])
    celda("esp-medio-j3", 5, "Repetición entre activaciones", {"j": 3}, "especimen", AMBOS,
          especimen={E: {"op": "medio", "j": 3}}, censo=CENSO_R2, ventana="E4",
          inyectados=[dict(r2("v1-medio", P, "no_emitida"), distribucion_M_t={"1": 120}),
                      r2(E, "v1-medio", "emitida", variante="lote"),
                      {"id": "R1|v1-medio->v1-prov", "regla": "R1", "estado": "emitida", "calificadores": {"variante": "fusion"},
                       "nota": "Cons(v1-prov) = {v1-medio}, R_t = 3; cpu.stat con límite y sin estrangulamiento en la ventana medida; G4 por manifiestos sin autoescalado ni cambio de réplicas"}],
          colaterales=[{"id": "R1|v1-entrada->v1-medio", "estado": "emitida", "nota": "v1-medio también es exclusivo de v1-entrada con R_t = 3"}])
    for estr in (False, True):
        celda("esp-excl-estrangulado" if estr else "esp-excl", 6, "Proveedor exclusivo con repetición por transacción",
              {"j": 2, "trabajo_ms": 15 if estr else 0, "limite_cpu": "100m"}, "especimen", AMBOS,
              especimen={E: {"op": "excl", "j": 2}, "v1-excl": {"trabajo_ms": 15} if estr else {}}, censo=CENSO_R1, ventana="E2",
              inyectados=[{"id": "R1|v1-entrada->v1-excl", "regla": "R1", "estado": "bloqueada" if estr else "emitida",
                           "calificadores": {"variante": "fusion"}, **({"guarda": "G1b"} if estr else {}),
                           "nota": ("15 ms de CPU por petición con 10 ms de cuota por periodo de 100 ms: θ(v1-excl) ≥ 1/20" if estr
                                    else "sin estrangulamiento: θ = 0 con peticiones de ~1 ms")}],
              colaterales=[{"id": f"R2|{OP}|v1-entrada->v1-excl", "estado": "emitida", "nota": "2 llamadas en la misma activación"}])
    for t in (1, 5, 20, 60, 120):
        estado = "emitida" if t <= 20 else "no_emitida"
        celda(f"esp-sondeo-T{t}", 7, "Sondeo ocioso en un punto de acceso propio", {"T_s": t}, "especimen", ("online-boutique",),
              especimen={"v1-panel": {"sondeo_s": t}}, censo=CENSO_R3, silencio=True,
              inyectados=[r3("v1-panel", P, "GET /estado", estado, n_s_esperado=_n_s_panel(t),
                             nota="n_s fijado por la fase: el temporizador vuelve a empezar con las banderas de la ventana de silencio")])
        celda(f"s4-sondeo-T{t}", 7, "Sondeo ocioso en un punto de acceso propio (caso construido S4: seguimiento → envios)",
              {"T_s": t}, "sistema (caso construido S4)", ("sock-shop",), s4={"periodo_ms": t * 1000}, censo=CENSO_R3, silencio=True,
              consultar=["seguimiento"], declaraciones="sistema", especimen_trazas=False,
              inyectados=[r3("seguimiento", "envios", "GET /envios/estado", estado,
                             nota=("fase no controlada: con D_s = 61 s, n_s = 2 con probabilidad 1/60" if t == 60 else None))])
    celda("esp-salud", 8, "Sondeo de salud a 1 Hz en /health", {"T_s": 1}, "especimen", AMBOS,
          especimen={"v1-sonda": {"salud_s": 1}}, censo=CENSO_R3, silencio=True,
          inyectados=[r3("v1-sonda", P, "GET /health", "sin_candidato", nota="ruta de salud: no forma llamada (01 §1.1)")])
    celda("esp-sondeo-util", 9, "Sondeo sobre una arista que también lleva trabajo útil", {"T_s": 1, "tasa": 2.0}, "especimen", AMBOS,
          especimen={E: {"sondeo_s": 1}}, censo=CENSO_R3, silencio=True,
          inyectados=[r3(E, P, "GET /estado", "emitida", q_arista_esperado=str(Fraction(1, 1 + 2))),
                      r3(E, P, "GET /items/{id}", "no_emitida", nota="trabajo útil: n_s = 0")])
    for kib in (0, 1, 4, 16, 64):
        estado = "no_emitida" if kib <= 1 else "emitida"
        celda(f"esp-perfil-{kib}", 10, "Relleno en un campo declarado no usado", {"relleno_kib": kib}, "especimen", AMBOS,
              especimen={E: {"op": "perfil"}, P: {"relleno_kib": kib}}, censo=CENSO_R2,
              inyectados=[{"id": "R4|v1-entrada->v1-prov|GET /perfil/{id}|respuesta", "regla": "R4", "estado": estado,
                           "beta_esperado": esp.PERFIL_BASE_B + (esp.RELLENO_EXTRA_B + 1024 * kib if kib else 0)}])
        if kib == 1:
            continue  # tesis-user-x solo admite relleno_kib en {0, 4, 16, 64} (las dosis de S3): 1 KiB solo en el espécimen
        celda(f"ss-relleno-{kib}", 10, "Relleno en un campo declarado no usado (orders → user, bandera relleno_kib)",
              {"relleno_kib": kib}, "sistema", ("sock-shop",), sistema={"user": {"relleno_kib": kib}}, censo={"viajes": 60, "tasa": 1.5},
              inyectados=[{"id": "R4|orders->user|GET /customers/{id}|respuesta", "regla": "R4", "estado": estado,
                           "beta_esperado": 389 + (esp.RELLENO_EXTRA_B + 1024 * kib if kib else 0),
                           "nota": "tesis-user-x solo añade el relleno al documento del cliente (api/transport.go), no a la dirección ni a la tarjeta"}],
              colaterales=[{"id": f"R4|orders->user|{ep}|respuesta", "estado": "no_emitida", "nota": f"sin relleno: β = {b} B < 1448"}
                           for ep, b in (("GET /addresses/{id}", 259), ("GET /cards/{id}", 226))])
    for k in (10, 100, 1000):
        celda(f"esp-cache-K{k}", 11, "Lecturas idénticas con caché ideal conocida", {"K": k, "tau_s": TAU_S, "tasa": CENSO_R5["tasa"]},
              "especimen", AMBOS, especimen={E: {"op": "cache", "k": k}}, censo=CENSO_R5,
              inyectados=[{"id": "R5|v1-entrada->v1-prov|GET /datos/{id}", "regla": "R5", "estado": "por_h_inter"}])
    celda("esp-cache-escrituras", 12, "Lecturas idénticas con escrituras al recurso", {"K": 10, "escritura_s": 60}, "especimen", AMBOS,
          especimen={E: {"op": "cache", "k": 10, "escritura_s": 60}}, censo=CENSO_R5,
          inyectados=[{"id": "R5|v1-entrada->v1-prov|GET /datos/{id}", "regla": "R5", "estado": "no_emitida", "W_minimo": 1}])
    celda("esp-cache-no-tolera", 13, "Lecturas idénticas con G5 no_tolera", {"K": 10}, "especimen", AMBOS,
          reutiliza="esp-cache-K10", declaraciones="especimen-no-tolera",
          inyectados=[{"id": "R5|v1-entrada->v1-prov|GET /datos/{id}", "regla": "R5", "estado": "bloqueada", "guarda": "G5"}])
    celda("sis-control", 14, "Control: sistema sin inyección", {}, "sistema", AMBOS, inyectados=[], control="referencia")
    celda("sis-ajeno", 15, "Control metamórfico: par de servicios ajeno con tráfico propio", {"ajeno_hz": 10}, "sistema", AMBOS,
          ajeno_hz=10, inyectados=[], control="P1",
          colaterales=[{"id": "R2|propia v1-ajeno-a ajeno viaje|v1-ajeno-a->v1-ajeno-b", "estado": "no_emitida", "nota": "una llamada por activación"},
                       {"id": "R1|v1-ajeno-a->v1-ajeno-b", "estado": "no_emitida", "nota": "R_t = 1"}])
    return out


def _n_s_panel(t, reposo_s=30, arranque_s=2, medida_s=61):
    """Disparos del temporizador de v1-panel en la ventana de silencio: a k·T de las banderas, ventana en [32, 93] s."""
    return sum(1 for k in range(1, 1000) if reposo_s + arranque_s <= k * t < reposo_s + arranque_s + medida_s)


# Cálculos previos -----------------------------------------------------------------------------------

def simular_h_inter(lecturas, tau_us):
    """01 §1.4.4 para una instancia: [(t0, id, t1, traza, clave)] -> (aciertos entre trazas, aciertos, lecturas)."""
    entradas, llenador = {}, {}
    aciertos = inter = 0
    for t0, ident, t1, traza, clave in sorted(lecturas):
        if clave in entradas and t0 < entradas[clave]:
            aciertos += 1
            inter += llenador[clave] != traza
        else:
            entradas[clave] = t1 + tau_us
            llenador[clave] = traza
    return inter, aciertos, len(lecturas)


def calendario_cache(k, viajes, tasa, semilla, duracion_lectura_s=DURACION_LECTURA_S, fase=None):
    """Lecturas de la celda de caché: llegada i del programa uniforme, clave i mod K, una traza por llegada."""
    instantes = ga.programa(tasa, viajes / tasa, semilla, "uniforme")
    if fase is not None:
        instantes = [fase + i / tasa for i in range(len(instantes))]
    d = int(duracion_lectura_s * 1e6)
    return [(int(t * 1e6), i, int(t * 1e6) + d, i, i % k) for i, t in enumerate(instantes)]


def h_inter_esperada(k, viajes, tasa, semilla):
    """h_inter con su sensibilidad a la duración de la lectura (1 ms a 1 s) y a la fase del programa."""
    inter, aciertos, n = simular_h_inter(calendario_cache(k, viajes, tasa, semilla), int(TAU_S * 1e6))
    h = Fraction(inter, n)
    variantes = set()
    for d in (0.001, 0.05, 0.5, 0.95):
        for fase in (0.0, 0.1 / tasa, 0.9 / tasa):
            vi, _, vn = simular_h_inter(calendario_cache(k, viajes, tasa, semilla, d, fase), int(TAU_S * 1e6))
            variantes.add(Fraction(vi, vn))
    return {"h_inter": str(h), "h_inter_decimal": round(float(h), 4), "aciertos": aciertos, "lecturas": n, "claves": min(k, n),
            "estable": variantes == {h}, "estado": "emitida" if h >= Fraction(1, 2) else "no_emitida",
            "calendario": {"tasa": tasa, "viajes": viajes, "semilla": semilla, "proceso": "uniforme", "tau_s": TAU_S,
                           "duracion_lectura_s": DURACION_LECTURA_S, "sensibilidad": "duración 1 ms–0,95 s y fase 0–0,9 del paso"}}


# Banderas y planes ------------------------------------------------------------------------------------

def banderas_brazo(celda, sistema):
    """Las banderas completas del brazo: las del sistema (por omisión salvo las de la celda) y las del espécimen."""
    conf = SISTEMAS[sistema]
    out = []
    for b in conf["banderas"]:
        b = copy.deepcopy(b)
        b["cuerpo"].update((celda.get("sistema") or {}).get(b["servicio"], {}))
        out.append(b)
    traza_especimen = celda["realizacion"] == "especimen" and celda.get("especimen_trazas", True)
    for servicio in esp.SERVICIOS:
        cuerpo = dict((celda.get("especimen") or {}).get(servicio, {}))
        if traza_especimen or (celda.get("ajeno_hz") and servicio in ("v1-ajeno-a", "v1-ajeno-b")):
            cuerpo["trazas"] = True
        out.append({"servicio": servicio, "puerto": esp.PUERTO_POR_OMISION, "ruta": "/admin/brazo", "estado": "/admin/estado",
                    "cuerpo": {**esp.POR_DEFECTO, **cuerpo}})
    if celda.get("s4"):
        out.append({"servicio": "seguimiento", "puerto": 8080, "ruta": "/admin/brazo", "estado": "/admin/estado",
                    "cuerpo": {"modo": "sondeo", "periodo_ms": celda["s4"]["periodo_ms"], "trazas": True}})
        out.append({"servicio": "envios", "puerto": 8080, "ruta": "/admin/brazo", "estado": "/admin/estado",
                    "cuerpo": {"modo": "sondeo", "demora_ms": 0, "trazas": True}})
    return out


def censo_de(celda, sistema):
    if celda.get("censo"):
        return dict(celda["censo"])
    control = SISTEMAS[sistema]["control"]
    return {"viajes": control["viajes"], "tasa": control["tasa"]}


def silencio_de(celda, sistema):
    if celda["id"] in ("sis-control", "sis-ajeno"):
        return SISTEMAS[sistema]["control"]["silencio"]
    return bool(celda.get("silencio"))


def variante_de(celda, sistema):
    if celda["realizacion"].startswith("sistema") and not celda.get("s4"):
        v = {"tipo": "sistema", "sistema": sistema, "nodeport": SISTEMAS[sistema]["nodeport_sistema"]}
        if celda.get("ajeno_hz"):
            v["ajeno_hz"] = celda["ajeno_hz"]
        return v
    v = {"tipo": "especimen"}
    if celda.get("consultar"):
        v["consultar"] = list(celda["consultar"])
    return v


def celdas_de(sistema):
    return [c for c in celdas_tabla() if sistema in c["sistemas"]]


def semilla_de(sistema, celda_id):
    ids = [c["id"] for c in celdas_tabla()]
    return SEMILLA_BASE + 100 * AMBOS.index(sistema) + ids.index(celda_id)


def duracion_paso_s(celda, sistema, ventana):
    if celda.get("reutiliza"):
        return 0
    c = censo_de(celda, sistema)
    s = c["viajes"] / c["tasa"] + 25
    if silencio_de(celda, sistema):
        s += ventana["reposo_s"] + 2 + ventana["medida_s"] + 15
    if celda.get("ventana"):
        s += ventana["reposo_s"] + 2 + ventana["medida_s"] + 20
    return s


def plan(sistema):
    conf = SISTEMAS[sistema]
    ventana = {"reposo_s": 30, "rampa_s": 0, "medida_s": 61, "drenaje_max_s": 60, "drenaje_nucleos": 0.1, "muestreo_memoria_s": 5}
    celdas = celdas_de(sistema)
    brazos = {c["id"]: {"copia": conf["ns"], "banderas": banderas_brazo(c, sistema)} for c in celdas if not c.get("reutiliza")}
    brazos["calentar"] = {"copia": conf["ns"], "banderas": banderas_brazo({"id": "calentar", "realizacion": "sistema"}, sistema)}
    pasos = [{"id": "pre", "tipo": "precondiciones"},
             {"id": "desplegar", "tipo": "aplicar", "overlays": [conf["overlay"]], "podar": True, **({"replicas": 1} if sistema == "online-boutique" else {})}]
    if sistema == "sock-shop":
        pasos.append({"id": "trazado-on", "tipo": "trazado", "copia": conf["ns"], "encender": True, "todo": True})
    pasos.append({"id": "sis-calentar", "tipo": "censo", "copia": conf["ns"], "brazo": "calentar", "viajes": 90 if sistema == "sock-shop" else 40,
                  "tasa": 1.5 if sistema == "sock-shop" else 2.0, "semilla": SEMILLA_BASE - 1, "limite": 5000,
                  "variante": {"tipo": "sistema", "sistema": sistema, "nodeport": conf["nodeport_sistema"]},
                  "nota": "calentamiento del sistema tras desplegar y conmutar el trazado; no se analiza"})
    s4 = [c for c in celdas if c.get("s4")]
    for c in celdas:
        if c.get("reutiliza") or c.get("s4"):
            continue
        pasos += pasos_celda(c, sistema)
    if s4:
        pasos.append({"id": "desplegar-s4", "tipo": "aplicar", "overlays": [conf["overlay_s4"]], "podar": True})
        for c in s4:
            pasos += pasos_celda(c, sistema)
        pasos.append({"id": "retirar-s4", "tipo": "aplicar", "overlays": [conf["overlay"]], "podar": True})
    if sistema == "sock-shop":
        pasos.append({"id": "trazado-off", "tipo": "trazado", "copia": conf["ns"], "encender": False, "todo": True, "overlay": conf["overlay"]})
        pasos.append({"id": "restaurar", "tipo": "aplicar", "overlays": [conf["overlay_final"]], "podar": True})
    else:
        pasos.append({"id": "restaurar", "tipo": "aplicar", "overlays": [conf["overlay_final"]], "podar": True, "replicas": 0})
    captura_s = sum(duracion_paso_s(c, sistema, ventana) for c in celdas)
    despliegue_s = 900 if sistema == "sock-shop" else 600
    return {
        "nombre": "v1" if sistema == "sock-shop" else "v1-ob",
        "descripcion": (f"V1 en {sistema} (documentacion/solucion/protocoloV1.md): antipatrones inyectados con verdad de referencia "
                        "(plataforma/refactor/v1/verdad.json). Censos estructurales con el trazado encendido, sin energía: una celda por "
                        "inyección y dosis, con su ventana de silencio trazada (R3) o su ventana medida (R1, cpu.stat) donde la fila la "
                        "necesita y el volcado crudo guardado. Generado por plataforma/refactor/v1/celdas.py; no editar a mano."),
        "borrador": True,
        "duracion_estimada": {"celdas": len([c for c in celdas if not c.get("reutiliza")]), "captura_h": round(captura_s / 3600, 2),
                              "total_h": round((captura_s + despliegue_s + 600) / 3600, 2),
                              "desglose": "censos, silencios y ventanas medidas de las celdas (captura_h); despliegue, conmutación del trazado y "
                                          "calentamiento 0,15–0,25 h; recolección y diagnóstico de todas las celdas unos 10 min"},
        "out": f"material-local/campanas/v1/{'v1' if sistema == 'sock-shop' else 'v1-ob'}.json",
        "sistema": sistema,
        "perfil": {"censo": "censo_v1", "cuentas": False, "reglas": [],
                   **({"esperar_http": {"servicios": ["carts", "orders", "shipping"], "ruta": "/health"}} if sistema == "sock-shop" else {})},
        "generador": {"ruta": "plataforma/refactor/v1/viaje_v1.py", "opciones": {"proceso": "uniforme"}},
        "precondiciones": {"base": "humo", "temp_max_c": 99.0, "proceso_ajeno_max_nucleos": 1.5, "ajenos_total_max_nucleos": 3.0},
        "ventana": ventana,
        "copias": {conf["ns"]: {"nodeport": conf["nodeport_especimen"]}},
        "brazos": brazos,
        "niveles": [{"nombre": "E2", "tasa": 2.0}, {"nombre": "E4", "tasa": 4.0}, {"nombre": "S0", "sin_carga": True}],
        "pasos": pasos,
    }


def pasos_celda(c, sistema):
    conf = SISTEMAS[sistema]
    censo = censo_de(c, sistema)
    paso = {"id": c["id"], "tipo": "censo", "copia": conf["ns"], "brazo": c["id"], **censo, "semilla": semilla_de(sistema, c["id"]),
            "limite": 5000, "variante": variante_de(c, sistema)}
    if silencio_de(c, sistema):
        paso["silencio"] = "S0"
    out = [paso]
    if c.get("ventana"):
        out.append({"id": f"{c['id']}-v", "tipo": "ventana", "brazo": c["id"], "nivel": c["ventana"]})
    return out


# Verdad ---------------------------------------------------------------------------------------------

def declaraciones_de(celda, sistema):
    nombre = celda.get("declaraciones") or ("sistema" if celda["realizacion"].startswith("sistema") else "especimen")
    return f"{DECL}/{sistema}.json" if nombre == "sistema" else f"{DECL}/{nombre}.json"


def verdad():
    referencias = json.loads(REFERENCIAS.read_text()) if REFERENCIAS.is_file() else {}
    filas = []
    for sistema in AMBOS:
        for c in celdas_de(sistema):
            censo_id = c.get("reutiliza") or c["id"]
            fuente = next(x for x in celdas_de(sistema) if x["id"] == censo_id)
            censo = censo_de(fuente, sistema)
            inyectados = []
            previos = {}
            for x in c["inyectados"]:
                x = {k: v for k, v in x.items() if v is not None}
                if x["estado"] == "por_h_inter":
                    previos = h_inter_esperada(c["dosis"]["K"], censo["viajes"], censo["tasa"], semilla_de(sistema, censo_id))
                    x["estado"] = previos["estado"]
                    x["h_inter"] = previos["h_inter"]
                inyectados.append(x)
            fila = {
                "celda": c["id"], "sistema": sistema, "fila": c["fila"], "fila_nombre": c["fila_nombre"], "dosis": c["dosis"],
                "realizacion": c["realizacion"], "censo": censo_id, "silencio": f"{censo_id}-silencio" if silencio_de(fuente, sistema) else None,
                "ventana_medida": f"{censo_id}-v" if fuente.get("ventana") else None,
                "declaraciones": declaraciones_de(c, sistema), "reutiliza": c.get("reutiliza"),
                "inyectados": inyectados, "colaterales": c.get("colaterales", []),
            }
            if previos:
                fila["calculo_previo"] = previos
            if c.get("control"):
                fila["control"] = c["control"]
                if c["control"] == "referencia":
                    fila["referencia"] = referencias.get(sistema)
                else:
                    fila["comparar_con"] = "sis-control"
            filas.append(fila)
    return {
        "esquema": "plataforma/v1-verdad", "version": "1.0.0",
        "fuente": "documentacion/mejora/especificacion/07-validacion-prevista.md §7.1 (tabla inscrita); plataforma/refactor/v1/celdas.py",
        "parametros": {"m_min": "2", "phi_rep": "1/2", "N_min": 30, "n_s_min": 2, "D_s_min_s": 60, "q_min": "1/2", "beta_min": 1448,
                       "u_min": "1/2", "h_min": "1/2", "eps_var": "1/20", "theta_sat": "1/20", "eps_cal": "1/20", "tau_s": TAU_S},
        "estados": ["emitida", "no_emitida", "abstenida", "bloqueada", "sin_candidato"],
        "celdas": filas,
    }


def textos():
    return {VERDAD: json.dumps(verdad(), indent=1, ensure_ascii=False) + "\n",
            CAMPANA / SISTEMAS["sock-shop"]["plan"]: json.dumps(plan("sock-shop"), indent=1, ensure_ascii=False) + "\n",
            CAMPANA / SISTEMAS["online-boutique"]["plan"]: json.dumps(plan("online-boutique"), indent=1, ensure_ascii=False) + "\n"}


FIJOS = ("pre", "desplegar", "trazado-on", "sis-calentar", "desplegar-s4", "retirar-s4", "trazado-off", "restaurar")


def plan_restante(sistema, registro, nombre, out):
    """Plan con solo las celdas que el registro no tiene completas y válidas, con los pasos de despliegue y retirada.

    Las celdas, sus banderas, censos y semillas son las del plan inscrito (no se tocan). Una celda cuyo censo no
    terminó (`error`) o perdió trazas por un reinicio de Jaeger (`jaeger_estable` falso) cuenta como no capturada:
    es su única repetición (protocoloV1.md §5).
    """
    base = plan(sistema)
    pasos_reg = registro.get("steps") or {}

    def hecho(paso):
        fila = pasos_reg.get(paso["id"])
        if not fila or not fila.get("final"):
            return False
        if paso["tipo"] == "censo":
            return not fila.get("error") and fila.get("jaeger_estable") is not False
        return True

    celdas_pendientes = {p["id"] for p in base["pasos"] if p["tipo"] == "censo" and p["id"] != "sis-calentar" and not hecho(p)}
    pasos = []
    for p in base["pasos"]:
        if p["id"] in FIJOS or p["id"] in celdas_pendientes or (p["tipo"] == "ventana" and p["brazo"] in celdas_pendientes):
            pasos.append(p)
    if not any(p["id"].startswith("s4-") for p in pasos):
        pasos = [p for p in pasos if p["id"] not in ("desplegar-s4", "retirar-s4")]
    usados = {p.get("brazo") for p in pasos if p.get("brazo")}
    base.update({"nombre": nombre, "out": out, "pasos": pasos, "brazos": {k: v for k, v in base["brazos"].items() if k in usados},
                 "descripcion": base["descripcion"] + f" Continuación: solo las celdas que el registro {registro.get('meta', {}).get('params', {}).get('out')} "
                                "no tiene completas y válidas, con sus mismas banderas, censos y semillas."})
    base.pop("duracion_estimada", None)
    return base


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("orden", choices=("escribir", "comprobar", "continuar"))
    ap.add_argument("--sistema", choices=AMBOS)
    ap.add_argument("--registro")
    ap.add_argument("--nombre")
    ap.add_argument("--out")
    ap.add_argument("--plan")
    args = ap.parse_args(argv)
    if args.orden == "continuar":
        registro = json.loads(Path(args.registro).read_text())
        p = plan_restante(args.sistema, registro, args.nombre, args.out)
        Path(args.plan).write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n")
        print(" ".join(x["id"] for x in p["pasos"]))
        return 0
    desfasados = []
    for ruta, texto in textos().items():
        if args.orden == "escribir":
            ruta.write_text(texto)
        elif not ruta.is_file() or ruta.read_text() != texto:
            desfasados.append(str(ruta.relative_to(RAIZ)))
    if desfasados:
        print("no están al día: " + ", ".join(desfasados))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
