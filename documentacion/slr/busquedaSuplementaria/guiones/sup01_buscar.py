"""Búsqueda suplementaria en fuentes abiertas: ejecuta las cadenas traducidas.

Fecha de ejecución: 2026-11-14. Solo biblioteca estándar.
Uso:
  python3 sup01_buscar.py <dir_datos>
Fuentes y cadenas: busquedaSuplementaria/protocolo.md §2. Años 2020-2027.
Salidas crudas en <dir_datos>/crudo/<fuente>/..., sin modificar, y
<dir_datos>/crudo/registro_peticiones.json. No repite una descarga existente.
"""
import datetime
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bolaDeNieve", "guiones"))
from comun import guardar, http  # noqa: E402

dir_datos = sys.argv[1]
crudo = os.path.join(dir_datos, "crudo")
os.makedirs(crudo, exist_ok=True)
reg_path = os.path.join(crudo, "registro_peticiones.json")
registro = json.load(open(reg_path)) if os.path.exists(reg_path) else []


def pedir(fuente, url, **kw):
    cod, txt = http(url, fuente, **kw)
    registro.append({"fuente": fuente, "url": url, "http": cod,
                     "fecha": datetime.datetime.now().isoformat(timespec="seconds")})
    guardar(registro, reg_path)
    return cod, txt


# ---------- Facetas ----------
P_OA = '(microservice OR microservices OR "micro-service" OR "micro-services")'
V_FRASES = ['"energy consumption"', '"energy efficiency"', '"energy-efficient"', '"energy efficient"',
            '"power consumption"', '"energy-aware"', '"power-aware"', '"carbon-aware"', '"carbon intensity"',
            '"carbon footprint"', '"software carbon"', '"green software"', '"green computing"', 'greenability']
SOST = ['"sustainable microservice"', '"sustainable microservices"', '"microservice sustainability"',
        '"microservices sustainability"', '"sustainable micro-service"', '"sustainable micro-services"']
V_OA = "(" + " OR ".join(V_FRASES + SOST) + ")"
L_TERMS = ["architecture", "architectural", "architectures", "refactoring", "refactor", "tactic", "tactics",
           '"design pattern"', '"design patterns"', "observability", "monitoring", "monitor", "metric",
           "metrics", "measurement", "measurements"]
L_OA = "(" + " OR ".join(L_TERMS) + ")"

consultas = {
    "openalex_PVL": f"{P_OA} AND {V_OA} AND {L_OA}",
    "openalex_PV": f"{P_OA} AND {V_OA}",
}
OA_SEL = ("id,doi,title,publication_year,type,language,abstract_inverted_index,primary_location,"
          "authorships,open_access,created_date,ids")

# ---------- OpenAlex ----------
for etiqueta, q in consultas.items():
    d = os.path.join(crudo, "openalex")
    os.makedirs(d, exist_ok=True)
    ruta = os.path.join(d, etiqueta + ".json")
    if os.path.exists(ruta):
        continue
    # Sin clave, OpenAlex rechaza la paginación con cursor (401, 2026-11-14); se usa page=N.
    res, metas, error, pagina = [], [], None, 1
    while True:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
            {"filter": "title_and_abstract.search:" + q + ",publication_year:2020-2027",
             "per-page": 200, "page": pagina, "select": OA_SEL})
        cod, txt = pedir("openalex", url)
        if cod != 200:
            error = {"http": cod, "texto": txt[:500], "pagina": pagina}
            break
        r = json.loads(txt)
        metas.append({k: v for k, v in r["meta"].items() if k != "x_query"})
        res += r["results"]
        if not r["results"] or len(res) >= r["meta"]["count"]:
            break
        pagina += 1
    guardar({"consulta": q, "filtro_anios": "2020-2027", "meta_paginas": metas, "error": error,
             "results": res}, ruta)
    print(etiqueta, len(res), "de", metas[0]["count"] if metas else "?", "error" if error else "")

# ---------- Semantic Scholar (bulk) ----------
P_S2 = '(microservice* | "micro-service" | "micro-services")'
V_S2 = "(" + " | ".join(V_FRASES + SOST + ['"sustainable microservice"~3', '"sustainable microservices"~3']) + ")"
L_S2 = ('(architectur* | refactor* | tactic* | "design pattern" | "design patterns" | observability | '
        'monitor* | metric* | measurement*)')
q_s2 = f"{P_S2} + {V_S2} + {L_S2}"
d = os.path.join(crudo, "s2")
os.makedirs(d, exist_ok=True)
ruta = os.path.join(d, "s2_PVL.json")
if not os.path.exists(ruta):
    res, token, paginas, error = [], None, [], None
    while True:
        par = {"query": q_s2, "year": "2020-2027",
               "fields": "title,abstract,year,venue,publicationTypes,externalIds,openAccessPdf,authors,publicationDate"}
        if token:
            par["token"] = token
        url = "https://api.semanticscholar.org/graph/v1/paper/search/bulk?" + urllib.parse.urlencode(par)
        cod, txt = pedir("s2", url)
        if cod != 200:
            error = {"http": cod, "texto": txt[:500]}
            break
        r = json.loads(txt)
        paginas.append({"total": r.get("total"), "n": len(r.get("data") or [])})
        res += r.get("data") or []
        token = r.get("token")
        if not token:
            break
    guardar({"consulta": q_s2, "anios": "2020-2027", "paginas": paginas, "error": error, "results": res}, ruta)
    print("s2_PVL", len(res), paginas[:1], "error" if error else "")

# ---------- arXiv ----------
def campo(terminos):
    return "(" + " OR ".join(f"{f}:{t}" for t in terminos for f in ("ti", "abs")) + ")"


P_AX = ["microservice", "microservices", '"micro-service"', '"micro-services"']
V_AX = [t if t.startswith('"') else t for t in V_FRASES] + SOST
L_AX = ["architecture", "architectural", "architectures", "refactoring", "refactor", "tactic", "tactics",
        '"design pattern"', '"design patterns"', "observability", "monitoring", "monitor", "metric",
        "metrics", "measurement", "measurements"]
q_ax = (f"{campo(P_AX)} AND {campo(V_AX)} AND {campo(L_AX)} AND "
        "submittedDate:[202001010000 TO 202611142359]")
d = os.path.join(crudo, "arxiv")
os.makedirs(d, exist_ok=True)
ruta = os.path.join(d, "arxiv_PVL_000.xml")
if not os.path.exists(ruta):
    inicio = 0
    while True:
        url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": q_ax, "start": inicio, "max_results": 500})
        cod, txt = pedir("arxiv", url)
        if cod != 200:
            print("arxiv HTTP", cod)
            break
        r = os.path.join(d, f"arxiv_PVL_{inicio // 500:03d}.xml")
        open(r, "w", encoding="utf-8").write(txt)
        n = txt.count("<entry>")
        print("arxiv", inicio, n)
        if n < 500:
            break
        inicio += 500
    guardar({"consulta": q_ax}, os.path.join(d, "arxiv_consulta.json"))

# ---------- DBLP (solo título) ----------
# El 2026-11-14 DBLP respondió 202 con una página de verificación anti-bot («Making sure
# you're not a bot!») a un cliente automatizado. No se elude: se registra el intento y se
# abandona la fuente si la respuesta es esa página.
d = os.path.join(crudo, "dblp")
os.makedirs(d, exist_ok=True)
dblp_bloqueado = False
for p in ("microservic", "micro-servic"):
    for v in ("energ", "power", "carbon", "green", "sustainab"):
        ruta = os.path.join(d, f"dblp_{p}_{v}.json")
        if os.path.exists(ruta) or dblp_bloqueado:
            continue
        url = "https://dblp.org/search/publ/api?" + urllib.parse.urlencode(
            {"q": f"{p} {v}", "format": "json", "h": 1000})
        cod, txt = pedir("dblp", url)
        if cod == 200 and txt.strip().startswith("{"):
            open(ruta, "w", encoding="utf-8").write(txt)
            r = json.loads(txt)
            print("dblp", p, v, r["result"]["hits"].get("@total"))
        else:
            dblp_bloqueado = "not a bot" in txt
            guardar({"http": cod, "url": url, "inicio_respuesta": txt[:300],
                     "verificacion_antibot": dblp_bloqueado}, os.path.join(d, "dblp_no_consultable.json"))
            print("dblp HTTP", cod, p, v, "verificación anti-bot" if dblp_bloqueado else "")
print("fin")
