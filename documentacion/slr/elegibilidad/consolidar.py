#!/usr/bin/env python3
"""Consolida la elegibilidad a texto completo en un registro único (enmiendas E2, E4 y E4.3-bis).

Lee, en este directorio:
  base118.csv               identificación de los 118 registros y estado anterior a la lectura por lotes
  incluidos-lote{A,B,C}.csv relectura de los 46 incluidos hasta el 2026-11-14
  lote3-{A,B,C}.csv         lote 3 (y los no recuperados de los lotes 1 y 2) leídos a texto completo
  lote3-sinTexto.csv        lote 3 sin texto
  noRecuperados-lotes12.csv no recuperados de los lotes 1 y 2 que no se volvieron a buscar
  armonizacion.csv          decisiones que cambian o confirman la de un lote (E4.3-bis, CE1, destino único,
                            y los cambios de los autores al confirmar)
  confirmaciones.csv        confirmación de los autores (E2.3): clave, estado (confirmada o cambiada), fecha,
                            decisión final, criterio y motivo; de aquí sale la columna estado_confirmacion
y, en ../segundoCribado/:
  discrepancias.md          adjudicación de las 19 discrepancias entre el primer y el segundo cribado (E1.4):
                            un registro de los 118 que no pasa sale al cribado de título y resumen, y uno que
                            no estaba entre los 118 y pasa entra a la elegibilidad
  elegibilidadAdjudicados.csv  elegibilidad a texto completo de los que pasan en la adjudicación (columnas de lote3)

Escribe registro.csv y recuentos.json, e imprime los recuentos y la contabilidad PRISMA.
Falla (código 1) si una clave falta, sobra, aparece en dos fuentes sin armonizar, tiene dos destinos,
si una armonización no coincide con la decisión del lote que dice corregir, o si una confirmación no
coincide con la decisión final del registro (un cambio se lleva antes a armonizacion.csv).

Uso: python3 consolidar.py [--comprobar]   (--comprobar no escribe; compara con registro.csv)
Solo biblioteca estándar.
"""

import csv
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

DIR = Path(__file__).resolve().parent
EXTRACCION = DIR.parent / "extraccion"

FUENTES_LEIDAS = ["incluidos-loteA.csv", "incluidos-loteB.csv", "incluidos-loteC.csv",
                  "lote3-A.csv", "lote3-B.csv", "lote3-C.csv"]
FUENTES_SIN_TEXTO = ["lote3-sinTexto.csv", "noRecuperados-lotes12.csv"]

CONFIRMACIONES = "confirmaciones.csv"
ESTADOS_CONFIRMACION = ("confirmada", "cambiada")
RE_FECHA = re.compile(r"\d{4}-\d{2}-\d{2}$")

DESTINOS = OrderedDict([
    ("incluido", "incluido"),
    ("excluido", "excluido a texto completo"),
    ("duplicado", "duplicado (CE7)"),
    ("no recuperado", "no recuperado"),
])
DECISION_PROPUESTA = {
    "incluido": "incluir",
    "excluido": "excluir a texto completo",
    "duplicado": "marcar como duplicado (CE7)",
    "no recuperado": "registrar como no recuperado",
}
PREVIOS_INCLUIDOS = {"incluido en la síntesis", "incluido (2026-11-14)"}

# Cifras de identificación y cribado (protocolo §5, §12; cierreTituloAbstract.md).
IDENTIFICADOS = 335
EXCLUIDOS_TIPO_DOC = 61 + 1
CRIBADOS = 273
PASAN_TA = 118
# Segundo cribado (segundoCribado/resultados.md): pasa en el segundo y no en el primero, y al revés.
SOLO_SEGUNDO_PASA = 11
SOLO_PRIMERO_PASA = 8
ADJUDICACION = DIR.parent / "segundoCribado" / "discrepancias.md"
ADJUDICADOS = DIR.parent / "segundoCribado" / "elegibilidadAdjudicados.csv"
DESTINO_TA = "excluido en título y resumen (adjudicación del segundo cribado)"
RE_ENTRADA = re.compile(r"^## \S+ · `([A-Z0-9]{8})`", re.M)

COLUMNAS_SALIDA = [
    "clave", "lote", "clase_cribado", "anio", "titulo", "pdf_zotero", "version_abierta",
    "destino", "motivo", "evidencia", "ficha", "decision_pendiente",
    "criterio_candidato", "fuente_candidato",
    "decision_propuesta", "criterio", "clase", "pagina", "frase", "version_leida",
    "duplicado_de", "estado_confirmacion", "motivo_confirmacion", "fuente_decision", "armonizacion",
    "destino_anterior",
]

errores = []


def fallo(msg):
    errores.append(msg)


def leer(nombre):
    with open(DIR / nombre, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def normalizar_decision(texto):
    t = texto.strip().lower()
    if t.startswith("no recuperado"):
        return "no recuperado"
    for d in ("incluido", "excluido", "duplicado"):
        if t == d:
            return d
    return None


def pagina_limpia(texto):
    """Quita el prefijo «PDF p.» que algunos lotes escribieron en la columna pagina."""
    return re.sub(r"^\s*PDF p\.\s*", "", texto.strip())


def leer_fuentes():
    """Devuelve {clave: [registro normalizado, ...]} con una entrada por fuente."""
    por_clave = {}
    for nombre in FUENTES_LEIDAS:
        for r in leer(nombre):
            d = normalizar_decision(r["decision"])
            if d is None:
                fallo(f"{nombre}: {r['clave']} tiene una decisión no reconocida: {r['decision']!r}")
            por_clave.setdefault(r["clave"], []).append({
                "decision": d, "decision_texto": r["decision"], "criterio": r["criterio"].strip(),
                "clase": r.get("clase", "").strip(), "subtipo": r.get("subtipo", "").strip(),
                "pagina": pagina_limpia(r["pagina"]), "frase": r["frase"].strip(),
                "version_leida": r["version_leida"].strip(), "nota": r["nota"].strip(),
                "fuente": nombre,
            })
    for nombre in FUENTES_SIN_TEXTO:
        for r in leer(nombre):
            d = normalizar_decision(r["estado"])
            if d != "no recuperado":
                fallo(f"{nombre}: {r['clave']} no está como no recuperado: {r['estado']!r}")
            nota = r.get("nota", "").strip()
            por_clave.setdefault(r["clave"], []).append({
                "decision": d, "decision_texto": r["estado"], "criterio": "",
                "clase": "", "subtipo": "", "pagina": "", "frase": "",
                "version_leida": "ninguna: sin texto",
                "nota": (r["motivo"].strip() + (". " + nota if nota else "")),
                "fuente": nombre,
            })
    return por_clave


def aplicar_armonizacion(por_clave):
    finales = {}
    armon = {r["clave"]: r for r in leer("armonizacion.csv")}
    for clave, regs in por_clave.items():
        if len(regs) > 1 and clave not in armon:
            fuentes = ", ".join(x["fuente"] for x in regs)
            fallo(f"{clave} aparece en varias fuentes sin armonizar: {fuentes}")
            continue
        base = dict(regs[0])
        base["armonizacion"] = ""
        if clave in armon:
            a = armon[clave]
            fuentes_a = [x.strip() for x in a["fuente"].split(";")]
            antes = [x.strip() for x in a["decision_antes"].split(";")]
            fuentes_reales = [x["fuente"] for x in regs]
            if sorted(fuentes_a) != sorted(fuentes_reales):
                fallo(f"armonizacion.csv: {clave} declara fuentes {fuentes_a}, pero está en {fuentes_reales}")
            for fuente, d_antes in zip(fuentes_a, antes):
                real = next((x for x in regs if x["fuente"] == fuente), None)
                if real is not None and real["decision"] != normalizar_decision(d_antes):
                    fallo(f"armonizacion.csv: {clave} dice que {fuente} decidió {d_antes!r}, "
                          f"pero allí consta {real['decision_texto']!r}")
            d = normalizar_decision(a["decision"])
            if d is None:
                fallo(f"armonizacion.csv: {clave} tiene una decisión no reconocida: {a['decision']!r}")
            base.update({
                "decision": d, "criterio": a["criterio"].strip(), "clase": a["clase"].strip(),
                "subtipo": a["subtipo"].strip() or base.get("subtipo", ""),
                "pagina": pagina_limpia(a["pagina"]), "frase": a["frase"].strip(),
                "version_leida": a["version_leida"].strip(), "nota": a["nota"].strip(),
                "fuente": a["fuente"] + "; armonizacion.csv",
            })
            antes_txt = "; ".join(f"{f}: {x}" for f, x in zip(fuentes_a, antes))
            base["armonizacion"] = f"{a['regla']} (antes: {antes_txt}; después: {d})"
        finales[clave] = base
    for clave in armon:
        if clave not in por_clave:
            fallo(f"armonizacion.csv: {clave} no está en ninguna fuente")
    return finales, armon


def leer_confirmaciones(finales, armon, adjudicados=None):
    """Lee confirmaciones.csv y comprueba que cada confirmación coincide con la decisión final (la de los lotes o,
    para los que entran por la adjudicación del segundo cribado, la de elegibilidadAdjudicados.csv)."""
    finales = {**finales, **(adjudicados or {})}
    confs = {}
    for r in leer(CONFIRMACIONES):
        c = r["clave"].strip()
        if c in confs:
            fallo(f"{CONFIRMACIONES}: {c} aparece dos veces")
            continue
        estado = r["estado"].strip()
        if estado not in ESTADOS_CONFIRMACION:
            fallo(f"{CONFIRMACIONES}: {c} tiene un estado no reconocido: {estado!r}")
        if not RE_FECHA.match(r["fecha"].strip()):
            fallo(f"{CONFIRMACIONES}: {c} no tiene una fecha AAAA-MM-DD: {r['fecha']!r}")
        if not r["motivo"].strip():
            fallo(f"{CONFIRMACIONES}: {c} no tiene motivo")
        if c not in finales:
            fallo(f"{CONFIRMACIONES}: {c} no está entre los registros con destino")
            continue
        d = normalizar_decision(r["decision"])
        if d != finales[c]["decision"]:
            fallo(f"{CONFIRMACIONES}: {c} confirma {r['decision']!r}, pero la decisión final es "
                  f"{finales[c]['decision']!r} (un cambio se lleva antes a armonizacion.csv)")
        if estado == "cambiada" and c not in armon:
            fallo(f"{CONFIRMACIONES}: {c} está como cambiada sin fila en armonizacion.csv")
        confs[c] = {"estado": estado, "fecha": r["fecha"].strip(), "motivo": r["motivo"].strip()}
    return confs


RE_DUP = re.compile(r"(?:[Dd]uplicado de|CE7 \(de)\s+([A-Z0-9]{8})")


def leer_adjudicacion():
    """{clave: (resolución, criterio)} de discrepancias.md; falla si falta alguna resolución."""
    texto = ADJUDICACION.read_text(encoding="utf-8")
    partes = RE_ENTRADA.split(texto)[1:]
    adj = {}
    for clave, cuerpo in zip(partes[::2], partes[1::2]):
        res = re.search(r"\*\*Resolución de los autores:\*\* *(pasa|no pasa) *$", cuerpo, re.M)
        crit = re.search(r"\*\*Criterio aplicado en la resolución:\*\* *(.+?) *$", cuerpo, re.M)
        if not res or not crit:
            fallo(f"discrepancias.md: {clave} sin resolución o sin criterio")
            continue
        adj[clave] = (res.group(1), crit.group(1))
    if len(adj) != SOLO_SEGUNDO_PASA + SOLO_PRIMERO_PASA:
        fallo(f"discrepancias.md tiene {len(adj)} discrepancias adjudicadas y no {SOLO_SEGUNDO_PASA + SOLO_PRIMERO_PASA}")
    return adj


def aplicar_adjudicacion(salida, adj, primer_cribado, confs):
    """Lleva la adjudicación al registro: los de los 118 que no pasan cambian de destino y los que pasan sin estar
    entre los 118 entran con su elegibilidad de elegibilidadAdjudicados.csv."""
    en_registro = {r["clave"] for r in salida}
    for r in salida:
        if adj.get(r["clave"], ("pasa",))[0] == "no pasa":
            res, crit = adj[r["clave"]]
            texto_completo = f"a texto completo: {r['destino']}" + (f" ({r['criterio']})" if r["criterio"] else "")
            r["motivo_confirmacion"] = (f"No pasa en la adjudicación del segundo cribado ({crit}); antes, {texto_completo}. "
                                        + r["motivo_confirmacion"]).strip()
            r["destino"] = DESTINO_TA
            r["criterio"] = crit
            r["decision_propuesta"] = "excluir en título y resumen"
            r["decision_pendiente"] = "ninguna"
            r["estado_confirmacion"] = "adjudicada por los autores el 2026-11-18 (E1.4)"
            r["fuente_decision"] = "segundoCribado/discrepancias.md"
    with open(ADJUDICADOS, newline="", encoding="utf-8") as f:
        nuevos = {r["clave"]: r for r in csv.DictReader(f)}
    for clave, (res, _) in sorted(adj.items()):
        if res != "pasa" or clave in en_registro:
            continue
        if clave not in nuevos:
            fallo(f"{clave} pasa en la adjudicación y no tiene elegibilidad en elegibilidadAdjudicados.csv")
            continue
        n, b = nuevos[clave], primer_cribado[clave]
        d = normalizar_decision(n["decision"])
        if d == "excluido" and not (n["criterio"] and n["pagina"] and n["frase"]):
            fallo(f"{clave}: exclusión sin criterio, página o frase")
        if clave not in confs:
            fallo(f"{clave}: pasa en la adjudicación y falta su confirmación en {CONFIRMACIONES}")
            continue
        k = confs[clave]  # leer_confirmaciones ya comprobó que coincide con elegibilidadAdjudicados.csv
        salida.append({
            "clave": clave, "lote": "adjudicación", "clase_cribado": "", "anio": b["anio"], "titulo": b["titulo"],
            "pdf_zotero": "no", "version_abierta": n["version_leida"], "destino": DESTINOS[d], "motivo": n["nota"],
            "evidencia": f"PDF p. {n['pagina']}: «{n['frase']}»" if n["pagina"] else "", "ficha": "",
            "decision_pendiente": "ninguna", "criterio_candidato": "", "fuente_candidato": "",
            "decision_propuesta": DECISION_PROPUESTA[d], "criterio": n["criterio"], "clase": n["clase"],
            "pagina": pagina_limpia(n["pagina"]), "frase": n["frase"], "version_leida": n["version_leida"],
            "duplicado_de": "", "estado_confirmacion": f"{k['estado']} por los autores el {k['fecha']} (E2.3)",
            "motivo_confirmacion": k["motivo"], "fuente_decision": "segundoCribado/elegibilidadAdjudicados.csv",
            "armonizacion": "", "destino_anterior": "excluido en título y resumen (primer cribado)",
        })
    return salida


def construir(base_rows, finales, confs):
    claves_base = [r["clave"] for r in base_rows]
    if len(claves_base) != len(set(claves_base)):
        fallo("base118.csv tiene claves repetidas")
    if len(claves_base) != PASAN_TA:
        fallo(f"base118.csv tiene {len(claves_base)} claves y no {PASAN_TA}")
    for c in claves_base:
        if c not in finales:
            fallo(f"{c} no tiene un destino único (falta en las fuentes o está en varias sin armonizar)")
    for c in finales:
        if c not in claves_base:
            fallo(f"{c} sobra: está en una fuente pero no entre los 118")

    salida = []
    for b in base_rows:
        c = b["clave"]
        if c not in finales:
            continue
        f = finales[c]
        d = f["decision"]
        dup = ""
        if d == "duplicado":
            m = RE_DUP.search(f["criterio"]) or RE_DUP.search(f["nota"])
            if not m:
                fallo(f"{c}: duplicado sin indicar de qué informe")
            else:
                dup = m.group(1)
        if d == "excluido" and not (f["criterio"] and f["pagina"] and f["frase"]):
            fallo(f"{c}: exclusión sin criterio, página o frase")
        if d == "no recuperado" and not f["nota"]:
            fallo(f"{c}: no recuperado sin motivo")
        ficha = f"extraccion/{c}.md" if (EXTRACCION / f"{c}.md").exists() else ""
        if d == "incluido" and not ficha:
            fallo(f"{c}: incluido sin ficha de extracción")
        evidencia = ""
        if f["pagina"] or f["frase"]:
            evidencia = f"PDF p. {f['pagina']}: «{f['frase']}»" if f["pagina"] else f"«{f['frase']}» (resumen)"
        motivo_conf = ""
        if c in confs:
            k = confs[c]
            estado = f"{k['estado']} por los autores el {k['fecha']} (E2.3)"
            motivo_conf = k["motivo"]
            pendiente = "ninguna"
        elif d == "no recuperado" and b["destino"] == "no recuperado":
            estado = "decisión de los autores del 2026-10-18 (protocolo §11)"
            pendiente = "ninguna"
        else:
            estado = "propuesta; pendiente de confirmación de los autores (E2.3)"
            pendiente = {
                "incluido": "confirmar la inclusión; evaluar la calidad (E3) si aún no tiene ficha de calidad",
                "excluido": "confirmar la exclusión (E2.3); ver confirmacionesPendientes.md",
                "duplicado": "confirmar el duplicado (E2.4); ver confirmacionesPendientes.md",
                "no recuperado": "confirmar el destino; ver motivo",
            }[d]
        clase = f["clase"]
        if f.get("subtipo"):
            clase = f"{clase}; {f['subtipo']}" if clase else f["subtipo"]
        salida.append({
            "clave": c, "lote": b["lote"], "clase_cribado": b["clase_cribado"], "anio": b["anio"],
            "titulo": b["titulo"], "pdf_zotero": b["pdf_zotero"], "version_abierta": b["version_abierta"],
            "destino": DESTINOS[d], "motivo": f["nota"], "evidencia": evidencia, "ficha": ficha,
            "decision_pendiente": pendiente,
            "criterio_candidato": b["criterio_candidato"], "fuente_candidato": b["fuente_candidato"],
            "decision_propuesta": DECISION_PROPUESTA[d], "criterio": f["criterio"], "clase": clase,
            "pagina": f["pagina"], "frase": f["frase"], "version_leida": f["version_leida"],
            "duplicado_de": dup, "estado_confirmacion": estado, "motivo_confirmacion": motivo_conf,
            "fuente_decision": f["fuente"],
            "armonizacion": f["armonizacion"], "destino_anterior": b["destino"],
        })
    destino_de = {r["clave"]: r["destino"] for r in salida}
    for r in salida:
        if r["duplicado_de"] and destino_de.get(r["duplicado_de"]) != DESTINOS["incluido"]:
            fallo(f"{r['clave']} es duplicado de {r['duplicado_de']}, que no está incluido")
    return salida


def familia_criterio(criterio):
    """Código del criterio de exclusión para el desglose PRISMA."""
    m = re.match(r"\s*(no-CI\d|CI\d|CE\d)", criterio)
    if not m:
        return criterio or "sin criterio"
    cod = m.group(1)
    return {"CI3": "no-CI3", "CI4": "no-CI4"}.get(cod, cod)


def cribado_titulo_resumen(claves_base, adj=None):
    """Primer cribado reconstruido (E1.2): comprueba que los que pasan son los 118 y desglosa las exclusiones,
    con el criterio de la adjudicación (E1.4) para los que no pasan en ella."""
    filas = []
    with open(DIR.parent / "registro" / "decisionesPrimerCribado.csv", newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    if len(filas) != CRIBADOS:
        fallo(f"decisionesPrimerCribado.csv tiene {len(filas)} registros y no {CRIBADOS}")
    pasan = {r["clave"] for r in filas if r["decision"] == "pasa"}
    if pasan != set(claves_base):
        fallo("los registros que pasan el primer cribado no son los 118 de base118.csv")
    codigos = Counter(r["criterio"] for r in filas if r["decision"] == "no pasa")
    if sum(codigos.values()) != CRIBADOS - PASAN_TA:
        fallo("las exclusiones de título y resumen no suman 273 − 118")
    if adj is None:
        return OrderedDict(sorted(codigos.items()))
    final = Counter()
    for r in filas:
        res, crit = adj.get(r["clave"], ("pasa" if r["decision"] == "pasa" else "no pasa", r["criterio"]))
        if res == "no pasa":
            final[familia_criterio(crit) if crit != "no registrado" else crit] += 1
    return OrderedDict(sorted(final.items()))


def contabilidad(salida, revertir_previos=False, adj=None):
    regs = []
    ta = sum(1 for r in salida if r["destino"] == DESTINO_TA)
    for r in salida:
        if r["destino"] == DESTINO_TA:
            continue
        d = r["destino"]
        if revertir_previos and r["destino_anterior"] in PREVIOS_INCLUIDOS and d in (
                DESTINOS["excluido"], DESTINOS["duplicado"]):
            d = DESTINOS["incluido"]
        regs.append((r, d))
    n = Counter(d for _, d in regs)
    desglose = Counter(familia_criterio(r["criterio"]) for r, d in regs if d == DESTINOS["excluido"])
    buscados = len(regs)
    no_rec = n[DESTINOS["no recuperado"]]
    evaluados = buscados - no_rec
    excl = n[DESTINOS["excluido"]]
    dup = n[DESTINOS["duplicado"]]
    incl = n[DESTINOS["incluido"]]
    c = OrderedDict([
        ("identificados_scopus", IDENTIFICADOS),
        ("eliminados_antes_del_cribado_tipo_documental", EXCLUIDOS_TIPO_DOC),
        ("registros_cribados", CRIBADOS),
        ("excluidos_titulo_resumen", CRIBADOS - buscados),
        ("informes_buscados", buscados),
        ("informes_no_recuperados", no_rec),
        ("informes_evaluados", evaluados),
        ("informes_excluidos_por_criterio", excl),
        ("desglose_exclusiones", OrderedDict(sorted(desglose.items()))),
        ("informes_duplicados_ce7", dup),
        ("estudios_incluidos", incl),
        ("informes_de_estudios_incluidos", incl + dup),
    ])
    # Sumas que deben cuadrar.
    comprobar = [
        (IDENTIFICADOS - EXCLUIDOS_TIPO_DOC == CRIBADOS, "335 − 62 = 273"),
        (CRIBADOS - c["excluidos_titulo_resumen"] == buscados, "cribados − excluidos TA = buscados"),
        (buscados == PASAN_TA - ta + sum(1 for r, _ in regs if r["lote"] == "adjudicación"),
         "buscados = 118 − los que no pasan en la adjudicación + los que pasan"),
        (buscados - no_rec == evaluados, "buscados − no recuperados = evaluados"),
        (evaluados == excl + dup + incl, "evaluados = excluidos + duplicados + incluidos"),
        (sum(desglose.values()) == excl, "suma del desglose = excluidos"),
    ]
    for ok, que in comprobar:
        if not ok:
            fallo(f"PRISMA ({'escenario ii' if revertir_previos else 'escenario i'}): no cuadra {que}")
    return c


def main():
    comprobar_solo = "--comprobar" in sys.argv[1:]
    base_rows = leer("base118.csv")
    por_clave = leer_fuentes()
    finales, armon = aplicar_armonizacion(por_clave)
    adj = leer_adjudicacion()
    with open(ADJUDICADOS, newline="", encoding="utf-8") as f:
        adjudicados = {r["clave"]: {"decision": normalizar_decision(r["decision"])} for r in csv.DictReader(f)}
    confs = leer_confirmaciones(finales, armon, adjudicados)
    salida = construir(base_rows, finales, confs)
    primer = {r["clave"]: r for r in csv.DictReader(open(DIR.parent / "registro" / "decisionesPrimerCribado.csv",
                                                          newline="", encoding="utf-8"))}
    salida = aplicar_adjudicacion(salida, adj, primer, confs)
    if errores:
        for e in errores:
            print("ERROR:", e, file=sys.stderr)
        sys.exit(1)

    desglose_ta = cribado_titulo_resumen([r["clave"] for r in base_rows], adj)
    desglose_primero = cribado_titulo_resumen([r["clave"] for r in base_rows])
    esc_i = contabilidad(salida)
    esc_ii = contabilidad(salida, revertir_previos=True)
    for esc in (esc_i, esc_ii):
        esc["desglose_titulo_resumen"] = desglose_ta
    previos = [r for r in salida if r["destino_anterior"] in PREVIOS_INCLUIDOS]
    lote3 = [r for r in salida if r["destino_anterior"].startswith("no buscado")]
    norec_previos = [r for r in salida if r["destino_anterior"] == "no recuperado"]
    def por_destino(rs):
        k = Counter(r["destino"] for r in rs)
        return OrderedDict((v, k[v]) for v in [*DESTINOS.values(), DESTINO_TA])
    recuentos = OrderedDict([
        ("total", len(salida)),
        ("por_destino", por_destino(salida)),
        ("previos_incluidos_46", por_destino(previos)),
        ("lote3_64_sin_los_3_ya_incluidos", por_destino(lote3)),
        ("no_recuperados_previos_8", por_destino(norec_previos)),
        ("armonizados", sum(1 for r in salida
                             if r["armonizacion"] and not r["armonizacion"].startswith("confirmación de los autores"))),
        ("cambiados_al_confirmar", sorted(r["clave"] for r in salida
                                          if r["armonizacion"].startswith("confirmación de los autores"))),
        ("estado_confirmacion", OrderedDict(sorted(Counter(
            r["estado_confirmacion"].split(" por los autores")[0].split(";")[0]
            for r in salida).items()))),
        ("incluidos_previos", sorted(r["clave"] for r in previos if r["destino"] == DESTINOS["incluido"])),
        ("incluidos_nuevos", sorted(r["clave"] for r in salida
                                    if r["destino"] == DESTINOS["incluido"]
                                    and r["destino_anterior"] not in PREVIOS_INCLUIDOS)),
        ("primer_cribado", OrderedDict([("pasan", PASAN_TA), ("excluidos", CRIBADOS - PASAN_TA),
                                        ("desglose", desglose_primero)])),
        ("prisma_escenario_i_propuestas", esc_i),
        ("prisma_escenario_ii_sin_exclusiones_de_previos", esc_ii),
        ("segundo_cribado", OrderedDict([("pasan_en_el_segundo_y_no_en_el_primero", SOLO_SEGUNDO_PASA),
                                         ("pasan_en_el_primero_y_no_en_el_segundo", SOLO_PRIMERO_PASA),
                                         ("adjudicacion_pasan", sorted(c for c, (res, _) in adj.items() if res == "pasa")),
                                         ("adjudicacion_salen_de_los_118", sorted(
                                             r["clave"] for r in salida if r["destino"] == DESTINO_TA))])),
    ])
    if errores:
        for e in errores:
            print("ERROR:", e, file=sys.stderr)
        sys.exit(1)

    texto_csv = None
    from io import StringIO
    buf = StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNAS_SALIDA, lineterminator="\n")
    w.writeheader()
    w.writerows(salida)
    texto_csv = buf.getvalue()
    texto_json = json.dumps(recuentos, ensure_ascii=False, indent=2) + "\n"
    if comprobar_solo:
        actual = (DIR / "registro.csv").read_text(encoding="utf-8")
        actual_json = (DIR / "recuentos.json").read_text(encoding="utf-8")
        if actual != texto_csv or actual_json != texto_json:
            print("ERROR: registro.csv o recuentos.json no coinciden con lo que genera el guion",
                  file=sys.stderr)
            sys.exit(1)
        print("registro.csv y recuentos.json coinciden con las fuentes.")
    else:
        (DIR / "registro.csv").write_text(texto_csv, encoding="utf-8")
        (DIR / "recuentos.json").write_text(texto_json, encoding="utf-8")
    print(texto_json, end="")


if __name__ == "__main__":
    main()
