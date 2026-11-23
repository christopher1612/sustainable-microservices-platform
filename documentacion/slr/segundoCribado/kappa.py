#!/usr/bin/env python3
"""Acuerdo entre el primer y el segundo cribado de título y resumen.

Implementa el análisis inscrito en documentacion/slr/segundoCribado/protocolo.md:

- Variable principal: pasa o no pasa a texto completo. En el segundo cribado, `incluir` y
  `frontera` cuentan como «pasa». En el primero se toma la decisión final registrada
  (pertenencia a listaMaestra118.md, columna `decision` del registro reconstruido).
- Tabla 2×2, kappa de Cohen con IC 95 % por remuestreo (10 000 réplicas, semilla 20261114,
  método de percentiles), acuerdo observado, acuerdo positivo, acuerdo negativo y PABAK.
- Secundario: acuerdo en el código de criterio entre los registros que ambos excluyen (solo
  donde el primer cribado tiene código registrado) y kappa por paquete.
- discrepancias.md: una entrada por discrepancia en la variable principal, con un campo vacío
  para la resolución de los autores.
- muestraAcuerdos.md: muestra aleatoria del 10 % de los acuerdos (semilla 20261114).

Solo usa la biblioteca estándar. El remuestreo y la muestra usan cada uno su propio generador
random.Random(20261114), de modo que ninguno depende del otro.

Uso (desde la raíz del repositorio):
    python3 documentacion/slr/segundoCribado/kappa.py

Opciones: --registro CSV, --lista-maestra MD, --salida DIR, --forzar (sobrescribe un
discrepancias.md existente; sin esa opción el guion se niega, para no borrar resoluciones).
Los archivos del segundo cribado se toman como argumentos posicionales o, si no se pasan,
como DIR/cribado2-*.md.
"""

import argparse
import csv
import glob
import math
import os
import random
import re
import sys

SEMILLA = 20261114
REPLICAS = 10000
FRACCION_MUESTRA = 0.10

AQUI = os.path.dirname(os.path.abspath(__file__))
SLR = os.path.dirname(AQUI)

PAQUETE_POR_ARCHIVO = {
    "muestraCalibracion30": "calibracion",
    "ola1-A": "ola1-A", "ola1-B": "ola1-B",
    "ola2-A": "ola2-A", "ola2-B": "ola2-B",
    "ola3-A": "ola3-A", "ola3-B": "ola3-B",
}


class ErrorDatos(Exception):
    """Datos de entrada incompletos o incoherentes."""


# --------------------------------------------------------------------------- lectura

def normalizar_codigo(texto):
    """Devuelve el primer código de criterio reconocible (CE1–CE7, CI1–CI5, no-CI3, no-CI4)."""
    if not texto:
        return ""
    t = texto.replace("`", "").replace("*", "").strip()
    m = re.search(r"\bno[\s_-]*CI\s*([1-5])\b", t, re.IGNORECASE)
    m2 = re.search(r"\bC([EI])\s*([1-7])\b", t, re.IGNORECASE)
    candidatos = []
    if m:
        candidatos.append((m.start(), f"no-CI{m.group(1)}"))
    if m2:
        # Un «CI4» que forma parte de «no-CI4» ya se capturó arriba.
        if not (m and m.start() <= m2.start() <= m.end()):
            candidatos.append((m2.start(), f"C{m2.group(1).upper()}{m2.group(2)}"))
    if not candidatos:
        return t.lower()
    return min(candidatos)[1]


def normalizar_decision(texto):
    t = texto.replace("`", "").replace("*", "").strip().lower()
    for valor in ("incluir", "excluir", "frontera"):
        if t.startswith(valor):
            return valor
    equivalentes = {"include": "incluir", "exclude": "excluir", "border": "frontera",
                    "borderline": "frontera", "pasa": "incluir", "no pasa": "excluir"}
    for clave, valor in equivalentes.items():
        if t.startswith(clave):
            return valor
    raise ErrorDatos(f"decisión no reconocida: «{texto}»")


def pasa_segundo(decision):
    return decision in ("incluir", "frontera")


def leer_tabla_cribado2(ruta):
    """Lee una tabla `| id | clave | decisión | criterio | clase | evidencia | nota |`."""
    filas = []
    marcador = "\u0000"
    with open(ruta, encoding="utf-8") as f:
        lineas = f.read().splitlines()
    cabecera_vista = False
    for n, linea in enumerate(lineas, 1):
        s = linea.strip()
        if not s.startswith("|"):
            continue
        s = s.replace("\\|", marcador)
        celdas = [c.strip().replace(marcador, "|") for c in s.strip("|").split("|")]
        if not cabecera_vista:
            if len(celdas) >= 2 and celdas[0].lower() == "id" and "clave" in celdas[1].lower():
                cabecera_vista = True
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in celdas if c):
            continue
        if len(celdas) < 7:
            raise ErrorDatos(f"{ruta}:{n}: la fila tiene {len(celdas)} columnas y se esperan 7")
        if len(celdas) > 7:
            # Una barra sin escapar dentro de la evidencia: se une al campo evidencia.
            celdas = celdas[:5] + [" | ".join(celdas[5:-1]), celdas[-1]]
        clave = celdas[1].replace("`", "").strip()
        if not re.fullmatch(r"[A-Z0-9]{8}", clave):
            raise ErrorDatos(f"{ruta}:{n}: clave no válida «{celdas[1]}»")
        filas.append({
            "id": celdas[0].replace("`", "").strip(),
            "clave": clave,
            "decision": normalizar_decision(celdas[2]),
            "decision_literal": celdas[2],
            "criterio": celdas[3],
            "codigo": normalizar_codigo(celdas[3]),
            "clase": celdas[4],
            "evidencia": celdas[5],
            "nota": celdas[6],
            "fuente": f"{os.path.basename(ruta)}:{n}",
        })
    if not cabecera_vista:
        raise ErrorDatos(f"{ruta}: no se encontró la cabecera de la tabla")
    return filas


def leer_segundo(rutas):
    segundo = {}
    for ruta in rutas:
        for fila in leer_tabla_cribado2(ruta):
            if fila["clave"] in segundo:
                raise ErrorDatos(f"clave repetida en el segundo cribado: {fila['clave']} "
                                 f"({segundo[fila['clave']]['fuente']} y {fila['fuente']})")
            segundo[fila["clave"]] = fila
    return segundo


def leer_registro(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    registro = {}
    for fila in filas:
        if fila["decision"] not in ("pasa", "no pasa"):
            raise ErrorDatos(f"decisión del primer cribado no válida para {fila['clave']}")
        registro[fila["clave"]] = fila
    return registro


def leer_lista_maestra(ruta):
    with open(ruta, encoding="utf-8") as f:
        return set(re.findall(r"^\| `([A-Z0-9]{8})` \|", f.read(), re.MULTILINE))


def emparejar(registro, segundo, lista_maestra=None):
    """Devuelve la lista de pares y los avisos. Falla si faltan o sobran claves."""
    faltan = sorted(set(registro) - set(segundo))
    sobran = sorted(set(segundo) - set(registro))
    if faltan or sobran:
        raise ErrorDatos(f"el segundo cribado no cubre exactamente el registro: faltan {len(faltan)} "
                         f"{faltan[:10]}; sobran {len(sobran)} {sobran[:10]}")
    if lista_maestra is not None:
        pasan = {c for c, f in registro.items() if f["decision"] == "pasa"}
        if pasan != lista_maestra:
            raise ErrorDatos("la columna decision del registro no coincide con listaMaestra118.md")
    avisos = []
    pares = []
    for clave in sorted(registro, key=lambda c: (registro[c]["paquete"], registro[c]["id_paquete"])):
        p, s = registro[clave], segundo[clave]
        if s["id"] and s["id"] != p["id_paquete"]:
            avisos.append(f"{clave}: id {s['id']} en {s['fuente']} y {p['id_paquete']} en el registro")
        pares.append({
            "clave": clave,
            "paquete": p["paquete"],
            "id": p["id_paquete"],
            "titulo": p.get("titulo", ""),
            "p1": p["decision"] == "pasa",
            "p2": pasa_segundo(s["decision"]),
            "primero": p,
            "segundo": s,
        })
    return pares, avisos


# ----------------------------------------------------------------------- estadística

def tabla(pares):
    """a: ambos pasan; b: primero pasa, segundo no; c: primero no, segundo pasa; d: ninguno."""
    a = sum(1 for x in pares if x["p1"] and x["p2"])
    b = sum(1 for x in pares if x["p1"] and not x["p2"])
    c = sum(1 for x in pares if not x["p1"] and x["p2"])
    d = sum(1 for x in pares if not x["p1"] and not x["p2"])
    return a, b, c, d


def kappa_2x2(a, b, c, d):
    n = a + b + c + d
    if n == 0:
        return float("nan")
    po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / (n * n)
    if pe == 1:
        return float("nan")
    return (po - pe) / (1 - pe)


def medidas(a, b, c, d):
    n = a + b + c + d
    po = (a + d) / n if n else float("nan")
    pos = 2 * a / (2 * a + b + c) if (2 * a + b + c) else float("nan")
    neg = 2 * d / (2 * d + b + c) if (2 * d + b + c) else float("nan")
    return {
        "n": n,
        "kappa": kappa_2x2(a, b, c, d),
        "acuerdo_observado": po,
        "acuerdo_positivo": pos,
        "acuerdo_negativo": neg,
        "pabak": 2 * po - 1 if n else float("nan"),
    }


def percentil(valores_ordenados, q):
    """Percentil por interpolación lineal (equivale al método 7 de Hyndman y Fan)."""
    if not valores_ordenados:
        return float("nan")
    pos = (len(valores_ordenados) - 1) * q
    i = math.floor(pos)
    j = min(i + 1, len(valores_ordenados) - 1)
    return valores_ordenados[i] + (valores_ordenados[j] - valores_ordenados[i]) * (pos - i)


def ic_kappa(pares, replicas=REPLICAS, semilla=SEMILLA):
    """IC 95 % por remuestreo de registros con reemplazo (percentiles 2,5 y 97,5)."""
    rng = random.Random(semilla)
    celdas = [(1 if x["p1"] else 0, 1 if x["p2"] else 0) for x in pares]
    n = len(celdas)
    valores = []
    indefinidos = 0
    for _ in range(replicas):
        a = b = c = d = 0
        for _ in range(n):
            u, v = celdas[rng.randrange(n)]
            if u and v:
                a += 1
            elif u:
                b += 1
            elif v:
                c += 1
            else:
                d += 1
        k = kappa_2x2(a, b, c, d)
        if math.isnan(k):
            indefinidos += 1
        else:
            valores.append(k)
    valores.sort()
    return percentil(valores, 0.025), percentil(valores, 0.975), indefinidos


def kappa_nominal(pares_codigos):
    """Kappa de Cohen para dos clasificaciones nominales (lista de pares de etiquetas)."""
    n = len(pares_codigos)
    if n == 0:
        return float("nan")
    categorias = sorted({x for par in pares_codigos for x in par})
    po = sum(1 for u, v in pares_codigos if u == v) / n
    pe = 0.0
    for cat in categorias:
        pe += (sum(1 for u, _ in pares_codigos if u == cat) / n) * \
              (sum(1 for _, v in pares_codigos if v == cat) / n)
    if pe == 1:
        return float("nan")
    return (po - pe) / (1 - pe)


def acuerdo_codigos(pares):
    ambos = [x for x in pares if not x["p1"] and not x["p2"]]
    con_codigo = [x for x in ambos if x["primero"]["criterio"] not in ("", "no registrado", "no aplica")]
    lista = [(normalizar_codigo(x["primero"]["criterio"]), x["segundo"]["codigo"]) for x in con_codigo]
    iguales = sum(1 for u, v in lista if u == v)
    cruces = {}
    for u, v in lista:
        cruces[(u, v)] = cruces.get((u, v), 0) + 1
    return {
        "ambos_excluyen": len(ambos),
        "con_codigo_primero": len(con_codigo),
        "iguales": iguales,
        "proporcion": iguales / len(lista) if lista else float("nan"),
        "kappa": kappa_nominal(lista),
        "cruces": cruces,
    }


def por_paquete(pares):
    resultado = {}
    for paquete in sorted({x["paquete"] for x in pares}):
        sub = [x for x in pares if x["paquete"] == paquete]
        a, b, c, d = tabla(sub)
        resultado[paquete] = ((a, b, c, d), medidas(a, b, c, d))
    return resultado


def muestra_acuerdos(pares, fraccion=FRACCION_MUESTRA, semilla=SEMILLA):
    acuerdos = sorted((x for x in pares if x["p1"] == x["p2"]), key=lambda x: x["clave"])
    k = math.ceil(fraccion * len(acuerdos)) if acuerdos else 0
    rng = random.Random(semilla)
    elegidos = rng.sample(acuerdos, k)
    return sorted(elegidos, key=lambda x: (x["paquete"], x["id"])), len(acuerdos)


# ---------------------------------------------------------------------------- salida

def fmt(x, dec=3):
    if isinstance(x, float) and math.isnan(x):
        return "no definido"
    return f"{x:.{dec}f}".replace(".", ",")


def texto_primero(p):
    if p["decision"] == "pasa":
        return f"pasa ({p.get('decision_detalle', '')}; clase {p.get('clase', '') or 'no registrada'})"
    criterio = p.get("criterio", "") or "no registrado"
    return f"no pasa (criterio: {criterio})"


def escribir_resultados(ruta, pares, avisos, rutas_segundo):
    a, b, c, d = tabla(pares)
    m = medidas(a, b, c, d)
    lo, hi, indef = ic_kappa(pares)
    cod = acuerdo_codigos(pares)
    paq = por_paquete(pares)
    L = []
    L.append("# Acuerdo entre el primer y el segundo cribado")
    L.append("")
    L.append("Generado por `kappa.py` según el análisis inscrito en `protocolo.md`. No editar a mano.")
    L.append("")
    L.append("Entradas: `../registro/decisionesPrimerCribado.csv` (primer cribado) y "
             + ", ".join(f"`{os.path.basename(r)}`" for r in rutas_segundo) + " (segundo cribado).")
    L.append("")
    L.append("## Variable principal: pasa o no pasa a texto completo")
    L.append("")
    L.append("| | Segundo: pasa | Segundo: no pasa | Total |")
    L.append("|---|---:|---:|---:|")
    L.append(f"| **Primero: pasa** | {a} | {b} | {a + b} |")
    L.append(f"| **Primero: no pasa** | {c} | {d} | {c + d} |")
    L.append(f"| **Total** | {a + c} | {b + d} | {m['n']} |")
    L.append("")
    L.append("| Medida | Valor |")
    L.append("|---|---:|")
    L.append(f"| Kappa de Cohen | {fmt(m['kappa'])} |")
    L.append(f"| IC 95 % (remuestreo, {REPLICAS} réplicas, semilla {SEMILLA}, percentiles) | "
             f"[{fmt(lo)}; {fmt(hi)}] |")
    if indef:
        L.append(f"| Réplicas con kappa no definido (excluidas del intervalo) | {indef} |")
    L.append(f"| Acuerdo observado | {fmt(m['acuerdo_observado'])} |")
    L.append(f"| Acuerdo positivo, 2a/(2a+b+c) | {fmt(m['acuerdo_positivo'])} |")
    L.append(f"| Acuerdo negativo, 2d/(2d+b+c) | {fmt(m['acuerdo_negativo'])} |")
    L.append(f"| PABAK, 2·Po − 1 | {fmt(m['pabak'])} |")
    L.append(f"| Discrepancias (b + c) | {b + c} |")
    L.append("")
    L.append("## Kappa por paquete")
    L.append("")
    L.append("| Paquete | n | a | b | c | d | Acuerdo observado | Kappa |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for nombre, ((pa, pb, pc, pd), pm) in paq.items():
        L.append(f"| {nombre} | {pm['n']} | {pa} | {pb} | {pc} | {pd} | "
                 f"{fmt(pm['acuerdo_observado'])} | {fmt(pm['kappa'])} |")
    L.append("")
    L.append("Kappa «no definido» significa que en ese paquete ambos cribados usaron una sola categoría "
             "(acuerdo esperado igual a 1).")
    L.append("")
    L.append("## Acuerdo de código entre las exclusiones compartidas")
    L.append("")
    L.append(f"Ambos excluyen: {cod['ambos_excluyen']} registros. El primer cribado tiene código "
             f"registrado en {cod['con_codigo_primero']}; en el resto el código original no se conservó "
             "y no entra en este cálculo. Del segundo cribado se toma el primer código que escribe.")
    L.append("")
    L.append("| Medida | Valor |")
    L.append("|---|---:|")
    L.append(f"| Registros comparables | {cod['con_codigo_primero']} |")
    L.append(f"| Mismo código | {cod['iguales']} |")
    L.append(f"| Proporción de acuerdo | {fmt(cod['proporcion'])} |")
    L.append(f"| Kappa de Cohen (nominal) | {fmt(cod['kappa'])} |")
    L.append("")
    if cod["cruces"]:
        L.append("| Código del primero | Código del segundo | Registros |")
        L.append("|---|---|---:|")
        for (u, v), k in sorted(cod["cruces"].items()):
            L.append(f"| {u} | {v} | {k} |")
        L.append("")
    if avisos:
        L.append("## Avisos de la lectura")
        L.append("")
        for aviso in avisos:
            L.append(f"- {aviso}")
        L.append("")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return m, (lo, hi), cod


def escribir_discrepancias(ruta, pares):
    disc = [x for x in pares if x["p1"] != x["p2"]]
    L = ["# Discrepancias entre el primer y el segundo cribado", "",
         "Generado por `kappa.py`. Una entrada por registro en que los dos cribados no coinciden en "
         "la variable principal (pasa o no pasa a texto completo). La resolución la toman los dos autores "
         "por consenso, con el resumen delante y, si hace falta, el texto completo (`protocolo.md`). "
         "Los campos de resolución se rellenan a mano; no vuelvas a generar este archivo después.", "",
         f"Discrepancias: {len(disc)}.", ""]
    for x in disc:
        p, s = x["primero"], x["segundo"]
        L.append(f"## {x['id']} · `{x['clave']}`")
        L.append("")
        L.append(f"- **Título:** {x['titulo']}")
        L.append(f"- **Paquete:** {x['paquete']}")
        L.append(f"- **Primer cribado:** {texto_primero(p)}. Fuente: {p.get('fuente_decision', '')}"
                 + (f"; criterio en {p['fuente_criterio']}" if p.get("fuente_criterio") else "")
                 + (f". Corrección registrada: {p['correccion']}" if p.get("correccion") else ""))
        L.append("- **Evidencia del primer cribado:** no conservada (ver `../registro/README.md`).")
        L.append(f"- **Segundo cribado:** {s['decision_literal']}; criterio: {s['criterio'] or '—'}; "
                 f"clase: {s['clase'] or '—'}. Fuente: {s['fuente']}")
        L.append(f"- **Evidencia del segundo cribado:** {s['evidencia'] or '—'}")
        if s["nota"]:
            L.append(f"- **Nota del segundo cribado:** {s['nota']}")
        L.append("- **Resolución de los autores:** ")
        L.append("- **Criterio aplicado en la resolución:** ")
        L.append("- **Motivo:** ")
        L.append("- **¿Se consultó el texto completo?:** ")
        L.append("")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return len(disc)


def escribir_muestra(ruta, pares):
    elegidos, total = muestra_acuerdos(pares)
    L = ["# Muestra de acuerdos para revisión de los autores", "",
         f"Generado por `kappa.py`. Muestra aleatoria simple del {int(FRACCION_MUESTRA * 100)} % de los "
         f"acuerdos en la variable principal, redondeado hacia arriba: {len(elegidos)} de {total}. "
         f"Los acuerdos se ordenan por clave y se extraen con `random.Random({SEMILLA}).sample`.", "",
         "| Id | Clave | Paquete | Decisión común | Criterio primero | Criterio segundo | "
         "Revisión de los autores | Motivo |",
         "|---|---|---|---|---|---|---|---|"]
    for x in elegidos:
        comun = "pasa" if x["p1"] else "no pasa"
        L.append(f"| {x['id']} | `{x['clave']}` | {x['paquete']} | {comun} | "
                 f"{x['primero'].get('criterio', '')} | {x['segundo']['criterio'] or '—'} |  |  |")
    L.append("")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return len(elegidos), total


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cribado2", nargs="*", help="tablas del segundo cribado (por defecto DIR/cribado2-*.md)")
    ap.add_argument("--registro", default=os.path.join(SLR, "registro", "decisionesPrimerCribado.csv"))
    ap.add_argument("--lista-maestra", default=os.path.join(SLR, "listaMaestra118.md"))
    ap.add_argument("--salida", default=AQUI)
    ap.add_argument("--forzar", action="store_true")
    args = ap.parse_args(argv)

    rutas = args.cribado2 or sorted(glob.glob(os.path.join(args.salida, "cribado2-*.md")))
    if not rutas:
        print("ERROR: no hay tablas cribado2-*.md", file=sys.stderr)
        return 2
    destino_disc = os.path.join(args.salida, "discrepancias.md")
    if os.path.exists(destino_disc) and not args.forzar:
        print(f"ERROR: {destino_disc} ya existe; usa --forzar para sobrescribirlo", file=sys.stderr)
        return 2
    try:
        registro = leer_registro(args.registro)
        lista = leer_lista_maestra(args.lista_maestra) if args.lista_maestra else None
        segundo = leer_segundo(rutas)
        pares, avisos = emparejar(registro, segundo, lista)
    except ErrorDatos as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    m, (lo, hi), cod = escribir_resultados(os.path.join(args.salida, "resultados.md"), pares, avisos, rutas)
    nd = escribir_discrepancias(destino_disc, pares)
    nm, na = escribir_muestra(os.path.join(args.salida, "muestraAcuerdos.md"), pares)
    a, b, c, d = tabla(pares)
    print(f"n={m['n']} a={a} b={b} c={c} d={d}")
    print(f"kappa={fmt(m['kappa'])} IC95=[{fmt(lo)}; {fmt(hi)}] Po={fmt(m['acuerdo_observado'])} "
          f"Ppos={fmt(m['acuerdo_positivo'])} Pneg={fmt(m['acuerdo_negativo'])} PABAK={fmt(m['pabak'])}")
    print(f"acuerdo de código: {cod['iguales']}/{cod['con_codigo_primero']}")
    print(f"discrepancias={nd}; muestra de acuerdos={nm}/{na}")
    for aviso in avisos:
        print("AVISO", aviso)
    return 0


if __name__ == "__main__":
    sys.exit(main())
