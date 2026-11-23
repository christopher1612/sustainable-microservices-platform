"""Construye la referencia de deduplicación: los 273 del RIS congelado con su clave de Zotero.

Fecha: 2026-11-14. Solo biblioteca estándar.
Uso: python3 bn00_corpus.py <ris> <corpus273.json> <inc41.json> <listaMaestra118.md> <salida.json>
Une el RIS (título, año, DOI) con corpus273.json (clave -> DOI tomado de Zotero). Los
registros del RIS sin DOI se emparejan por título normalizado con las fichas de las olas.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import leer_ris, ndoi, ntit, guardar

ris, c273, i41, lm, sal = sys.argv[1:6]
regs = leer_ris(ris)
corpus = json.load(open(c273))
inc = json.load(open(i41))
d2k = {ndoi(v["doi"]): k for k, v in corpus.items()}
lm118 = set(re.findall(r"`([A-Z0-9]{8})`", open(lm).read()))
out = []
usadas = set()
for r in regs:
    k = d2k.get(r.get("doi", ""))
    out.append({"clave": k, "doi": r.get("doi", ""), "titulo": r.get("title", ""), "anio": r.get("year"),
                "tnorm": ntit(r.get("title", ""))})
    if k:
        usadas.add(k)
resto = {k: v for k, v in corpus.items() if k not in usadas}
# Registros sin DOI en el RIS: corpus273 los trae con DOI vacío ("no"); se emparejan por año,
# que es único entre ellos (comprobado por la aserción).
sin = [o for o in out if not o["clave"]]
for o in sin:
    cand = [k for k, v in resto.items() if v.get("year") == o["anio"]]
    assert len(cand) == 1, (o, cand)
    o["clave"] = cand[0]
    o["nota"] = "sin DOI en el RIS; clave emparejada por año entre los registros sin DOI"
    resto.pop(cand[0])
assert not resto, resto
for o in out:
    o["en41"] = o["clave"] in inc
    o["en118"] = o["clave"] in lm118
guardar(out, sal)
print("registros RIS", len(regs), "salida", len(out), "con clave", sum(1 for o in out if o["clave"]),
      "en41", sum(o["en41"] for o in out), "en118", sum(o["en118"] for o in out))
for o in out:
    if o.get("nota"):
        print(o)
