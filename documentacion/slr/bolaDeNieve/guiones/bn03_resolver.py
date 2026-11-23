"""Bola de nieve, nivel 1: resuelve referencias sin DOI y preprints que superaron el prefiltro.

Fecha de ejecución: 2026-11-14. Solo biblioteca estándar.
Uso: python3 bn03_resolver.py <dir_datos>
Modifica <dir_datos>/candidatos.json en su lugar (conserva una copia previa en
<dir_datos>/candidatos_bn02.json la primera vez) y actualiza conteos.json.

1. Referencias de Crossref sin DOI ('texto_sin_resolver'):
   a. Si la cadena es una página web, informe, documento técnico o libro (URL, «Accessed»,
      «[Online]», «Technical Report», «blog», editorial de libros), sale por P2.
   b. Si no, se consulta Crossref (query.bibliographic, 3 resultados) y se acepta el primero
      cuyo título normalizado (>= 20 caracteres) esté contenido en la cadena normalizada.
      La obra resuelta se deduplica contra los 273 y contra los demás candidatos y pasa por
      P1-P4 con los metadatos de OpenAlex (o de Crossref si OpenAlex no la tiene).
   c. Sin resolución: se queda en el cribado manual con la cadena como único texto.
2. Preprints que superaron P4 ('preprint_sin_version'): Crossref por título; si hay una
   versión de revista, conferencia o capítulo con título de razón >= 0,93, se sustituye.
   Excepción documentada: arXiv:2602.12079 se publicó con otro título (ESEM 2026,
   doi:10.4230/LIPIcs.ESEM.2026.30, verificado en el informe 05 §9.2, ref. 34).
"""
import json
import os
import re
import shutil
import sys
import urllib.parse
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (abstract_oa, guardar, http_json, ndoi, ntit, p1_anio, p2_tipo, p3_idioma,  # noqa: E402
                   p4_terminos, sim)

dd = sys.argv[1]
meta = os.path.join(dd, "crudo", "meta")
cp = os.path.join(dd, "candidatos.json")
if not os.path.exists(os.path.join(dd, "candidatos_bn02.json")):
    shutil.copy(cp, os.path.join(dd, "candidatos_bn02.json"))
cand = json.load(open(os.path.join(dd, "candidatos_bn02.json")))
corpus = json.load(open(os.path.join(dd, "corpus273_referencia.json")))
c_doi = {o["doi"]: o for o in corpus if o["doi"]}
c_tit = {o["tnorm"]: o for o in corpus if o["tnorm"]}
por_doi = {d: o for o in cand for d in o["dois"]}
OA_SEL = ("id,doi,title,publication_year,type,language,abstract_inverted_index,primary_location,"
          "authorships,open_access,created_date")
RE_NO_ACAD = re.compile(r"https?://|accessed|\[online\]|technical report|working paper|blog|"
                        r"o'reilly|addison|manning|apress|packt|report\s+2\d{3}|white ?paper|"
                        r"research paper, forthcoming|chronicle|medium\.com", re.I)


def cr_buscar(q, etiqueta):
    ruta = os.path.join(meta, "crq_" + etiqueta[:90] + ".json")
    if os.path.exists(ruta):
        return json.load(open(ruta))
    url = ("https://api.crossref.org/works?rows=3&select=DOI,title,type,issued,container-title,abstract"
           "&query.bibliographic=" + urllib.parse.quote(q[:300]))
    cod, r = http_json(url, "crossref")
    if cod != 200:
        return {"_http": cod}  # no se guarda un fallo: se reintenta en la siguiente ejecución
    guardar(r, ruta)
    return r


def oa_doi(d):
    ruta = os.path.join(meta, "oa1_" + re.sub(r"[^a-z0-9]+", "_", d) + ".json")
    if os.path.exists(ruta):
        return json.load(open(ruta))
    url = "https://api.openalex.org/works/doi:" + d + "?select=" + OA_SEL
    cod, r = http_json(url, "openalex")
    r = r if cod == 200 else {"_http": cod}
    guardar(r, ruta)
    return r


def aplicar_meta(o, d, item_cr):
    w = oa_doi(d)
    if w.get("id"):
        src = (w.get("primary_location") or {}).get("source") or {}
        o.update({"titulo": w.get("title") or "", "anio": w.get("publication_year"), "tipo": w.get("type"),
                  "idioma": w.get("language"), "resumen": abstract_oa(w.get("abstract_inverted_index")),
                  "sede": src.get("display_name") or "",
                  "autores": "; ".join(a["author"]["display_name"] for a in (w.get("authorships") or [])[:12]),
                  "oa_url": (w.get("open_access") or {}).get("oa_url") or "", "meta_fuente": "openalex",
                  "oa": [w["id"].split("/")[-1]]})
        o["resumen_fuente"] = "openalex" if o["resumen"] else ""
    else:
        y = ((item_cr.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        o.update({"titulo": (item_cr.get("title") or [""])[0], "anio": y, "tipo": item_cr.get("type"),
                  "idioma": item_cr.get("language"), "sede": (item_cr.get("container-title") or [""])[0],
                  "meta_fuente": "crossref"})
        ab = item_cr.get("abstract") or ""
        o["resumen"] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", ab)).strip()
        o["resumen_fuente"] = "crossref" if o["resumen"] else ""
    if not o["resumen"]:
        r = cr_buscar(o["titulo"], "abs_" + ntit(o["titulo"]))
        for it in (r.get("message") or {}).get("items", []):
            if ndoi(it.get("DOI")) == d and it.get("abstract"):
                o["resumen"] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", it["abstract"])).strip()
                o["resumen_fuente"] = "crossref"


def prefiltrar(o):
    if not p1_anio(o.get("anio")):
        return "P1"
    t = p2_tipo(o.get("tipo"))
    if t == "fuera":
        return "P2"
    if t == "preprint":
        return "preprint_sin_version"
    if not p3_idioma(o.get("idioma")):
        return "P3"
    ok, sin = p4_terminos(o.get("titulo"), o.get("resumen"))
    o["sin_resumen"] = sin
    return "a_cribado" if ok else "P4"


log = Counter()
# Registros con DOI de un servidor de preprints que OpenAlex no tipifica como preprint.
PREFIJOS_PREPRINT = ("10.48550/", "10.21203/", "10.2139/", "10.20944/", "10.36227/", "10.31219/", "10.22541/")
for o in cand:
    if o["estado"] == "a_cribado" and o["dois"] and all(d.startswith(PREFIJOS_PREPRINT) for d in o["dois"]):
        o["estado"] = "preprint_sin_version"
        o["nota_prefiltro"] = "DOI de servidor de preprints"
        log["doi_preprint_reclasificado"] += 1


def ya_esta(d, o):
    otro = por_doi.get(d)
    if otro is not None and otro is not o and otro["estado"] not in ("dup_interno",):
        otro["proc"] = sorted(set(otro["proc"]) | set(o["proc"]))
        o["estado"] = "dup_interno"
        o["dup_de"] = otro["id"]
        return True
    return False


for o in cand:
    if o["estado"] == "texto_sin_resolver":
        txt = o.get("texto_ref", "")
        if RE_NO_ACAD.search(txt):
            o["estado"] = "P2"
            o["nota_prefiltro"] = "referencia a página web, informe, documento técnico o libro"
            log["texto_P2"] += 1
            continue
        r = cr_buscar(txt, ntit(txt))
        nt = ntit(txt)
        hit = None
        for it in (r.get("message") or {}).get("items", []):
            t = ntit((it.get("title") or [""])[0])
            if len(t) >= 20 and t in nt:
                hit = it
                break
        if not hit:
            log["texto_sin_resolver"] += 1
            o["sin_resumen"] = True
            o["estado"] = "a_cribado"
            o["titulo"] = txt
            o["nota_prefiltro"] = "referencia sin DOI no resuelta; se criba con la cadena de la referencia"
            continue
        d = ndoi(hit["DOI"])
        o["resuelto_a"] = d
        if d in c_doi or ntit((hit.get("title") or [""])[0]) in c_tit:
            k = (c_doi.get(d) or c_tit.get(ntit((hit.get("title") or [""])[0])))["clave"]
            o["estado"] = "dup_corpus"
            o["dup_clave"] = k
            o["dup_via"] = "referencia resuelta por Crossref"
            log["texto_dup_corpus"] += 1
            continue
        if d in por_doi and por_doi[d] is not o:
            otro = por_doi[d]
            otro["proc"] = sorted(set(otro["proc"]) | set(o["proc"]))
            o["estado"] = "dup_interno"
            o["dup_de"] = otro["id"]
            log["texto_dup_interno"] += 1
            continue
        o["dois"] = [d]
        o["id"] = d
        aplicar_meta(o, d, hit)
        o["estado"] = prefiltrar(o)
        log["texto_resuelto_" + o["estado"]] += 1
    elif o["estado"] == "preprint_sin_version":
        if o["id"] == "10.48550/arxiv.2602.12079":
            d = "10.4230/lipics.esem.2026.30"
            o["version_publicada"] = d
            o["nota_prefiltro"] = "versión arbitrada con otro título (ESEM 2026), verificada en el informe 05"
            if ya_esta(d, o):
                log["preprint_dup_interno"] += 1
                continue
            o["dois"] = [d] + o["dois"]
            o["id"] = d
            aplicar_meta(o, d, {})
            o["estado"] = prefiltrar(o)
            log["preprint_" + o["estado"]] += 1
            continue
        r = cr_buscar(o["titulo"], "pp_" + ntit(o["titulo"]))
        pub = None
        for it in (r.get("message") or {}).get("items", []):
            if it.get("type") in ("journal-article", "proceedings-article", "book-chapter") and \
                    sim(ntit((it.get("title") or [""])[0]), ntit(o["titulo"])) >= 0.93:
                pub = it
                break
        if not pub:
            o["estado"] = "P2_preprint"
            log["preprint_P2"] += 1
            continue
        d = ndoi(pub["DOI"])
        o["version_publicada"] = d
        if d in c_doi:
            o["estado"] = "dup_corpus"
            o["dup_clave"] = c_doi[d]["clave"]
            log["preprint_dup_corpus"] += 1
            continue
        if ya_esta(d, o):
            log["preprint_dup_interno"] += 1
            continue
        o["dois"] = [d] + o["dois"]
        o["id"] = d
        aplicar_meta(o, d, pub)
        o["estado"] = prefiltrar(o)
        log["preprint_" + o["estado"]] += 1
    elif o["estado"] == "a_cribado" and not o["sentidos"]:
        o["nota_prefiltro"] = "sin procedencia registrada en los enlaces; revisar"

# Duplicado señalado para revisión manual (razón 0,928 con WYX84M93): arXiv:2601.16635 es un
# artefacto de replicación («Artifact for ...»), no un estudio; queda en P2_preprint por su tipo.
guardar(cand, cp)
cnt = Counter(o["estado"] for o in cand)
co = json.load(open(os.path.join(dd, "conteos.json")))
co["estado_tras_bn03"] = dict(cnt)
co["bn03"] = dict(log)
co["a_cribado_sin_resumen_tras_bn03"] = sum(1 for o in cand if o["estado"] == "a_cribado" and o.get("sin_resumen"))
guardar(co, os.path.join(dd, "conteos.json"))
print(dict(log))
print(dict(cnt), co["a_cribado_sin_resumen_tras_bn03"])
