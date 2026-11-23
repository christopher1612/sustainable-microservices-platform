"""Bola de nieve, nivel 1: unifica enlaces, deduplica, completa metadatos y aplica el prefiltro.

Fecha de ejecución: 2026-11-14. Solo biblioteca estándar.
Uso:
  python3 bn02_candidatos.py <dir_datos> <inc41.json>
Entradas: <dir_datos>/crudo/... (bn01) y <dir_datos>/corpus273_referencia.json (bn00).
Peticiones nuevas (se guardan en <dir_datos>/crudo/meta/):
  - OpenAlex por lotes de 50 (filter openalex_id:/doi:) para resolver y completar metadatos.
  - Semantic Scholar /paper/batch (lotes de 400) para resúmenes y acceso abierto.
  - Crossref /works/<doi> para el resumen depositado, solo si faltan los anteriores.
Salidas en <dir_datos>:
  enlaces.json         una fila por enlace (semilla, sentido, fuente, identificadores)
  candidatos.json      una fila por obra única, con procedencias, metadatos y decisión del prefiltro
  conteos.json         cifras de la contabilidad
Umbrales: título normalizado, razón >= 0,93 y año ±1 = duplicado; 0,85-0,93 = revisar.
Regla de volumen P5 si quedan > 400 tras P4.
"""
import json
import os
import re
import sys
import urllib.parse
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (abstract_oa, guardar, http_json, ndoi, ntit, p1_anio, p2_tipo, p3_idioma,  # noqa: E402
                   p4_terminos, p5_estricto, sim)

dir_datos, inc_path = sys.argv[1:3]
crudo = os.path.join(dir_datos, "crudo")
meta_dir = os.path.join(crudo, "meta")
os.makedirs(meta_dir, exist_ok=True)
inc = json.load(open(inc_path))
seed_dois = {ndoi(v["doi"]) for v in inc.values()}
corpus = json.load(open(os.path.join(dir_datos, "corpus273_referencia.json")))
c_doi = {o["doi"]: o for o in corpus if o["doi"]}
c_tit = [(o["tnorm"], o) for o in corpus if o["tnorm"]]


def cargar(f):
    return json.load(open(f)) if os.path.exists(f) else None


# ---------- 1. Enlaces ----------
enlaces = []
oa_meta = {}  # W -> registro OpenAlex
s2_meta = {}  # paperId -> registro S2 (parcial)


def oc_ids(s):
    d = re.search(r"doi:(\S+)", s or "")
    w = re.search(r"openalex:(W\d+)", s or "")
    return (ndoi(d.group(1)) if d else ""), (w.group(1) if w else "")


for clave, v in sorted(inc.items()):
    # OpenAlex
    a = cargar(f"{crudo}/openalex/{clave}_atras.json") or {}
    for w in a.get("referenced_works", []) or []:
        enlaces.append({"semilla": clave, "sentido": "atras", "fuente": "openalex", "oa": w.split("/")[-1]})
    b = cargar(f"{crudo}/openalex/{clave}_adelante.json") or {}
    for r in b.get("results", []):
        wid = r["id"].split("/")[-1]
        oa_meta[wid] = r
        enlaces.append({"semilla": clave, "sentido": "adelante", "fuente": "openalex", "oa": wid,
                        "doi": ndoi(r.get("doi"))})
    # Crossref
    c = cargar(f"{crudo}/crossref/{clave}_atras.json") or {}
    for r in (c.get("message") or {}).get("reference", []) or []:
        e = {"semilla": clave, "sentido": "atras", "fuente": "crossref"}
        if r.get("DOI"):
            e["doi"] = ndoi(r["DOI"])
        else:
            e["texto"] = r.get("unstructured") or " ".join(
                str(r.get(k, "")) for k in ("author", "article-title", "volume-title", "journal-title", "year"))
            e["anio_txt"] = r.get("year")
        enlaces.append(e)
    # Semantic Scholar
    for sentido, campo in (("atras", "citedPaper"), ("adelante", "citingPaper")):
        s = cargar(f"{crudo}/s2/{clave}_{sentido}.json") or {}
        for r in s.get("data") or []:
            p = r.get(campo) or {}
            if not p.get("paperId") and not p.get("title"):
                continue
            ext = p.get("externalIds") or {}
            e = {"semilla": clave, "sentido": sentido, "fuente": "s2", "s2": p.get("paperId"),
                 "doi": ndoi(ext.get("DOI"))}
            if ext.get("ArXiv"):
                e["arxiv"] = ext["ArXiv"]
            if p.get("paperId"):
                s2_meta.setdefault(p["paperId"], p)
            enlaces.append(e)
    # OpenCitations
    for sentido, campo in (("atras", "cited"), ("adelante", "citing")):
        o = cargar(f"{crudo}/opencitations/{clave}_{sentido}.json") or []
        for r in o:
            d, w = oc_ids(r.get(campo))
            enlaces.append({"semilla": clave, "sentido": sentido, "fuente": "opencitations", "doi": d, "oa": w})

print("enlaces", len(enlaces), Counter((e["fuente"], e["sentido"]) for e in enlaces))

# ---------- 2. Resolver W de OpenAlex a metadatos ----------
OA_SEL = ("id,doi,title,publication_year,type,language,abstract_inverted_index,primary_location,"
          "authorships,open_access,created_date,ids")


def oa_lote(filtro, valores, etiqueta):
    """Consulta OpenAlex por lotes; guarda cada respuesta en meta/."""
    out = []
    for i in range(0, len(valores), 50):
        ruta = os.path.join(meta_dir, f"oa_{etiqueta}_{i // 50:03d}.json")
        if os.path.exists(ruta):
            r = json.load(open(ruta))
        else:
            url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
                {"filter": filtro + ":" + "|".join(valores[i:i + 50]), "per-page": 50, "select": OA_SEL})
            cod, r = http_json(url, "openalex")
            if cod != 200:
                print("  OpenAlex", etiqueta, i, "HTTP", cod, str(r)[:200])
                continue
            guardar(r, ruta)
        out += r.get("results", [])
    return out


ws = sorted({e["oa"] for e in enlaces if e.get("oa")} - set(oa_meta))
for r in oa_lote("openalex_id", ws, "w"):
    oa_meta[r["id"].split("/")[-1]] = r
# DOI conocidos sin registro OpenAlex
doi_oa = {ndoi(r.get("doi")): w for w, r in oa_meta.items() if r.get("doi")}
dois = sorted({e["doi"] for e in enlaces if e.get("doi")} - set(doi_oa) - seed_dois)
for r in oa_lote("doi", dois, "doi"):
    w = r["id"].split("/")[-1]
    oa_meta[w] = r
    doi_oa[ndoi(r.get("doi"))] = w
print("OpenAlex resueltos", len(oa_meta))

# ---------- 3. Unificar identidades (union-find) ----------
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


for w, r in oa_meta.items():
    if r.get("doi"):
        unir("doi:" + ndoi(r["doi"]), "oa:" + w)
    else:
        raiz("oa:" + w)
for e in enlaces:
    ids = []
    if e.get("doi"):
        ids.append("doi:" + e["doi"])
    if e.get("oa"):
        ids.append("oa:" + e["oa"])
    if e.get("s2"):
        ids.append("s2:" + e["s2"])
    if not ids and e.get("texto"):
        ids.append("txt:" + ntit(e["texto"])[:120])
    for x in ids[1:]:
        unir(ids[0], x)
    if ids:
        e["nodo"] = ids[0]
        raiz(ids[0])

grupos = defaultdict(set)
for x in list(padre):
    grupos[raiz(x)].add(x)

# ---------- 4. Construir obras ----------
obras = {}
for r_, ids in grupos.items():
    doi = sorted(i[4:] for i in ids if i.startswith("doi:"))
    oa = sorted(i[3:] for i in ids if i.startswith("oa:"))
    s2 = sorted(i[3:] for i in ids if i.startswith("s2:"))
    txt = sorted(i[4:] for i in ids if i.startswith("txt:"))
    ob = {"dois": doi, "oa": oa, "s2": s2, "txt": txt, "proc": []}
    m = next((oa_meta[w] for w in oa if w in oa_meta), None)
    if m:
        ob["titulo"] = m.get("title") or ""
        ob["anio"] = m.get("publication_year")
        ob["tipo"] = m.get("type")
        ob["idioma"] = m.get("language")
        ob["resumen"] = abstract_oa(m.get("abstract_inverted_index"))
        ob["resumen_fuente"] = "openalex" if ob["resumen"] else ""
        src = (m.get("primary_location") or {}).get("source") or {}
        ob["sede"] = src.get("display_name") or ""
        ob["autores"] = "; ".join(a["author"]["display_name"] for a in (m.get("authorships") or [])[:12])
        ob["oa_url"] = (m.get("open_access") or {}).get("oa_url") or ""
        ob["created_date"] = m.get("created_date")
        ob["meta_fuente"] = "openalex"
    else:
        p = next((s2_meta[s] for s in s2 if s in s2_meta), None)
        if p:
            ob.update({"titulo": p.get("title") or "", "anio": p.get("year"),
                       "tipo": ",".join(p.get("publicationTypes") or []) or None, "idioma": None,
                       "resumen": "", "resumen_fuente": "", "sede": p.get("venue") or "", "autores": "",
                       "oa_url": "", "meta_fuente": "s2"})
        else:
            ob.update({"titulo": "", "anio": None, "tipo": None, "idioma": None, "resumen": "",
                       "resumen_fuente": "", "sede": "", "autores": "", "oa_url": "", "meta_fuente": ""})
    obras[r_] = ob

for e in enlaces:
    if e.get("nodo"):
        ob = obras[raiz(e["nodo"])]
        ob["proc"].append(f'{e["semilla"]}:{e["sentido"]}:{e["fuente"]}')
        if e.get("texto") and not ob["titulo"]:
            ob["texto_ref"] = e["texto"]
            try:
                ob["anio"] = int(str(e.get("anio_txt"))[:4])
            except Exception:
                pass

# quitar semillas
semillas_nodo = {raiz("doi:" + d) for d in seed_dois if "doi:" + d in padre}
for s in semillas_nodo:
    obras.pop(s, None)
print("obras únicas (sin semillas)", len(obras))

# ---------- 5. Deduplicar contra los 273 ----------
for k, ob in obras.items():
    ob["id"] = ob["dois"][0] if ob["dois"] else (("openalex:" + ob["oa"][0]) if ob["oa"] else
                                                  (("s2:" + ob["s2"][0]) if ob["s2"] else "txt:" + ob["txt"][0][:60]))
    ob["proc"] = sorted(set(ob["proc"]))
    hit = next((c_doi[d] for d in ob["dois"] if d in c_doi), None)
    ob["estado"] = ""
    if hit:
        ob["estado"] = "dup_corpus"
        ob["dup_clave"] = hit["clave"]
        ob["dup_via"] = "doi"
        continue
    tn = ntit(ob["titulo"] or "")
    if len(tn) >= 20:
        best, bo = 0, None
        for t, o in c_tit:
            r = sim(tn, t) if abs(len(t) - len(tn)) < 40 else 0
            if r > best:
                best, bo = r, o
        if best >= 0.93 and (ob["anio"] is None or bo["anio"] is None or abs(ob["anio"] - bo["anio"]) <= 1):
            ob["estado"] = "dup_corpus"
            ob["dup_clave"] = bo["clave"]
            ob["dup_via"] = f"titulo {best:.3f}"
        elif best >= 0.85:
            ob["revisar_dup"] = f'{bo["clave"]} {best:.3f}'

# ---------- 6. Prefiltro P1-P3 ----------
for ob in obras.values():
    if ob["estado"]:
        continue
    if not ob["titulo"] and ob.get("texto_ref"):
        # Referencia de Crossref sin DOI ni resolución: prefiltro léxico sobre la cadena (P4 de título)
        ok, _ = p4_terminos(ob["texto_ref"], "")
        if not p1_anio(ob["anio"]):
            ob["estado"] = "P1"
        elif not ok:
            ob["estado"] = "P4"
        else:
            ob["estado"] = "texto_sin_resolver"
        continue
    if not p1_anio(ob["anio"]):
        ob["estado"] = "P1"
        continue
    t = p2_tipo((ob["tipo"] or "").split(",")[0] if ob["meta_fuente"] == "openalex" else None)
    if ob["meta_fuente"] == "s2" and ob["tipo"]:
        tt = ob["tipo"].lower()
        if "journalarticle" in tt or "conference" in tt or "review" in tt or "book" in tt:
            t = "ok"
        elif "dataset" in tt or "news" in tt or "editorial" in tt or "lettersandcomments" in tt:
            t = "fuera"
    if t == "fuera":
        ob["estado"] = "P2"
        continue
    if t == "preprint":
        ob["preprint"] = True
    if not p3_idioma(ob["idioma"]):
        ob["estado"] = "P3"
        continue

# ---------- 7. Completar resúmenes y acceso abierto (S2 batch, Crossref) ----------
vivos = [ob for ob in obras.values() if not ob["estado"]]
ids_s2 = []
for ob in vivos:
    if ob["dois"]:
        ids_s2.append("DOI:" + ob["dois"][0])
    elif ob["s2"]:
        ids_s2.append(ob["s2"][0])
s2b = {}
for i in range(0, len(ids_s2), 400):
    ruta = os.path.join(meta_dir, f"s2batch_{i // 400:03d}.json")
    if os.path.exists(ruta):
        r = json.load(open(ruta))
    else:
        url = ("https://api.semanticscholar.org/graph/v1/paper/batch?fields="
               "title,abstract,year,venue,publicationTypes,externalIds,openAccessPdf,journal,authors")
        cod, r = http_json(url, "s2", data=json.dumps({"ids": ids_s2[i:i + 400]}).encode(),
                           cabeceras={"Content-Type": "application/json"})
        if cod != 200:
            print("  S2 batch HTTP", cod, str(r)[:200])
            continue
        guardar({"ids": ids_s2[i:i + 400], "res": r}, ruta)
        r = {"ids": ids_s2[i:i + 400], "res": r}
    for q, p in zip(r["ids"], r["res"]):
        if p:
            s2b[q] = p
for ob in vivos:
    q = ("DOI:" + ob["dois"][0]) if ob["dois"] else (ob["s2"][0] if ob["s2"] else None)
    p = s2b.get(q)
    if not p:
        continue
    if not ob["resumen"] and p.get("abstract"):
        ob["resumen"] = p["abstract"]
        ob["resumen_fuente"] = "s2"
    if not ob["titulo"]:
        ob["titulo"] = p.get("title") or ""
    if not ob["autores"]:
        ob["autores"] = "; ".join(a.get("name", "") for a in (p.get("authors") or [])[:12])
    if not ob["sede"]:
        ob["sede"] = p.get("venue") or ""
    if not ob["dois"] and (p.get("externalIds") or {}).get("DOI"):
        ob["dois"] = [ndoi(p["externalIds"]["DOI"])]
    pdf = (p.get("openAccessPdf") or {}).get("url")
    if pdf:
        ob["s2_pdf"] = pdf
    if (p.get("externalIds") or {}).get("ArXiv"):
        ob["arxiv"] = p["externalIds"]["ArXiv"]
# Crossref para lo que siga sin resumen y tenga DOI
for ob in vivos:
    if ob["resumen"] or not ob["dois"]:
        continue
    d = ob["dois"][0]
    ruta = os.path.join(meta_dir, "cr_" + re.sub(r"[^a-z0-9]+", "_", d) + ".json")
    if os.path.exists(ruta):
        r = json.load(open(ruta))
    else:
        cod, r = http_json("https://api.crossref.org/works/" + urllib.parse.quote(d), "crossref")
        if cod != 200:
            r = {"_http": cod}
        guardar(r, ruta)
    ab = (r.get("message") or {}).get("abstract")
    if ab:
        ob["resumen"] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", ab)).strip()
        ob["resumen_fuente"] = "crossref"

# ---------- 8. P4 y P5 ----------
for ob in vivos:
    ok, sin = p4_terminos(ob["titulo"], ob["resumen"])
    ob["sin_resumen"] = sin
    if not ok:
        ob["estado"] = "P4"
vivos = [ob for ob in vivos if not ob["estado"]]
n_p4 = len(vivos)
aplica_p5 = n_p4 > 400
if aplica_p5:
    for ob in vivos:
        if not ob["sin_resumen"] and not p5_estricto(ob["titulo"], ob["resumen"]):
            ob["estado"] = "P5"
for ob in obras.values():
    if not ob["estado"]:
        ob["estado"] = "preprint_sin_version" if ob.get("preprint") else "a_cribado"

# ---------- 9. Salidas ----------
cand = sorted(obras.values(), key=lambda o: o["id"])
for ob in cand:
    sem = sorted({p.split(":")[0] for p in ob["proc"]})
    ob["semillas"] = sem
    ob["sentidos"] = sorted({p.split(":")[1] for p in ob["proc"]})
    ob["fuentes"] = sorted({p.split(":")[2] for p in ob["proc"]})
guardar(enlaces, os.path.join(dir_datos, "enlaces.json"))
guardar(cand, os.path.join(dir_datos, "candidatos.json"))
cont = {
    "fecha": "2026-11-14",
    "semillas": len(inc),
    "enlaces_por_fuente_y_sentido": {f"{a}|{b}": n for (a, b), n in
                                     Counter((e["fuente"], e["sentido"]) for e in enlaces).items()},
    "obras_unicas_sin_semillas": len(cand),
    "obras_por_sentido": dict(Counter("+".join(o["sentidos"]) for o in cand)),
    "estado": dict(Counter(o["estado"] for o in cand)),
    "p5_aplicado": aplica_p5,
    "tras_P4": n_p4,
    "a_cribado_sin_resumen": sum(1 for o in cand if o["estado"] == "a_cribado" and o.get("sin_resumen")),
    "revisar_dup": [(o["id"], o["revisar_dup"]) for o in cand if o.get("revisar_dup") and o["estado"] != "dup_corpus"],
    "dup_corpus_en41": sum(1 for o in cand if o["estado"] == "dup_corpus" and any(
        c["clave"] == o["dup_clave"] and c["en41"] for c in corpus)),
}
guardar(cont, os.path.join(dir_datos, "conteos.json"))
print(json.dumps(cont, ensure_ascii=False, indent=1))
