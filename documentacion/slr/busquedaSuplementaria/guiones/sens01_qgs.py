"""Validación de sensibilidad, paso 1: une los primarios de las revisiones fuente (QGS) y los
cruza con el corpus canónico, la bola de nieve y la búsqueda suplementaria.

Fecha: 2026-11-14. Solo biblioteca estándar.
Uso: python3 sens01_qgs.py <dir_datos_sup> <dir_datos_bola>
Entradas (en <dir_datos_sup>): competidoras_odea2026_primarios.json, qgs_primarios_{araujo2024,
perdigao2026,vali2026,xiao2024}.json, candidatos.json y paquete_ids.json de esta búsqueda;
(en <dir_datos_bola>): corpus273_referencia.json, candidatos.json, paquete_ids.json.
Regla (protocolo.md §6): revisiones no semilla = O'Dea 2026 y Xiao 2024 (QGS-E); semilla =
Araujo 2024, Perdigão 2026, Vali 2026 (QGS-I). Ventana de miembros: 2020-2027.
Unión por DOI normalizado y, sin DOI, por título normalizado (razón >= 0,93).
Peticiones: OpenAlex por DOI (lotes de 50) y Semantic Scholar /paper/batch para el resumen
de los primarios que no se cribaron en ninguna vía; respuestas en crudo/meta/qgs_*.
Salidas: qgs_union.json (una fila por primario único con su procedencia y estado en cada vía)
y qgs_candidatos.json (formato de candidatos, estado 'a_cribado' para los que necesitan cribado
propio: no están en los 273 y no se cribaron en la bola de nieve ni en la búsqueda suplementaria).
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bolaDeNieve", "guiones"))
from comun import abstract_oa, guardar, http_json, ndoi, ntit, sim  # noqa: E402

ds, db = sys.argv[1:3]
meta = os.path.join(ds, "crudo", "meta")
os.makedirs(meta, exist_ok=True)
REV = {"odea2026": "E", "xiao2024": "E", "araujo2024": "I", "perdigao2026": "I", "vali2026": "I"}

prim = []
for p in json.load(open(os.path.join(ds, "competidoras_odea2026_primarios.json"))):
    prim.append({"rev": "odea2026", "rid": p["rid"], "doi": ndoi(p.get("doi")), "titulo": p.get("title") or "",
                 "anio": p.get("year"), "resumen": p.get("resumen_openalex") if isinstance(p.get("resumen_openalex"), str) else ""})
for r in ("araujo2024", "perdigao2026", "vali2026", "xiao2024"):
    for p in json.load(open(os.path.join(ds, f"qgs_primarios_{r}.json")))["primarios"]:
        prim.append({"rev": r, "rid": p["rid"], "doi": ndoi(p.get("doi")), "titulo": p.get("titulo") or p.get("cita") or "",
                     "anio": p.get("anio") or p.get("anio_cita"),
                     "resumen": p.get("resumen") if isinstance(p.get("resumen"), str) else ""})

# Unión
union = []
for p in prim:
    hit = None
    for u in union:
        if p["doi"] and p["doi"] in u["dois"]:
            hit = u
            break
        if (not p["doi"] or not u["dois"]) and len(ntit(p["titulo"])) > 15 and \
                sim(ntit(p["titulo"]), ntit(u["titulo"])) >= 0.93:
            hit = u
            break
    if hit:
        hit["revs"].add(p["rev"])
        hit["rids"].append(f'{p["rev"]}:{p["rid"]}')
        if p["doi"]:
            hit["dois"].add(p["doi"])
        hit["resumen"] = hit["resumen"] or p["resumen"]
        hit["anio"] = hit["anio"] or p["anio"]
    else:
        union.append({"dois": {p["doi"]} if p["doi"] else set(), "titulo": p["titulo"], "anio": p["anio"],
                      "resumen": p["resumen"], "revs": {p["rev"]}, "rids": [f'{p["rev"]}:{p["rid"]}']})

corpus = json.load(open(os.path.join(db, "corpus273_referencia.json")))
c_doi = {o["doi"]: o for o in corpus if o["doi"]}
c_tit = [(o["tnorm"], o) for o in corpus if o["tnorm"]]


def vias(path_cand, path_ids, path_dec):
    cand = json.load(open(path_cand))
    ids = json.load(open(path_ids)) if os.path.exists(path_ids) else {}
    k2id = {v: k for k, v in ids.items()}
    dec = {}
    for f in path_dec:
        if os.path.exists(f):
            for l in open(f, encoding="utf-8"):
                if l.strip() and not l.startswith("#"):
                    x = l.rstrip("\n").split("\t")
                    dec[x[0]] = x[1]
    by_doi, by_tit = {}, {}
    for o in cand:
        for d in o.get("dois", []):
            by_doi[d] = o
        if o.get("titulo"):
            by_tit[ntit(o["titulo"])] = o
    return cand, by_doi, by_tit, k2id, dec


bc, b_doi, b_tit, b_k2id, b_dec = vias(os.path.join(db, "candidatos.json"), os.path.join(db, "paquete_ids.json"),
                                      [os.path.join(db, "decisiones.tsv")])
sc, s_doi, s_tit, s_k2id, s_dec = vias(os.path.join(ds, "candidatos.json"), os.path.join(ds, "paquete_ids.json"),
                                      [os.path.join(ds, "decisiones.tsv")])


def buscar(u, by_doi, by_tit):
    for d in u["dois"]:
        if d in by_doi:
            return by_doi[d]
    t = ntit(u["titulo"])
    if len(t) > 15 and t in by_tit:
        return by_tit[t]
    return None


for u in union:
    u["particion"] = "E" if any(REV[r] == "E" for r in u["revs"]) else "I"
    try:
        u["anio"] = int(str(u["anio"])[:4]) if u["anio"] else None
    except ValueError:
        u["anio"] = None
    u["ventana"] = u["anio"] is not None and 2020 <= u["anio"] <= 2027
    c = next((c_doi[d] for d in u["dois"] if d in c_doi), None)
    if not c:
        t = ntit(u["titulo"])
        for tt, o in c_tit:
            if len(t) > 15 and sim(t, tt) >= 0.93:
                c = o
                break
    u["en273"] = bool(c)
    u["clave"] = c["clave"] if c else ""
    u["en118"] = bool(c and c["en118"])
    u["en41"] = bool(c and c["en41"])
    b = buscar(u, b_doi, b_tit)
    u["bola_estado"] = b["estado"] if b else ""
    u["bola_id"] = b_k2id.get(b["id"], "") if b else ""
    u["bola_decision"] = b_dec.get(u["bola_id"], "") if u["bola_id"] else ""
    s = buscar(u, s_doi, s_tit)
    u["sup_estado"] = s["estado"] if s else ""
    u["sup_ruta"] = s.get("ruta", "") if s else ""
    u["sup_id"] = s_k2id.get(s["id"], "") if s else ""
    u["sup_decision"] = s_dec.get(u["sup_id"], "") if u["sup_id"] else ""
    if u["sup_estado"] == "dup_bola" and s:
        u["sup_dup_bola"] = s.get("dup_bola_id", "")
    u["requiere_cribado_propio"] = u["ventana"] and not u["en273"] and not u["bola_id"] and not u["sup_id"]

# Resúmenes para los que requieren cribado propio
falta = [u for u in union if u["requiere_cribado_propio"] and not u["resumen"]]
dois = sorted({d for u in falta for d in u["dois"]})
oa = {}
for i in range(0, len(dois), 50):
    ruta = os.path.join(meta, f"qgs_oa_{i // 50:03d}.json")
    if os.path.exists(ruta):
        r = json.load(open(ruta))
    else:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
            {"filter": "doi:" + "|".join(dois[i:i + 50]), "per-page": 50,
             "select": "id,doi,title,publication_year,type,abstract_inverted_index,authorships,primary_location"})
        cod, r = http_json(url, "openalex")
        if cod != 200:
            print("OpenAlex HTTP", cod)
            continue
        guardar(r, ruta)
    for w in r.get("results", []):
        oa[ndoi(w.get("doi"))] = w
for u in falta:
    w = next((oa[d] for d in u["dois"] if d in oa), None)
    if w:
        u["resumen"] = abstract_oa(w.get("abstract_inverted_index"))
        u["autores"] = "; ".join(a["author"]["display_name"] for a in (w.get("authorships") or [])[:12])
falta = [u for u in falta if not u["resumen"] and u["dois"]]
ids = ["DOI:" + sorted(u["dois"])[0] for u in falta]
if ids:
    ruta = os.path.join(meta, "qgs_s2batch.json")
    if os.path.exists(ruta):
        r = json.load(open(ruta))
    else:
        cod, res = http_json("https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,abstract,authors",
                             "s2", data=json.dumps({"ids": ids}).encode(), cabeceras={"Content-Type": "application/json"})
        r = {"ids": ids, "res": res if cod == 200 else []}
        if cod == 200:
            guardar(r, ruta)
    m = dict(zip(r["ids"], r["res"]))
    for u in falta:
        p = m.get("DOI:" + sorted(u["dois"])[0])
        if p and p.get("abstract"):
            u["resumen"] = p["abstract"]

out = []
for u in union:
    u["dois"] = sorted(u["dois"])
    u["revs"] = sorted(u["revs"])
    out.append(u)
guardar(out, os.path.join(ds, "qgs_union.json"))
cand = []
for u in out:
    if u["requiere_cribado_propio"]:
        cand.append({"id": u["dois"][0] if u["dois"] else "qgs:" + ntit(u["titulo"])[:50], "dois": u["dois"],
                     "titulo": u["titulo"], "anio": u["anio"], "autores": u.get("autores", ""),
                     "resumen": u["resumen"], "estado": "a_cribado", "sin_resumen": not u["resumen"]})
guardar(cand, os.path.join(ds, "qgs_candidatos.json"))
from collections import Counter  # noqa: E402
print("primarios", len(prim), "únicos", len(out), "por partición", Counter(u["particion"] for u in out))
print("en ventana", sum(u["ventana"] for u in out), "en273", sum(u["en273"] for u in out if u["ventana"]),
      "requieren cribado propio", len(cand), "sin resumen", sum(c["sin_resumen"] for c in cand))
