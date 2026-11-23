"""Construye la tabla de cribado a partir de las decisiones registradas y la valida.

Fecha: 2026-11-14. Solo biblioteca estándar.
Uso: python3 cr02_tabla.py <candidatos.json> <ids.json> <decisiones.tsv> <salida.md> <titulo>
decisiones.tsv: una línea por id, separada por tabuladores:
  id  decisión  criterio  clase  evidencia  nota
Validaciones: todos los ids del paquete tienen decisión; decisión en {incluir, excluir,
frontera}; criterio en la lista del protocolo; la evidencia es una subcadena literal del
resumen (o del título si no hay resumen), comparada sin distinguir mayúsculas ni espacios.
"""
import json
import re
import sys
from collections import Counter

cand_path, ids_path, dec_path, sal, titulo = sys.argv[1:6]
cand = {c["id"]: c for c in json.load(open(cand_path))}
ids = json.load(open(ids_path))
CRIT = {"CI", "no-CI1", "no-CI2", "no-CI5", "CE1", "CE2", "CE3", "CE4", "CE5", "CE6", "CE7", "no-CI3", "no-CI4"}
DEC = {"incluir", "excluir", "frontera"}


def norm(s):
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


dec = {}
for n, linea in enumerate(open(dec_path, encoding="utf-8"), 1):
    if not linea.strip() or linea.startswith("#"):
        continue
    p = linea.rstrip("\n").split("\t")
    assert len(p) == 6, (n, p)
    dec[p[0]] = p[1:]
errores = []
faltan = [i for i in ids if i not in dec]
if faltan:
    errores.append(f"sin decisión: {faltan}")
filas = []
for rid, clave in ids.items():
    if rid not in dec:
        continue
    d, cr, cl, ev, nota = dec[rid]
    c = cand[clave]
    if d not in DEC:
        errores.append(f"{rid} decisión {d}")
    for x in cr.split("/"):
        if x.strip() not in CRIT:
            errores.append(f"{rid} criterio {cr}")
    fuente = c.get("resumen") or c.get("titulo") or ""
    if norm(ev) not in norm(fuente):
        errores.append(f"{rid} evidencia no literal: {ev[:80]}")
    filas.append((rid, clave, d, cr, cl, ev.replace("|", "/"), nota.replace("|", "/")))
cnt = Counter(f[2] for f in filas)
crit = Counter(f[3] for f in filas if f[2] == "excluir")
clases = Counter(f[4] for f in filas if f[2] != "excluir")
out = [f"# {titulo}", "",
       "**Etapa:** título y resumen. **Estado:** primer cribado, provisional hasta el segundo cribado independiente y la adjudicación.",
       "**Criterios:** `documentacion/protocoloRevisionSistematica.md` §6–7 y reglas del 2026-10-18 (`documentacion/slr/ola1-A.md`).",
       "La evidencia es una frase literal del resumen (o del título cuando no hay resumen); el guion `cr02_tabla.py` lo comprueba.", "",
       "## Balance", "", "| Resultado | Registros |", "|---|---:|"]
for k in ("incluir", "frontera", "excluir"):
    out.append(f"| {k} | {cnt.get(k, 0)} |")
out.append(f"| total | {len(filas)} |")
out += ["", "| Criterio de exclusión | Registros |", "|---|---:|"]
for k, v in sorted(crit.items(), key=lambda x: -x[1]):
    out.append(f"| {k} | {v} |")
out += ["", "| Clase (incluir y frontera) | Registros |", "|---|---:|"]
for k, v in sorted(clases.items(), key=lambda x: -x[1]):
    out.append(f"| {k} | {v} |")
out += ["", "## Decisiones", "", "| id | clave | decisión | criterio | clase | evidencia | nota |", "|---|---|---|---|---|---|---|"]
for f in filas:
    out.append("| " + " | ".join([f[0], f"`{f[1]}`"] + list(f[2:])) + " |")
open(sal, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(dict(cnt), dict(crit))
if errores:
    print("ERRORES:")
    print("\n".join(errores))
    sys.exit(1)
