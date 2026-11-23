"""Bola de nieve, nivel 1: recolecta referencias y citas de las 41 semillas.

Fecha de ejecución: 2026-11-14. Solo biblioteca estándar.
Uso:
  python3 bn01_recolectar.py <inc41.json> <dir_extraccion> <dir_datos>
Parámetros fijos: fuentes OpenAlex, Crossref, Semantic Scholar y OpenCitations v2;
cliente anónimo 'generic-research-client/1.0'; pausas en comun.PAUSA.
Salida: <dir_datos>/crudo/<fuente>/<clave>_<atras|adelante>.json, sin modificar, y
<dir_datos>/crudo/registro_peticiones.json (URL, código HTTP, fecha).
No sobrescribe un archivo ya descargado (permite reanudar).
"""
import datetime
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import http, guardar  # noqa: E402

inc_path, dir_ext, dir_datos = sys.argv[1:4]
inc = json.load(open(inc_path))
fichas = {f[:-3] for f in os.listdir(dir_ext) if re.fullmatch(r"[A-Z0-9]{8}\.md", f)}
faltan = set(inc) - fichas
sobran = fichas - set(inc)
print("semillas", len(inc), "fichas", len(fichas), "en inc41 sin ficha", sorted(faltan), "fichas fuera de inc41", sorted(sobran))
assert len(inc) == 41 and not faltan and not sobran

crudo = os.path.join(dir_datos, "crudo")
reg_path = os.path.join(crudo, "registro_peticiones.json")
registro = json.load(open(reg_path)) if os.path.exists(reg_path) else []


def bajar(fuente, clave, sentido, url, **kw):
    d = os.path.join(crudo, fuente)
    os.makedirs(d, exist_ok=True)
    ruta = os.path.join(d, f"{clave}_{sentido}.json")
    if os.path.exists(ruta):
        return json.load(open(ruta))
    cod, txt = http(url, fuente, **kw)
    registro.append({"fuente": fuente, "clave": clave, "sentido": sentido, "url": url, "http": cod,
                     "fecha": datetime.datetime.now().isoformat(timespec="seconds")})
    try:
        obj = json.loads(txt)
    except Exception:
        obj = {"_http": cod, "_texto": txt[:3000]}
    if cod == 200:
        guardar(obj, ruta)
    else:
        print("  ", fuente, clave, sentido, "HTTP", cod)
    return obj


OA_SEL = "id,doi,title,display_name,publication_year,type,language,abstract_inverted_index,primary_location,authorships,open_access,created_date"
for clave, v in sorted(inc.items()):
    doi = v["doi"]
    print(clave, doi, flush=True)
    # OpenAlex: obra (referencias) y citantes
    w = bajar("openalex", clave, "atras", "https://api.openalex.org/works/doi:" + doi +
              "?select=id,doi,title,publication_year,referenced_works,cited_by_count")
    wid = (w.get("id") or "").split("/")[-1]
    if wid:
        d = os.path.join(crudo, "openalex")
        ruta = os.path.join(d, f"{clave}_adelante.json")
        if not os.path.exists(ruta):
            res, cursor, paginas = [], "*", []
            while cursor:
                url = ("https://api.openalex.org/works?" + urllib.parse.urlencode(
                    {"filter": "cites:" + wid, "per-page": 200, "cursor": cursor, "select": OA_SEL}))
                cod, txt = http(url, "openalex")
                registro.append({"fuente": "openalex", "clave": clave, "sentido": "adelante", "url": url,
                                 "http": cod, "fecha": datetime.datetime.now().isoformat(timespec="seconds")})
                if cod != 200:
                    print("   openalex adelante HTTP", cod)
                    res = None
                    break
                r = json.loads(txt)
                paginas.append(r.get("meta"))
                res += r.get("results", [])
                cursor = r.get("meta", {}).get("next_cursor")
                if not r.get("results"):
                    break
            if res is not None:
                guardar({"meta_paginas": paginas, "results": res}, ruta)
    # Crossref: referencias depositadas
    bajar("crossref", clave, "atras", "https://api.crossref.org/works/" + urllib.parse.quote(doi))
    # Semantic Scholar
    campos = "externalIds,title,year,venue,publicationTypes"
    bajar("s2", clave, "atras", f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}/references?fields={campos}&limit=1000")
    bajar("s2", clave, "adelante", f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}/citations?fields={campos}&limit=1000")
    # OpenCitations
    bajar("opencitations", clave, "atras", "https://api.opencitations.net/index/v2/references/doi:" + doi)
    bajar("opencitations", clave, "adelante", "https://api.opencitations.net/index/v2/citations/doi:" + doi)
    guardar(registro, reg_path)
guardar(registro, reg_path)
print("fin")
