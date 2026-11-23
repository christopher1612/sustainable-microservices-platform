"""Búsqueda suplementaria: unifica fuentes, deduplica, completa metadatos y prefiltra.

Fecha de ejecución: 2026-11-14. Solo biblioteca estándar.
Uso:
  python3 sup02_candidatos.py <dir_datos_sup> <dir_datos_bola>
Entradas: <dir_datos_sup>/crudo (sup01), <dir_datos_bola>/corpus273_referencia.json y
<dir_datos_bola>/candidatos.json (para la deduplicación entre vías).
Peticiones nuevas en <dir_datos_sup>/crudo/meta/: OpenAlex por DOI (lotes de 50),
Semantic Scholar /paper/batch, Crossref /works/<doi> y Crossref por título para
preprints de arXiv sin DOI editorial.
Rutas: PRINCIPAL = OpenAlex(P∧V∧L) ∪ Semantic Scholar ∪ arXiv ∪ DBLP; S-L = solo en OpenAlex(P∧V).
Salidas: candidatos.json y conteos.json en <dir_datos_sup>.
Umbrales: título normalizado razón >= 0,93 con año ±1 = duplicado. P5 si > 400 tras P4 (por ruta).
Actualización: OpenAlex created_date > 2026-10-18 (si no hay, fecha de publicación > 2026-10-18).
"""
import glob
import json
import os
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bolaDeNieve", "guiones"))
from comun import (abstract_oa, guardar, http_json, ndoi, ntit, p1_anio, p2_tipo, p3_idioma,  # noqa: E402
                   p4_terminos, p5_estricto, sim)

dsup, dbola = sys.argv[1:3]
crudo = os.path.join(dsup, "crudo")
meta_dir = os.path.join(crudo, "meta")
os.makedirs(meta_dir, exist_ok=True)
corpus = json.load(open(os.path.join(dbola, "corpus273_referencia.json")))
c_doi = {o["doi"]: o for o in corpus if o["doi"]}
c_tit = [(o["tnorm"], o) for o in corpus if o["tnorm"]]
bola = json.load(open(os.path.join(dbola, "candidatos.json")))
b_doi = {}
b_tit = {}
for o in bola:
    for d in o["dois"]:
        b_doi[d] = o
    if o.get("titulo"):
        b_tit[ntit(o["titulo"])] = o

regs = []  # registros por fuente


def oa_reg(r, fuente):
    src = (r.get("primary_location") or {}).get("source") or {}
    return {"fuente": fuente, "doi": ndoi(r.get("doi")), "oa": r["id"].split("/")[-1],
            "arxiv": "", "titulo": r.get("title") or "", "anio": r.get("publication_year"),
            "tipo": r.get("type"), "idioma": r.get("language"),
            "resumen": abstract_oa(r.get("abstract_inverted_index")), "sede": src.get("display_name") or "",
            "autores": "; ".join(a["author"]["display_name"] for a in (r.get("authorships") or [])[:12]),
            "oa_url": (r.get("open_access") or {}).get("oa_url") or "", "created_date": r.get("created_date"),
            "fecha_pub": None}


pvl = json.load(open(os.path.join(crudo, "openalex", "openalex_PVL.json")))
pv = json.load(open(os.path.join(crudo, "openalex", "openalex_PV.json")))
ids_pvl = {r["id"] for r in pvl["results"]}
oa_rec = {}
for r in pvl["results"]:
    regs.append(oa_reg(r, "openalex"))
    oa_rec[ndoi(r.get("doi"))] = r
for r in pv["results"]:
    if r["id"] not in ids_pvl:
        regs.append(oa_reg(r, "openalex_SL"))
        oa_rec[ndoi(r.get("doi"))] = r

s2 = json.load(open(os.path.join(crudo, "s2", "s2_PVL.json")))
for p in s2["results"]:
    ext = p.get("externalIds") or {}
    regs.append({"fuente": "s2", "doi": ndoi(ext.get("DOI")), "oa": "", "s2": p.get("paperId"),
                 "arxiv": ext.get("ArXiv") or "", "titulo": p.get("title") or "", "anio": p.get("year"),
                 "tipo": ",".join(p.get("publicationTypes") or []) or None, "idioma": None,
                 "resumen": p.get("abstract") or "", "sede": p.get("venue") or "",
                 "autores": "; ".join(a.get("name", "") for a in (p.get("authors") or [])[:12]),
                 "oa_url": (p.get("openAccessPdf") or {}).get("url") or "", "created_date": None,
                 "fecha_pub": p.get("publicationDate")})

NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
for f in sorted(glob.glob(os.path.join(crudo, "arxiv", "arxiv_PVL_*.xml"))):
    root = ET.parse(f).getroot()
    for e in root.findall("a:entry", NS):
        aid = re.sub(r"v\d+$", "", e.findtext("a:id", "", NS).split("/abs/")[-1])
        doi = e.findtext("x:doi", "", NS)
        regs.append({"fuente": "arxiv", "doi": ndoi(doi), "oa": "", "arxiv": aid,
                     "titulo": re.sub(r"\s+", " ", e.findtext("a:title", "", NS)).strip(),
                     "anio": int(e.findtext("a:published", "0000", NS)[:4]),
                     "tipo": "article" if doi else "preprint", "idioma": "en",
                     "resumen": re.sub(r"\s+", " ", e.findtext("a:summary", "", NS)).strip(),
                     "sede": e.findtext("x:journal_ref", "", NS) or "arXiv",
                     "autores": "; ".join(a.findtext("a:name", "", NS) for a in e.findall("a:author", NS)[:12]),
                     "oa_url": "https://arxiv.org/pdf/" + aid, "created_date": None,
                     "fecha_pub": e.findtext("a:published", "", NS)[:10]})

TIPO_DBLP = {"Journal Articles": "article", "Conference and Workshop Papers": "proceedings-article",
             "Parts in Books or Collections": "book-chapter", "Informal and Other Publications": "preprint",
             "Editorship": "book", "Books and Theses": "book", "Reference Works": "other",
             "Data and Artifacts": "dataset"}
dblp_vistos = set()
for f in sorted(glob.glob(os.path.join(crudo, "dblp", "dblp_micro*.json"))):
    r = json.load(open(f))
    for h in r["result"]["hits"].get("hit", []) or []:
        i = h["info"]
        if i.get("key") in dblp_vistos:
            continue
        dblp_vistos.add(i.get("key"))
        try:
            y = int(i.get("year"))
        except Exception:
            y = None
        au = i.get("authors", {}).get("author", [])
        au = au if isinstance(au, list) else [au]
        ee = i.get("ee") or ""
        ee = ee[0] if isinstance(ee, list) else ee
        ax = re.search(r"arxiv\.org/abs/([\d.]+)", ee)
        regs.append({"fuente": "dblp", "doi": ndoi(i.get("doi")), "oa": "", "arxiv": ax.group(1) if ax else "",
                     "titulo": re.sub(r"\.$", "", i.get("title", "")), "anio": y,
                     "tipo": TIPO_DBLP.get(i.get("type"), "other"), "idioma": None, "resumen": "",
                     "sede": i.get("venue") if isinstance(i.get("venue"), str) else ", ".join(i.get("venue") or []),
                     "autores": "; ".join(a.get("text", "") for a in au[:12]), "oa_url": "",
                     "created_date": None, "fecha_pub": None, "dblp": i.get("key")})
print("registros por fuente", Counter(r["fuente"] for r in regs))

# ---------- Ventana de años en DBLP (no filtrable en la consulta) ----------
# Se registra el total devuelto y se aplica P1 después, como en las demás fuentes.

# ---------- Unificar ----------
padre = {}


def raiz(x):
    while padre.setdefault(x, x) != x:
        padre[x] = padre[padre[x]]
        x = padre[x]
    return x


def unir(a, b):
    ra, rb = raiz(a), raiz(b)
    if ra != rb:
        padre[rb] = ra


for i, r in enumerate(regs):
    n = f"r{i}"
    raiz(n)
    if r["doi"]:
        unir("doi:" + r["doi"], n)
    if r.get("arxiv"):
        unir("ax:" + r["arxiv"], n)
    t = ntit(r["titulo"])
    if len(t) >= 25:
        unir("t:" + t, n)
grupos = defaultdict(list)
for i, r in enumerate(regs):
    grupos[raiz(f"r{i}")].append(r)

PRIO = {"openalex": 0, "openalex_SL": 1, "s2": 2, "dblp": 3, "arxiv": 4}
obras = []
for g in grupos.values():
    g.sort(key=lambda r: (r["tipo"] == "preprint", PRIO[r["fuente"]]))
    base = dict(g[0])
    fuentes = sorted({r["fuente"] for r in g})
    base["fuentes"] = fuentes
    base["dois"] = sorted({r["doi"] for r in g if r["doi"]})
    base["arxiv"] = next((r["arxiv"] for r in g if r.get("arxiv")), "")
    for campo in ("resumen", "autores", "sede", "oa_url", "created_date", "fecha_pub", "idioma"):
        if not base.get(campo):
            base[campo] = next((r[campo] for r in g if r.get(campo)), base.get(campo))
    if not base["resumen"]:
        base["resumen_fuente"] = ""
    else:
        base["resumen_fuente"] = next(r["fuente"] for r in g if r.get("resumen"))
    base["ruta"] = "PRINCIPAL" if any(f != "openalex_SL" for f in fuentes) else "S-L"
    base["preprint"] = all(r["tipo"] == "preprint" for r in g)
    obras.append(base)
print("obras únicas", len(obras), Counter(o["ruta"] for o in obras))

# ---------- Completar metadatos de registros sin OpenAlex (por DOI) ----------
falta = sorted({d for o in obras for d in o["dois"] if d not in oa_rec})
OA_SEL = ("id,doi,title,publication_year,type,language,abstract_inverted_index,primary_location,"
          "authorships,open_access,created_date")
for i in range(0, len(falta), 50):
    ruta = os.path.join(meta_dir, f"oa_doi_{i // 50:03d}.json")
    if os.path.exists(ruta):
        r = json.load(open(ruta))
    else:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
            {"filter": "doi:" + "|".join(falta[i:i + 50]), "per-page": 50, "select": OA_SEL})
        cod, r = http_json(url, "openalex")
        if cod != 200:
            print("OpenAlex doi HTTP", cod)
            continue
        guardar(r, ruta)
    for w in r.get("results", []):
        oa_rec[ndoi(w.get("doi"))] = w
for o in obras:
    w = next((oa_rec[d] for d in o["dois"] if d in oa_rec), None)
    if not w:
        continue
    if o["tipo"] in (None, "") or o["fuente"] in ("dblp", "s2", "arxiv"):
        o["tipo_oa"] = w.get("type")
    if not o["resumen"]:
        o["resumen"] = abstract_oa(w.get("abstract_inverted_index"))
        o["resumen_fuente"] = "openalex" if o["resumen"] else ""
    o["idioma"] = o.get("idioma") or w.get("language")
    o["created_date"] = o.get("created_date") or w.get("created_date")
    o["oa_url"] = o.get("oa_url") or (w.get("open_access") or {}).get("oa_url") or ""
    if not o["anio"]:
        o["anio"] = w.get("publication_year")

# ---------- Deduplicación contra los 273 y contra la bola de nieve ----------
for o in obras:
    o["id"] = o["dois"][0] if o["dois"] else ("arXiv:" + o["arxiv"] if o["arxiv"] else
                                              ("dblp:" + o.get("dblp", "") if o.get("dblp") else "openalex:" + o.get("oa", "")))
    o["estado"] = ""
    hit = next((c_doi[d] for d in o["dois"] if d in c_doi), None)
    tn = ntit(o["titulo"])
    if not hit and len(tn) >= 20:
        best, bo = 0, None
        for t, c in c_tit:
            r = sim(tn, t) if abs(len(t) - len(tn)) < 40 else 0
            if r > best:
                best, bo = r, c
        if best >= 0.93 and (o["anio"] is None or bo["anio"] is None or abs(o["anio"] - bo["anio"]) <= 1):
            hit = bo
            o["dup_via"] = f"titulo {best:.3f}"
        elif best >= 0.85:
            o["revisar_dup"] = f'{bo["clave"]} {best:.3f}'
    if hit:
        o["estado"] = "dup_corpus"
        o["dup_clave"] = hit["clave"]
        o["dup_en41"] = hit["en41"]
        continue
    bh = next((b_doi[d] for d in o["dois"] if d in b_doi), None) or b_tit.get(tn)
    if bh:
        o["estado"] = "dup_bola"
        o["dup_bola_id"] = bh["id"]
        o["dup_bola_estado"] = bh["estado"]

# ---------- Prefiltro ----------
for o in obras:
    if o["estado"]:
        continue
    if not p1_anio(o["anio"]):
        o["estado"] = "P1"
        continue
    tipo = o.get("tipo_oa") or o["tipo"]
    if o["fuente"] == "s2" and not o.get("tipo_oa") and o["tipo"]:
        tt = o["tipo"].lower()
        t = "ok" if any(k in tt for k in ("journalarticle", "conference", "review", "book")) else "ok"
    else:
        t = p2_tipo(tipo)
    if o["preprint"] and not o["dois"]:
        t = "preprint"
    if t == "fuera":
        o["estado"] = "P2"
        continue
    if not p3_idioma(o.get("idioma")):
        o["estado"] = "P3"
        continue
    if t == "preprint":
        o["preprint_pendiente"] = True

# S2 y Crossref para resúmenes
vivos = [o for o in obras if not o["estado"] and not o["resumen"]]
ids = [("DOI:" + o["dois"][0]) if o["dois"] else ("ARXIV:" + o["arxiv"]) for o in vivos if o["dois"] or o["arxiv"]]
s2b = {}
for i in range(0, len(ids), 400):
    ruta = os.path.join(meta_dir, f"s2batch_{i // 400:03d}.json")
    if os.path.exists(ruta):
        r = json.load(open(ruta))
    else:
        url = ("https://api.semanticscholar.org/graph/v1/paper/batch?fields="
               "title,abstract,year,venue,publicationTypes,externalIds,openAccessPdf,authors")
        cod, res = http_json(url, "s2", data=json.dumps({"ids": ids[i:i + 400]}).encode(),
                             cabeceras={"Content-Type": "application/json"})
        if cod != 200:
            print("S2 batch HTTP", cod)
            continue
        r = {"ids": ids[i:i + 400], "res": res}
        guardar(r, ruta)
    for q, p in zip(r["ids"], r["res"]):
        if p:
            s2b[q] = p
for o in vivos:
    q = ("DOI:" + o["dois"][0]) if o["dois"] else ("ARXIV:" + o["arxiv"] if o["arxiv"] else None)
    p = s2b.get(q)
    if p and p.get("abstract"):
        o["resumen"] = p["abstract"]
        o["resumen_fuente"] = "s2"
    if p and not o.get("oa_url"):
        o["oa_url"] = (p.get("openAccessPdf") or {}).get("url") or ""
for o in vivos:
    if o["resumen"] or not o["dois"]:
        continue
    d = o["dois"][0]
    ruta = os.path.join(meta_dir, "cr_" + re.sub(r"[^a-z0-9]+", "_", d) + ".json")
    if os.path.exists(ruta):
        r = json.load(open(ruta))
    else:
        cod, r = http_json("https://api.crossref.org/works/" + urllib.parse.quote(d), "crossref")
        guardar(r if cod == 200 else {"_http": cod}, ruta)
    ab = (r.get("message") or {}).get("abstract")
    if ab:
        o["resumen"] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", ab)).strip()
        o["resumen_fuente"] = "crossref"

# P4 y P5 por ruta
for ruta_ in ("PRINCIPAL", "S-L"):
    vivos = [o for o in obras if not o["estado"] and o["ruta"] == ruta_]
    for o in vivos:
        ok, sin = p4_terminos(o["titulo"], o["resumen"])
        o["sin_resumen"] = sin
        if not ok:
            o["estado"] = "P4"
    vivos = [o for o in vivos if not o["estado"]]
    if len(vivos) > 400:
        print("P5 aplicado en", ruta_, len(vivos))
        for o in vivos:
            if not o["sin_resumen"] and not p5_estricto(o["titulo"], o["resumen"]):
                o["estado"] = "P5"

# Preprints que llegan al final: buscar versión publicada en Crossref por título
for o in obras:
    if o["estado"] or not o.get("preprint_pendiente"):
        continue
    ruta = os.path.join(meta_dir, "crt_" + ntit(o["titulo"])[:80] + ".json")
    if os.path.exists(ruta):
        r = json.load(open(ruta))
    else:
        url = ("https://api.crossref.org/works?rows=5&select=DOI,title,type,issued,container-title&query.bibliographic="
               + urllib.parse.quote(o["titulo"]))
        cod, r = http_json(url, "crossref")
        guardar(r if cod == 200 else {"_http": cod}, ruta)
    pub = None
    for it in (r.get("message") or {}).get("items", []):
        if it.get("type") in ("journal-article", "proceedings-article", "book-chapter") and \
                sim(ntit((it.get("title") or [""])[0]), ntit(o["titulo"])) >= 0.93:
            pub = it
            break
    if pub:
        d = ndoi(pub["DOI"])
        o["version_publicada"] = d
        if d in c_doi:
            o["estado"] = "dup_corpus"
            o["dup_clave"] = c_doi[d]["clave"]
            o["dup_en41"] = c_doi[d]["en41"]
        elif d in b_doi:
            o["estado"] = "dup_bola"
            o["dup_bola_id"] = b_doi[d]["id"]
            o["dup_bola_estado"] = b_doi[d]["estado"]
        else:
            o["dois"] = [d] + o["dois"]
            o["id"] = d
    else:
        o["estado"] = "P2_preprint"
for o in obras:
    if not o["estado"]:
        o["estado"] = "a_cribado"
    fecha = (o.get("created_date") or o.get("fecha_pub") or "")[:10]
    o["actualizacion"] = bool(fecha and fecha > "2026-10-18")

obras.sort(key=lambda o: o["id"])
guardar(obras, os.path.join(dsup, "candidatos.json"))
cont = {"fecha": "2026-11-14",
        "devueltos_por_fuente": {"openalex_PVL": len(pvl["results"]), "openalex_PVL_count": pvl["meta_paginas"][0]["count"] if pvl["meta_paginas"] else None,
                                 "openalex_PV": len(pv["results"]), "openalex_PV_count": pv["meta_paginas"][0]["count"] if pv["meta_paginas"] else None,
                                 "s2_PVL": len(s2["results"]),
                                 "arxiv_PVL": sum(1 for r in regs if r["fuente"] == "arxiv"),
                                 "dblp_unicos": len(dblp_vistos)},
        "obras_unicas": len(obras),
        "por_ruta_y_estado": {f"{r}|{e}": n for (r, e), n in Counter((o["ruta"], o["estado"]) for o in obras).items()},
        "a_cribado_por_fuente": dict(Counter("+".join(o["fuentes"]) for o in obras if o["estado"] == "a_cribado")),
        "actualizacion_a_cribado": sum(1 for o in obras if o["estado"] == "a_cribado" and o["actualizacion"]),
        "actualizacion_total_no_dup": sum(1 for o in obras if o["actualizacion"] and o["estado"] not in ("dup_corpus",)),
        "dup_corpus_en41": sum(1 for o in obras if o["estado"] == "dup_corpus" and o.get("dup_en41")),
        "revisar_dup": [(o["id"], o["revisar_dup"]) for o in obras if o.get("revisar_dup") and o["estado"] == "a_cribado"]}
guardar(cont, os.path.join(dsup, "conteos.json"))
print(json.dumps(cont, ensure_ascii=False, indent=1))
