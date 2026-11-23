"""Inscripción de B1, B2 y B3 con los datos de B0 y de la carga de imágenes (cadena B-E1 → B1 → B2 → B3).

    python3 plataforma/entorno/inscribir_b.py b1 --fecha AAAA-MM-DD
    python3 plataforma/entorno/inscribir_b.py b2 --fecha AAAA-MM-DD [--registro-be1 material-local/campanas/b-e1/b-e1.json]
    python3 plataforma/entorno/inscribir_b.py b3 --fecha AAAA-MM-DD
    python3 plataforma/entorno/inscribir_b.py be1 [--registro-be1 …]   # solo la comprobación de equivalencia de B-E1

Fuentes:
- `documentacion/solucion/b0Resultados.json`: niveles, efecto mínimo detectable, semianchos de los A/A y
  efecto de copia;
- `plataforma/entorno/campana/imagenes-boutique.json`: identificadores de las imágenes cargadas;
- parámetros de E0: frecuencia de referencia 2 507 475 kHz y umbral de fallos mayores 10.

Cada inscripción quita el borrador del plan, escribe los datos en el estado del protocolo y deja el plan
validado (`campana.validar_plan`). Sale con 3 si un criterio inscrito no se cumple:
- B2 y B3: criterio de aborto de B0 §8, el semiancho del A/A frente al 50 % de la reducción esperada;
- B2: la equivalencia de B-E1, que es su condición previa.

**B-E1 en la cadena.** La comprobación que hace la cadena es el criterio inscrito de B-E1 (TOST ±1 % sobre el
CPU del espacio de nombres por viaje, `protocoloBE1.md` §1), calculado aquí sobre su registro. No sustituye
su análisis completo.
"""

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno.analisis_e1 import hodges_lehmann, leer
from entorno.campana import validar_plan

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
CAMPANA = RAIZ / "plataforma" / "entorno" / "campana"
B0 = SOLUCION / "b0Resultados.json"
IMAGENES = CAMPANA / "imagenes-boutique.json"
REGISTRO_BE1 = RAIZ / "material-local" / "campanas" / "b-e1" / "b-e1.json"
E0 = {"freq_ref_khz": 2507475, "umbral_majfault": 10}
# Reducción esperada en llamadas por viaje (informe 11 §7.4 la define en llamadas): 89 → 65 (B2, lote) y 89 → 64 (B3).
REDUCCION_ESPERADA = {"b2": 24 / 89, "b3": 25 / 89}
MARGEN_BE1 = 0.01
SIN_SOCK_SHOP = ('test -z "$(kubectl -n sock-shop get pods --no-headers 2>/dev/null)" && '
                 'test -z "$(kubectl -n ss-x get pods --no-headers 2>/dev/null)"')
PROMETHEUS_0 = 'test "$(kubectl -n monitoring get prometheus k8s -o jsonpath={.spec.replicas})" = 0'


def coma(x, d=None):
    return (f"{x:.{d}f}" if d is not None else f"{x:g}").replace(".", ",")


def pct(x, d=2):
    """Efecto con signo (−0,34 %, +0,78 %)."""
    return f"{'+' if x > 0 else '−' if x < 0 else ''}{coma(100 * abs(x), d)} %"


def mag(x, d=2):
    """Magnitud sin signo (semianchos, reducciones, efectos mínimos)."""
    return f"{coma(100 * abs(x), d)} %"


def _cambiar(texto, viejo, nuevo):
    if texto.count(viejo) != 1:
        raise SystemExit(f"no aparece exactamente una vez: {viejo[:70]}")
    return texto.replace(viejo, nuevo)


def lista_ids(imagenes, sufijo):
    return "; ".join(f"`{k}` `{v['id']}`" for k, v in sorted(imagenes["imagenes"].items()) if k.endswith(sufijo))


def con_parametros_e0(plan):
    """El plan con freq_ref_khz, umbral_majfault y parametros_e0 tras `ventana`, como en b0.json y b-e1.json."""
    if "freq_ref_khz" in plan:
        return plan
    out = {}
    for k, v in plan.items():
        out[k] = v
        if k == "ventana":
            out.update(E0)
            out["parametros_e0"] = {"fuente": "documentacion/solucion/e0.md y e0Resultados.json (E0, 2026-11-15)", **E0,
                                    "reglas": "sin reglas_e0: no hay referencia de reposo de una copia de Online Boutique; drenaje por CPU de "
                                              "la copia por debajo de drenaje_nucleos (protocoloB0.md, estado)"}
    return out


def niveles(plan, b0):
    n = b0["decision_be1"]["niveles"]
    for nv in plan["niveles"]:
        if nv["nombre"] in n:
            nv["tasa"] = float(n[nv["nombre"]])
    return n


def comprobar_b0(b0):
    if not b0["decision_be1"]["seguir"]:
        raise SystemExit("B0 no dio el visto bueno (decision_be1): " + "; ".join(b0["decision_be1"]["motivos"]))


def criterio_b0(b0, campana):
    """§8 de protocoloB0.md: semiancho del IC 95 % del A/A frente al 50 % de la reducción esperada."""
    aa = b0["aa_una_copia" if campana == "b2" else "aa_entre_copias"]["pares"]["cpu_namespace"]
    semiancho = aa["semiancho_ic95"]
    return {"semiancho": semiancho, "reduccion_esperada": REDUCCION_ESPERADA[campana], "cumple": semiancho <= 0.5 * REDUCCION_ESPERADA[campana],
            "reduccion_cpu_minima": 2 * semiancho}


def equivalencia_be1(registro):
    """Criterio inscrito de B-E1: por bloque completo, d = log(media_B / media_A) del CPU del espacio de nombres por viaje."""
    grupos = {}
    for sid, p in registro["steps"].items():
        if isinstance(p, dict) and p.get("type") == "window":
            f = p["attempts"][-1]
            grupos.setdefault((sid.split("-")[0], f["level"], f["block"]), []).append(f)
    ds = []
    for filas in grupos.values():
        v = [f for f in filas if f.get("valid")]
        y = {br: [f["counters"]["cpu"][f["namespace"]]["_total"]["cpu_s"] / f["journeys"]["orders_in_window"] for f in v if f["arm"] == br]
             for br in ("A", "B")}
        if len(y["A"]) == 2 and len(y["B"]) == 2:
            ds.append(math.log(statistics.fmean(y["B"]) / statistics.fmean(y["A"])))
    if len(ds) < 6:
        return {"n_bloques": len(ds), "equivalente": False, "motivo": "menos de 6 bloques completos"}
    hl, bajo, alto = hodges_lehmann(ds, 0.90)
    li, ls = math.log(1 - MARGEN_BE1), math.log(1 + MARGEN_BE1)
    return {"n_bloques": len(ds), "hl_relativo": round(math.exp(hl) - 1, 6),
            "ic90_relativo": [round(math.exp(bajo) - 1, 6), round(math.exp(alto) - 1, 6)] if bajo is not None else None,
            "equivalente": bajo is not None and li <= bajo and alto <= ls}


def _validar(plan):
    errores = validar_plan(plan)
    if errores:
        raise SystemExit(f"{plan['nombre']} no valida: {errores}")


def _guardar(ruta, plan, protocolo, texto):
    """Escribe el plan y el protocolo solo cuando los dos están listos."""
    Path(ruta).write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n")
    Path(protocolo).write_text(texto)


def _estado(texto, hasta, nuevo):
    viejo = texto[texto.index("**Estado: borrador para inscribir.**"):texto.index(hasta)]
    return texto.replace(viejo, nuevo)


def entorno(b0, imagenes, fecha):
    return (f"Sock Shop (`sock-shop` y `ss-x`) a cero y Prometheus a 0 réplicas, comprobados por el plan; kernel {', '.join(b0['kernel'])}; "
            f"imágenes cargadas en los tres nodos el {imagenes['utc_carga']} (`plataforma/entorno/campana/imagenes-boutique.json`)")


def inscribir_b1(b0, imagenes, fecha, plan=CAMPANA / "b1.json", protocolo=SOLUCION / "protocoloB1.md"):
    p = json.loads(Path(plan).read_text())
    if not p.get("borrador"):
        raise SystemExit("b1.json ya está inscrito")
    p["borrador"] = False
    p["descripcion"] = _cambiar(p["descripcion"], " Borrador.", "")
    _validar(p)
    s = Path(protocolo).read_text()
    s = _estado(s, "Sin energía ni CPU", (
        f"**Estado: inscrito el {fecha}, antes de capturar, en la cadena B-E1 → B1 → B2 → B3.** Imágenes de la tesis cargadas en los tres "
        f"nodos el {imagenes['utc_carga']} (`plataforma/entorno/campana/imagenes-boutique.json`): {lista_ids(imagenes, '-x')}. "
        f"Decidido antes de inscribir: B1 no toma los parámetros de E0 (frecuencia de referencia, umbral de fallos mayores). Sus reglas de "
        f"validez son las de la sección 5, porque no mide CPU ni energía. El entorno es el de la serie B (`protocoloB0.md`, estado). "))
    _guardar(plan, p, protocolo, s)
    return {"b1": "inscrito"}


def inscribir_b2(b0, imagenes, fecha, be1, plan=CAMPANA / "b2.json", protocolo=SOLUCION / "protocoloB2.md"):
    comprobar_b0(b0)
    criterio = criterio_b0(b0, "b2")
    if not criterio["cumple"]:
        raise SystemExit(f"B2 no cumple el criterio de aborto de B0 §8: {criterio}")
    if not be1["equivalente"]:
        raise SystemExit(f"B-E1 no da equivalencia: B2 no se mide por bandera en una copia ({be1})")
    p = json.loads(Path(plan).read_text())
    if not p.get("borrador"):
        raise SystemExit("b2.json ya está inscrito")
    p["borrador"] = False
    n = niveles(p, b0)
    p["descripcion"] = _cambiar(p["descripcion"], " Borrador: niveles provisionales hasta B0.",
                                f" Niveles de B0: L40 = {n['L40']:g} y L75 = {n['L75']:g} viajes/s.")
    p = con_parametros_e0(p)
    if not any(x["id"] == "entorno-b" for x in p["pasos"]):
        i = [x["id"] for x in p["pasos"]].index("pre")
        p["pasos"].insert(i + 1, {"id": "entorno-b", "tipo": "comprobacion", "abortar_si_falla": True, "timeout": 120,
                                  "orden": ["sh", "-c", f'{SIN_SOCK_SHOP} && test -z "$(kubectl -n ob-a get pods --no-headers 2>/dev/null)" && '
                                                        f'test -z "$(kubectl -n ob-b get pods --no-headers 2>/dev/null)" && {PROMETHEUS_0}'],
                                  "nota": "Sock Shop (sock-shop y ss-x) y las copias ob-a y ob-b sin pods y Prometheus a 0 réplicas, por el operador antes de empezar; el plan solo lo comprueba"})
    _validar(p)
    mde = b0["efecto_minimo_detectable"]["B2"]["relativo"]
    r = b0["rodilla"]
    s = Path(protocolo).read_text()
    s = _estado(s, "Rigen E0 (`protocoloE0.md`)", (
        f"**Estado: inscrito el {fecha}, antes de capturar, en la cadena B-E1 → B1 → B2 → B3.** Datos incorporados:\n\n"
        f"- **Niveles de B0** (`b0Resultados.json`): capacidad de trabajo C = {coma(r['capacidad'])} viajes/s; L40 = {coma(n['L40'])} y "
        f"L75 = {coma(n['L75'])} viajes/s.\n"
        f"- **Efecto mínimo detectable** con 16 unidades (B0 §6.2): {mag(mde)} del CPU del espacio de nombres por viaje.\n"
        f"- **Criterio de aborto de B0 §8: se cumple.** El semiancho del IC 95 % del A/A en una copia es {mag(criterio['semiancho'])}, frente al 50 % "
        f"de la reducción esperada, {mag(0.5 * criterio['reduccion_esperada'], 1)} (89 → 65 llamadas por viaje). *Decidido antes de inscribir:* "
        f"la reducción esperada se toma en llamadas, como la define el informe 11 §7.4, porque este protocolo no predice el CPU (sección 1). "
        f"El criterio se cumpliría también con cualquier reducción del CPU de al menos {mag(criterio['reduccion_cpu_minima'])}.\n"
        f"- **Condición previa, B-E1:** equivalencia con el criterio inscrito (TOST ±1 %). HL {pct(be1['hl_relativo'])}, IC 90 % "
        f"[{pct(be1['ic90_relativo'][0])}; {pct(be1['ic90_relativo'][1])}], {be1['n_bloques']} bloques; calculado por la cadena "
        f"(`plataforma/entorno/inscribir_b.py`) sobre el registro de B-E1. B2 se mide por bandera en `ob-x`.\n"
        f"- **Parámetros de E0:** frecuencia de referencia 2 507 475 kHz y umbral de fallos mayores 10.\n"
        f"- *Decidido antes de inscribir:* tolerancia de frecuencia del 15 %, no del 10 % de la serie B (`protocoloB0.md`). Con carga baja la "
        f"frecuencia media sigue a la ocupación de la CPU: en B0 queda entre un 6 % y un 9 % bajo la referencia a 20 viajes/s y un 9,9 % a "
        f"10 viajes/s; en B-E1, a 12,5 viajes/s, entre un 6 % y un 11,4 % en los dos brazos, y la regla del 10 % invalidó ventanas L40 sin "
        f"anomalía del anfitrión (`protocoloBE1.md` §10). Un brazo con menos CPU por viaje bajaría más la frecuencia, de modo que con el "
        f"10 % la regla invalidaría ventanas según el tratamiento. El 15 % sigue detectando el estrangulamiento térmico y los cambios de "
        f"estado del procesador.\n"
        f"- **Entorno:** {entorno(b0, imagenes, fecha)}: {lista_ids(imagenes, '-x')}.\n\n"))
    s = _cambiar(s, "- **Niveles:** L40 y L75 (de B0; provisionalmente 20 y 35 viajes por segundo).",
                 f"- **Niveles:** L40 = {coma(n['L40'])} y L75 = {coma(n['L75'])} viajes por segundo (rodilla de B0).")
    _guardar(plan, p, protocolo, s)
    return {"b2": "inscrito", "niveles": n, "criterio_b0": criterio}


def inscribir_b3(b0, imagenes, fecha, plan=CAMPANA / "b3.json", protocolo=SOLUCION / "protocoloB3.md"):
    comprobar_b0(b0)
    criterio = criterio_b0(b0, "b3")
    if not criterio["cumple"]:
        raise SystemExit(f"B3 no cumple el criterio de aborto de B0 §8: {criterio}")
    p = json.loads(Path(plan).read_text())
    if not p.get("borrador"):
        raise SystemExit("b3.json ya está inscrito")
    p["borrador"] = False
    n = niveles(p, b0)
    p["descripcion"] = _cambiar(p["descripcion"], " Borrador: niveles provisionales hasta B0.",
                                f" Niveles de B0: L40 = {n['L40']:g} y L75 = {n['L75']:g} viajes/s.")
    p["estado_esperado"]["frecuencia_sin_carga"] = False
    p = con_parametros_e0(p)
    for x in p["pasos"]:
        if x["id"] == "sock-shop-a-cero" and PROMETHEUS_0 not in x["orden"][2]:
            x["orden"][2] += f" && {PROMETHEUS_0}"
            x["nota"] = "Sock Shop (sock-shop y ss-x) y ob-x escalados a cero y Prometheus a 0 réplicas, por el operador antes de empezar; el plan solo lo comprueba"
    _validar(p)
    copia = b0["aa_entre_copias"]["pares"]["cpu_namespace"]
    mde = b0["efecto_minimo_detectable"]["B3"]["relativo"]
    r = b0["rodilla"]
    s = Path(protocolo).read_text()
    s = _estado(s, "Rigen E0 (`protocoloE0.md`)", (
        f"**Estado: inscrito el {fecha}, antes de capturar, en la cadena B-E1 → B1 → B2 → B3.** Datos incorporados:\n\n"
        f"- **Niveles de B0** (`b0Resultados.json`): capacidad de trabajo C = {coma(r['capacidad'])} viajes/s; L40 = {coma(n['L40'])} y "
        f"L75 = {coma(n['L75'])} viajes/s.\n"
        f"- **Efecto de copia de B0** (A/A entre copias, `ob-b` frente a `ob-a`, CPU del espacio de nombres por viaje): "
        f"{pct(copia['hl_relativo'])}, IC 95 % [{pct(copia['ic95_relativo'][0])}; {pct(copia['ic95_relativo'][1])}], {copia['n']} pares. "
        f"Es lo que las cuatro rotaciones equilibran. Por §6.4, si supera la mitad del efecto del tratamiento, la estimación principal se "
        f"acompaña de la del modelo.\n"
        f"- **Efecto mínimo detectable** con 8 unidades de H1 (B0 §6.2): {mag(mde)}.\n"
        f"- **Criterio de aborto de B0 §8: se cumple.** El semiancho del IC 95 % del A/A entre copias es {mag(criterio['semiancho'])}, frente al "
        f"50 % de la reducción esperada, {mag(0.5 * criterio['reduccion_esperada'], 1)} (89 → 64 llamadas por viaje). *Decidido antes de "
        f"inscribir:* la reducción esperada se toma en llamadas (informe 11 §7.4). El criterio se cumpliría también con cualquier reducción "
        f"del CPU de al menos {mag(criterio['reduccion_cpu_minima'])}. B3 no necesita más rotaciones ni bloques.\n"
        f"- **Parámetros de E0:** frecuencia de referencia 2 507 475 kHz y umbral de fallos mayores 10.\n"
        f"- *Decidido antes de inscribir:* tolerancia de frecuencia del 15 %, no del 10 % de la serie B (`protocoloB0.md`). Con carga baja la "
        f"frecuencia media sigue a la ocupación de la CPU: en B0 queda entre un 6 % y un 9 % bajo la referencia a 20 viajes/s y un 9,9 % a "
        f"10 viajes/s; en B-E1, a 12,5 viajes/s, entre un 6 % y un 11,4 % en los dos brazos, y la regla del 10 % invalidó ventanas L40 sin "
        f"anomalía del anfitrión (`protocoloBE1.md` §10). Un brazo con menos CPU por viaje bajaría más la frecuencia, de modo que con el "
        f"10 % la regla invalidaría ventanas según el tratamiento. El 15 % sigue detectando el estrangulamiento térmico y los cambios de "
        f"estado del procesador.\n"
        f"- *Decidido antes de inscribir:* la regla de frecuencia no se aplica a las ventanas del nivel `reposo` "
        f"(`\"frecuencia_sin_carga\": false` en `estado_esperado`), como en S4. Sin carga, la frecuencia media del anfitrión queda un 10–11 % "
        f"por debajo de la referencia de E0, que se midió con carga (`s1.md` §4), y la tolerancia invalidaría el reposo por la carga "
        f"que no tiene.\n"
        f"- **Entorno:** {entorno(b0, imagenes, fecha)}: {lista_ids(imagenes, '-x')}.\n\n"))
    s = _cambiar(s, "- **Niveles:** `reposo` (sin carga) y L40 y L75 (de B0; provisionalmente 20 y 35 viajes por segundo).",
                 f"- **Niveles:** `reposo` (sin carga), L40 = {coma(n['L40'])} y L75 = {coma(n['L75'])} viajes por segundo (rodilla de B0).")
    _guardar(plan, p, protocolo, s)
    return {"b3": "inscrito", "niveles": n, "criterio_b0": criterio}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("campana", choices=("b1", "b2", "b3", "be1"))
    parser.add_argument("--fecha")
    parser.add_argument("--registro-be1", default=str(REGISTRO_BE1))
    args = parser.parse_args(argv)
    if args.campana in ("be1", "b2"):
        be1 = equivalencia_be1(leer(args.registro_be1))
        print(json.dumps({"be1": be1}, ensure_ascii=False))
        if args.campana == "be1":
            return 0 if be1["equivalente"] else 3
    if not args.fecha:
        parser.error("--fecha es obligatoria para inscribir")
    b0 = json.loads(B0.read_text())
    imagenes = json.loads(IMAGENES.read_text())
    try:
        if args.campana == "b1":
            r = inscribir_b1(b0, imagenes, args.fecha)
        elif args.campana == "b2":
            r = inscribir_b2(b0, imagenes, args.fecha, be1)
        else:
            r = inscribir_b3(b0, imagenes, args.fecha)
    except SystemExit as e:
        print(f"no se inscribe: {e}", file=sys.stderr)
        return 3
    print(json.dumps(r, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
