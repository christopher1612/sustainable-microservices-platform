"""Lectura y comprobación aritmética de las fichas de calidad (instrumento, sección 8).

Módulo común de `acuerdo.py` y `consolidar.py`. Solo biblioteca estándar.

Una ficha tiene una cabecera (`# Calidad · `CLAVE` · evaluador`; la clave es la de Zotero, de 8
caracteres, o la del candidato de otra vía de identificación, `BNnnn` o `BSnnn`), las líneas
**Tipo:** y **Bloque M:**, una tabla de ítems `| ÍTEM | Respuesta | Valor | Evidencia |`
y las líneas de puntuación **Rigor (G + tipo):**, **Metrología (M):** y **Global:**.
Si la ficha lleva al final una sección «Normalización del …» con una tabla
`| Ítem | Original | Normalizado | Regla | Evidencia o motivo |`, `leer` la devuelve
aparte (la tabla de ítems original no se toca) junto con sus líneas de puntuación
normalizada. La fila `TIPO` cambia el tipo de estudio; `—` en «Original» indica un
ítem que la ficha original no tenía (bloque de otro tipo).

Si la ficha de primera evaluación lleva, después, una sección «Conciliación del …» con
una tabla `| Ítem | Primera | Segunda | Conciliado | Motivo |`, `leer` la devuelve
también aparte, con sus líneas de puntuación conciliada. «Primera» es el valor de la
ficha tal como queda después de la normalización; la conciliación se aplica encima y
da la puntuación definitiva (instrumento §6.4).
"""

import re
from fractions import Fraction
from pathlib import Path

VALOR = {"Sí": Fraction(1), "Parcial": Fraction(1, 2), "No": Fraction(0)}
ITEMS_G = ["G1", "G2", "G3", "G4", "G5", "G6"]
ITEMS_TIPO = {
    "E": ["E1", "E2", "E3", "E4"],
    "C": ["C1", "C2", "C3", "C4"],
    "P": ["P1", "P2", "P3", "P4", "P5"],
    "R": ["R1", "R2", "R3", "R4", "R5"],
    "S": ["S1", "S2", "S3", "S4"],
}
ITEMS_M = [f"M{i}" for i in range(1, 8)]
ORDEN = ITEMS_G + [i for t in "EPCRS" for i in ITEMS_TIPO[t]] + ITEMS_M

RE_ITEM = re.compile(r"^\| ([GEPCRSM]\d) \| (Sí|Parcial|No|NA) \| ([^|]*) \| (.*)\|\s*$", re.M)
RE_NORM = re.compile(
    r"^\| (TIPO|[GEPCRSM]\d) \| (Sí|Parcial|No|NA|—|[RSPEC]) \| (Sí|Parcial|No|NA|[RSPEC]) \| "
    r"(R\d+) \| (.*)\|\s*$",
    re.M,
)
RE_CONC = re.compile(
    r"^\| ([GEPCRSM]\d) \| (Sí|Parcial|No|NA) \| (Sí|Parcial|No|NA) \| (Sí|Parcial|No|NA) \| (.*)\|\s*$",
    re.M,
)
RE_PAGINAS = re.compile(
    r"(?:PDF\s+)?pp?\.\s*\d+(?:\s*[–-]\s*\d+)?(?:\s*(?:,|y)\s*\d+(?:\s*[–-]\s*\d+)?)*"
)


def num(texto):
    return Fraction(texto.replace(",", "."))


def dos_decimales(fr):
    """Dos decimales con mitades hacia arriba (cifras positivas), coma decimal."""
    return f"{float(fr) + 1e-12:.2f}".replace(".", ",")


def banda(fr):
    if fr >= Fraction(3, 4):
        return "alta"
    if fr >= Fraction(1, 2):
        return "media"
    return "baja"


def paginas(evidencia):
    """Referencias de página citadas en una celda de evidencia, en orden y sin repetir."""
    vistas = []
    for m in RE_PAGINAS.finditer(evidencia):
        ref = re.sub(r"\s+", " ", m.group(0)).replace("PDF ", "")
        if ref not in vistas:
            vistas.append(ref)
    return "; ".join(vistas) if vistas else "sin página en la celda"


def leer(ruta):
    """Devuelve un dict con la ficha. Las filas NA del bloque M en fichas con bloque NA se aceptan."""
    texto = Path(ruta).read_text(encoding="utf-8")
    cab = re.search(r"^# Calidad · `([A-Z0-9]{8}|B[NS]\d{3})` · (.+)$", texto, re.M)
    clave, evaluador = cab.group(1), cab.group(2).strip()
    tipo = re.search(r"^\*\*Tipo:\*\* ([RSPEC]),", texto, re.M).group(1)
    bloque_m = re.search(r"^\*\*Bloque M:\*\* (aplica|NA)", texto, re.M).group(1)
    version = re.search(r"^\*\*PDF leído:\*\* (.+)$", texto, re.M)
    corte = re.search(r"^## Normalización del ", texto, re.M)
    corte_c = re.search(r"^## Conciliación del ", texto, re.M)
    if corte and corte_c and corte_c.start() < corte.start():
        raise ValueError(f"{clave}: la sección de conciliación va después de la de normalización")
    fin = len(texto)
    if corte_c:
        fin = corte_c.start()
    cuerpo = texto[: corte.start()] if corte else texto[:fin]
    filas = {}
    for m in RE_ITEM.finditer(cuerpo):
        item, resp, val, evid = m.group(1), m.group(2), m.group(3).strip(), m.group(4).strip()
        if item in filas:
            raise ValueError(f"{clave}: ítem {item} repetido")
        filas[item] = {"respuesta": resp, "valor": val, "evidencia": evid}
    declarado = {
        "rigor": re.search(r"^\*\*Rigor \(G \+ tipo\):\*\* (\S+) \(([\d,]+) / (\d+)\)", cuerpo, re.M),
        "metrologia": re.search(r"^\*\*Metrología \(M\):\*\* (\S+)(?: \(([\d,]+) / (\d+)\))?", cuerpo, re.M),
        "global": re.search(r"^\*\*Global:\*\* (\S+) \(([\d,]+) / (\d+)\) → banda (\w+)", cuerpo, re.M),
    }
    normalizacion = []
    decl_norm = {}
    if corte:
        cola = texto[corte.start():fin]
        for m in RE_NORM.finditer(cola):
            normalizacion.append(
                {"item": m.group(1), "original": m.group(2), "normalizado": m.group(3),
                 "regla": m.group(4), "evidencia": m.group(5).strip()}
            )
        decl_norm = {
            "rigor": re.search(r"^\*\*Rigor normalizado:\*\* (\S+) \(([\d,]+) / (\d+)\)", cola, re.M),
            "metrologia": re.search(r"^\*\*Metrología normalizada:\*\* (\S+)(?: \(([\d,]+) / (\d+)\))?", cola, re.M),
            "global": re.search(r"^\*\*Global normalizado:\*\* (\S+) \(([\d,]+) / (\d+)\) → banda (\w+)", cola, re.M),
        }
    conciliacion = []
    decl_conc = {}
    if corte_c:
        cola_c = texto[corte_c.start():]
        for m in RE_CONC.finditer(cola_c):
            conciliacion.append(
                {"item": m.group(1), "primera": m.group(2), "segunda": m.group(3),
                 "conciliado": m.group(4), "motivo": m.group(5).strip()}
            )
        decl_conc = {
            "rigor": re.search(r"^\*\*Rigor conciliado:\*\* (\S+) \(([\d,]+) / (\d+)\)", cola_c, re.M),
            "metrologia": re.search(r"^\*\*Metrología conciliada:\*\* (\S+)(?: \(([\d,]+) / (\d+)\))?", cola_c, re.M),
            "global": re.search(r"^\*\*Global conciliado:\*\* (\S+) \(([\d,]+) / (\d+)\) → banda (\w+)", cola_c, re.M),
        }
    return {
        "clave": clave,
        "evaluador": evaluador,
        "tipo": tipo,
        "bloque_m": bloque_m,
        "pdf_leido": version.group(1) if version else "",
        "filas": filas,
        "declarado": declarado,
        "normalizacion": normalizacion,
        "declarado_norm": decl_norm,
        "conciliacion": conciliacion,
        "declarado_conc": decl_conc,
    }


def items_esperados(tipo, bloque_m):
    return ITEMS_G + ITEMS_TIPO[tipo] + (ITEMS_M if bloque_m == "aplica" else [])


def respuestas(ficha):
    """Respuesta por ítem esperado; las filas M de una ficha con bloque NA se leen como NA."""
    esperados = items_esperados(ficha["tipo"], ficha["bloque_m"])
    res = {i: ficha["filas"][i]["respuesta"] for i in esperados if i in ficha["filas"]}
    if ficha["bloque_m"] == "NA":
        for i in ITEMS_M:
            res[i] = "NA"
    return res


def puntuar(tipo, bloque_m, resp):
    """Rigor, metrología y global como Fraction (metrología None si no hay ítems M aplicables)."""
    s = {"R": [Fraction(0), 0], "M": [Fraction(0), 0]}
    for item in items_esperados(tipo, bloque_m):
        r = resp.get(item)
        if r is None or r == "NA":
            continue
        g = "M" if item in ITEMS_M else "R"
        s[g][0] += VALOR[r]
        s[g][1] += 1
    rig = s["R"][0] / s["R"][1]
    met = s["M"][0] / s["M"][1] if s["M"][1] else None
    glob = (s["R"][0] + s["M"][0]) / (s["R"][1] + s["M"][1])
    return {
        "rigor": rig, "metrologia": met, "global": glob,
        "suma_rigor": s["R"][0], "n_rigor": s["R"][1],
        "suma_m": s["M"][0], "n_m": s["M"][1],
    }


def normalizar(tipo, bloque_m, resp, cambios):
    """Aplica una lista de cambios {item, original, normalizado} a las respuestas.

    Devuelve (tipo, respuestas) normalizados. Falla si el valor «original» de un
    cambio no coincide con la respuesta de partida: así no se normaliza sobre un
    valor que no es el que se evaluó.
    """
    resp = dict(resp)
    for c in cambios:
        if c["item"] == "TIPO":
            if c["original"] != tipo:
                raise ValueError(f"TIPO original {c['original']} y ficha {tipo}")
            tipo = c["normalizado"]
            continue
        actual = resp.get(c["item"], "—")
        if actual != c["original"]:
            raise ValueError(f"{c['item']}: original {c['original']} y ficha {actual}")
        resp[c["item"]] = c["normalizado"]
    # Los ítems del bloque de un tipo que ya no es el del estudio no cuentan.
    validos = set(items_esperados(tipo, bloque_m))
    if bloque_m == "NA":
        validos |= set(ITEMS_M)
    return tipo, {i: r for i, r in resp.items() if i in validos}


def conciliar(resp, cambios):
    """Aplica los valores conciliados {item, primera, conciliado} a las respuestas ya normalizadas.

    Falla si «primera» no coincide con la respuesta de partida (la normalizada, si la hay).
    """
    resp = dict(resp)
    for c in cambios:
        actual = resp.get(c["item"], "—")
        if actual != c["primera"]:
            raise ValueError(f"{c['item']}: primera {c['primera']} y ficha {actual}")
        resp[c["item"]] = c["conciliado"]
    return resp


def comprobar(ficha):
    """Lista de errores aritméticos o de forma de la ficha (vacía si cuadra)."""
    errores = []
    clave = ficha["clave"]
    esperados = items_esperados(ficha["tipo"], ficha["bloque_m"])
    presentes = set(ficha["filas"])
    sobrantes = presentes - set(esperados)
    if ficha["bloque_m"] == "NA":
        sobrantes = {i for i in sobrantes if not (i in ITEMS_M and ficha["filas"][i]["respuesta"] == "NA")}
    faltan = set(esperados) - presentes
    if faltan or sobrantes:
        errores.append(f"{clave}: faltan {sorted(faltan)}, sobran {sorted(sobrantes)}")
    for item in esperados:
        f = ficha["filas"].get(item)
        if not f:
            continue
        if f["respuesta"] == "NA":
            if f["valor"] not in ("—", "-", ""):
                errores.append(f"{clave} {item}: NA con valor {f['valor']!r}")
        elif num(f["valor"]) != VALOR[f["respuesta"]]:
            errores.append(f"{clave} {item}: {f['respuesta']} con valor {f['valor']}")
    p = puntuar(ficha["tipo"], ficha["bloque_m"], respuestas(ficha))
    d = ficha["declarado"]

    def cotejar(nombre, m, valor, suma, n):
        if m is None:
            errores.append(f"{clave}: falta la línea de {nombre}")
            return
        if m.group(1) != dos_decimales(valor):
            errores.append(f"{clave} {nombre}: declara {m.group(1)}, calculado {dos_decimales(valor)}")
        if num(m.group(2)) != suma or int(m.group(3)) != n:
            errores.append(f"{clave} {nombre}: declara ({m.group(2)} / {m.group(3)}), calculado ({suma} / {n})")

    cotejar("rigor", d["rigor"], p["rigor"], p["suma_rigor"], p["n_rigor"])
    if p["metrologia"] is None:
        if d["metrologia"] is None or d["metrologia"].group(1) != "NA":
            errores.append(f"{clave}: metrología debería ser NA")
    else:
        cotejar("metrología", d["metrologia"], p["metrologia"], p["suma_m"], p["n_m"])
    cotejar("global", d["global"], p["global"], p["suma_rigor"] + p["suma_m"], p["n_rigor"] + p["n_m"])
    if d["global"] and d["global"].group(4) != banda(p["global"]):
        errores.append(f"{clave}: banda {d['global'].group(4)}, calculada {banda(p['global'])}")
    return errores
