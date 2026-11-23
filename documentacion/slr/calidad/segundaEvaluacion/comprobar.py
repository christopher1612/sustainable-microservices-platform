"""Comprueba la aritmética de las fichas de la segunda evaluación y genera los CSV.

Lee cada ficha <CLAVE>.md de esta carpeta, recalcula rigor, metrología, global y
banda según las reglas 6–8 del instrumento (sección 3), compara con lo que dice la
ficha y escribe items.csv y resumen.csv. Sale con código 1 si algo no cuadra.

Uso: python3 comprobar.py
"""

import csv
import re
import sys
from fractions import Fraction
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
VALOR = {"Sí": Fraction(1), "Parcial": Fraction(1, 2), "No": Fraction(0)}
ITEMS_TIPO = {
    "E": ["E1", "E2", "E3", "E4"],
    "C": ["C1", "C2", "C3", "C4"],
    "P": ["P1", "P2", "P3", "P4", "P5"],
    "R": ["R1", "R2", "R3", "R4", "R5"],
    "S": ["S1", "S2", "S3", "S4"],
}
ITEMS_G = ["G1", "G2", "G3", "G4", "G5", "G6"]
ITEMS_M = [f"M{i}" for i in range(1, 8)]


def num(texto):
    return Fraction(texto.replace(",", "."))


def dos_decimales(fr):
    # Redondeo a dos decimales con mitades hacia arriba (cifras positivas).
    return f"{float(fr) + 1e-12:.2f}".replace(".", ",")


def banda(fr):
    if fr >= Fraction(3, 4):
        return "alta"
    if fr >= Fraction(1, 2):
        return "media"
    return "baja"


def leer_ficha(ruta):
    texto = ruta.read_text(encoding="utf-8")
    # La sección «Normalización del …» (reglasDeAplicacion.md) va al final y no forma parte
    # de la evaluación tal como se escribió; la lee ../consolidar.py.
    corte = re.search(r"^## Normalización del ", texto, re.M)
    if corte:
        texto = texto[: corte.start()]
    clave = re.search(r"^# Calidad · `([A-Z0-9]{8})`", texto, re.M).group(1)
    tipo = re.search(r"^\*\*Tipo:\*\* ([RSPEC]),", texto, re.M).group(1)
    bloque_m = re.search(r"^\*\*Bloque M:\*\* (aplica|NA)", texto, re.M).group(1)
    filas = {}
    for m in re.finditer(r"^\| ([GEPCRSM]\d) \| (Sí|Parcial|No|NA) \| ([^|]*) \|", texto, re.M):
        item, resp, val = m.group(1), m.group(2), m.group(3).strip()
        if item in filas:
            raise ValueError(f"{clave}: ítem {item} repetido")
        filas[item] = (resp, val)
    declarado = {
        "rigor": re.search(r"^\*\*Rigor \(G \+ tipo\):\*\* (\S+) \(([\d,]+) / (\d+)\)", texto, re.M),
        "metrologia": re.search(r"^\*\*Metrología \(M\):\*\* (\S+)(?: \(([\d,]+) / (\d+)\))?", texto, re.M),
        "global": re.search(r"^\*\*Global:\*\* (\S+) \(([\d,]+) / (\d+)\) → banda (\w+)", texto, re.M),
    }
    return clave, tipo, bloque_m, filas, declarado


def comprobar(ruta, errores):
    clave, tipo, bloque_m, filas, decl = leer_ficha(ruta)
    esperados = ITEMS_G + ITEMS_TIPO[tipo] + (ITEMS_M if bloque_m == "aplica" else [])
    if sorted(filas) != sorted(esperados):
        errores.append(f"{clave}: ítems {sorted(filas)} en lugar de {sorted(esperados)}")
    filas_csv = []
    sumas = {"G": [Fraction(0), 0], "T": [Fraction(0), 0], "M": [Fraction(0), 0]}
    for item in esperados:
        resp, val = filas.get(item, ("?", "?"))
        grupo = "G" if item in ITEMS_G else ("M" if item in ITEMS_M else "T")
        if resp == "NA":
            if val not in ("—", "-", ""):
                errores.append(f"{clave} {item}: NA con valor {val!r}")
            filas_csv.append([clave, item, resp, "NA"])
            continue
        if resp not in VALOR:
            errores.append(f"{clave} {item}: respuesta {resp!r}")
            continue
        if num(val) != VALOR[resp]:
            errores.append(f"{clave} {item}: {resp} con valor {val}")
        sumas[grupo][0] += VALOR[resp]
        sumas[grupo][1] += 1
        filas_csv.append([clave, item, resp, val.replace(",", ".")])

    s_rig = sumas["G"][0] + sumas["T"][0]
    n_rig = sumas["G"][1] + sumas["T"][1]
    rigor = s_rig / n_rig
    s_m, n_m = sumas["M"]
    metro = s_m / n_m if n_m else None
    s_gl, n_gl = s_rig + s_m, n_rig + n_m
    glob = s_gl / n_gl

    def cotejar(nombre, m, valor, suma, n):
        if m is None:
            errores.append(f"{clave}: falta la línea de {nombre}")
            return
        if m.group(1) != dos_decimales(valor):
            errores.append(f"{clave} {nombre}: declara {m.group(1)}, calculado {dos_decimales(valor)}")
        if num(m.group(2)) != suma or int(m.group(3)) != n:
            errores.append(f"{clave} {nombre}: declara ({m.group(2)} / {m.group(3)}), calculado ({suma} / {n})")

    cotejar("rigor", decl["rigor"], rigor, s_rig, n_rig)
    if metro is None:
        if decl["metrologia"] is None or decl["metrologia"].group(1) != "NA":
            errores.append(f"{clave}: metrología debería ser NA")
    else:
        cotejar("metrología", decl["metrologia"], metro, s_m, n_m)
    cotejar("global", decl["global"], glob, s_gl, n_gl)
    if decl["global"] and decl["global"].group(4) != banda(glob):
        errores.append(f"{clave}: banda {decl['global'].group(4)}, calculada {banda(glob)}")

    resumen = [
        clave,
        tipo,
        bloque_m,
        f"{float(rigor):.2f}",
        "NA" if metro is None else f"{float(metro):.2f}",
        f"{float(glob):.2f}",
        banda(glob),
    ]
    return filas_csv, resumen


def main():
    errores = []
    items, resumen = [], []
    fichas = sorted(p for p in CARPETA.glob("*.md") if re.fullmatch(r"[A-Z0-9]{8}\.md", p.name))
    for ruta in fichas:
        f, r = comprobar(ruta, errores)
        items.extend(f)
        resumen.append(r)
    with open(CARPETA / "items.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["clave", "item", "respuesta", "valor"])
        w.writerows(items)
    with open(CARPETA / "resumen.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["clave", "tipo", "bloque_m", "rigor", "metrologia", "global", "banda"])
        w.writerows(resumen)
    for r in resumen:
        print(" ".join(r))
    print(f"{len(fichas)} fichas, {len(items)} filas de ítems")
    if errores:
        print("ERRORES:")
        for e in errores:
            print(" -", e)
        sys.exit(1)
    print("Aritmética correcta en todas las fichas.")


if __name__ == "__main__":
    main()
