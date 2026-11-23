"""Indicador (no un segundo nivel): enlaces entre los candidatos que pasan el cribado del nivel 1
y referencias de esos candidatos que no estaban en ningún conjunto identificado.

Fecha: 2026-11-14. Solo biblioteca estándar.
Uso: python3 bn04_indicador_saturacion.py <dir_datos>
Consulta OpenAlex (un lote por DOI) para obtener referenced_works de los candidatos que pasan
(incluir o frontera) y cuenta: (a) referencias a otros candidatos que pasan; (b) referencias a
obras de los 273, a semillas o a candidatos del nivel 1; (c) referencias a obras no vistas.
Las obras no vistas no se criban: solo dimensionan lo que quedaría para un segundo nivel.
"""
import json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import guardar, http_json, ndoi

dd = sys.argv[1]
cand = json.load(open(os.path.join(dd, "candidatos.json")))
ids = json.load(open(os.path.join(dd, "paquete_ids.json")))
dec = {l.split("\t")[0]: l.split("\t")[1] for l in open(os.path.join(dd, "decisiones.tsv")) if not l.startswith("#")}
cc = {o["id"]: o for o in cand}
pasan = [cc[k] for r, k in ids.items() if dec.get(r) in ("incluir", "frontera")]
dois = [o["dois"][0] for o in pasan if o.get("dois")]
ruta = os.path.join(dd, "crudo", "meta", "indicador_refs.json")
if os.path.exists(ruta):
    r = json.load(open(ruta))
else:
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"filter": "doi:" + "|".join(dois), "per-page": 50, "select": "id,doi,referenced_works"})
    cod, r = http_json(url, "openalex")
    guardar(r, ruta)
oa_pasan = {w for o in pasan for w in o.get("oa", [])}
oa_vistos = {w for o in cand for w in o.get("oa", [])}
refs_sem = set()
for f in os.listdir(os.path.join(dd, "crudo", "openalex")):
    if f.endswith("_atras.json"):
        x = json.load(open(os.path.join(dd, "crudo", "openalex", f)))
        if x.get("id"):
            refs_sem.add(x["id"].split("/")[-1])
internos, vistos, nuevos, total = 0, 0, set(), 0
for w in r.get("results", []):
    yo = w["id"].split("/")[-1]
    for ref in w.get("referenced_works") or []:
        ref = ref.split("/")[-1]
        total += 1
        if ref in oa_pasan and ref != yo:
            internos += 1
        elif ref in oa_vistos or ref in refs_sem:
            vistos += 1
        else:
            nuevos.add(ref)
out = {"candidatos_que_pasan": len(pasan), "con_doi": len(dois), "resueltos_openalex": len(r.get("results", [])),
       "referencias": total, "a_otros_que_pasan": internos, "a_obras_ya_vistas": vistos,
       "obras_no_vistas_unicas": len(nuevos)}
co = json.load(open(os.path.join(dd, "conteos.json")))
co["indicador_segundo_nivel"] = out
guardar(co, os.path.join(dd, "conteos.json"))
print(out)
