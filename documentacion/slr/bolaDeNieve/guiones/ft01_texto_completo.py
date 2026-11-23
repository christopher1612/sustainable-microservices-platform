"""Texto completo de los candidatos que pasan el cribado de título y resumen.

Fecha: 2026-11-14. Solo biblioteca estándar.
Uso: python3 ft01_texto_completo.py <candidatos.json> <paquete_ids.json> <decisiones.tsv>[,<más.tsv>]
                                    <dir_descargas> <salida_tabla.md> <salida.bib> <prefijo_clave_bib>
Para cada candidato con decisión «incluir» o «frontera»:
  1. Reúne las URL de acceso abierto que informan las fuentes abiertas: OpenAlex
     (open_access.oa_url y best_oa_location), Semantic Scholar (openAccessPdf) y arXiv.
     Consulta OpenAlex y Semantic Scholar por DOI si el candidato no las trae.
  2. Descarga la primera URL que devuelva un PDF (cabecera %PDF) en <dir_descargas>/<id>/,
     un directorio nuevo por candidato. No sigue enlaces dentro de páginas ni prueba otras rutas:
     si la URL abierta lleva a una página HTML o a un control de acceso, se registra así.
  3. Sin versión abierta: «identificado, no recuperado», con el motivo.
Escribe la tabla de recuperación y un BibTeX para importar después (no toca Zotero).
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import UA, http_json, ndoi  # noqa: E402

cand_p, ids_p, dec_ps, ddesc, sal_md, sal_bib, pref = sys.argv[1:8]
cand = {o["id"]: o for o in json.load(open(cand_p))}
ids = json.load(open(ids_p))
dec = {}
for p in dec_ps.split(","):
    for l in open(p, encoding="utf-8"):
        if l.strip() and not l.startswith("#"):
            x = l.rstrip("\n").split("\t")
            dec[x[0]] = x
pasan = [(rid, cand[k], dec[rid]) for rid, k in ids.items() if rid in dec and dec[rid][1] in ("incluir", "frontera")]


def urls_abiertas(o):
    us = []
    for u in (o.get("oa_url"), o.get("s2_pdf")):
        if u:
            us.append(u)
    if o.get("arxiv"):
        us.append("https://arxiv.org/pdf/" + o["arxiv"])
    d = o["dois"][0] if o.get("dois") else ""
    if d and not d.startswith("10.48550/"):
        cod, w = http_json("https://api.openalex.org/works/doi:" + d +
                           "?select=open_access,best_oa_location,locations", "openalex")
        if cod == 200:
            for loc in [w.get("best_oa_location") or {}] + (w.get("locations") or []):
                if loc and loc.get("is_oa"):
                    for kk in ("pdf_url", "landing_page_url"):
                        if loc.get(kk):
                            us.append(loc[kk])
            if (w.get("open_access") or {}).get("oa_url"):
                us.append(w["open_access"]["oa_url"])
        cod, p = http_json("https://api.semanticscholar.org/graph/v1/paper/DOI:" + d +
                           "?fields=openAccessPdf,externalIds", "s2")
        if cod == 200:
            if (p.get("openAccessPdf") or {}).get("url"):
                us.append(p["openAccessPdf"]["url"])
            if (p.get("externalIds") or {}).get("ArXiv"):
                us.append("https://arxiv.org/pdf/" + p["externalIds"]["ArXiv"])
    elif d.startswith("10.48550/"):
        us.append("https://arxiv.org/pdf/" + d.split("arxiv.")[-1])
    vistos, out = set(), []
    for u in us:
        if u not in vistos and u.startswith("http"):
            vistos.add(u)
            out.append(u)
    return out


def bajar(url, destino):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            datos = r.read(40_000_000)
        if datos[:4] == b"%PDF":
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            open(destino, "wb").write(datos)
            return "pdf"
        return "html"
    except urllib.error.HTTPError as e:
        return f"http {e.code}"
    except Exception as e:  # noqa: BLE001
        return "error " + type(e).__name__


filas, bib = [], []
for rid, o, d in pasan:
    doi = o["dois"][0] if o.get("dois") else ""
    us = urls_abiertas(o) if (doi or o.get("arxiv") or o.get("oa_url")) else []
    estado, url_ok, intentos = "identificado, no recuperado", "", []
    for u in us:
        r = bajar(u, os.path.join(ddesc, rid, rid + ".pdf"))
        intentos.append(f"{u} → {r}")
        if r == "pdf":
            estado, url_ok = "recuperado (versión abierta)", u
            break
    if estado != "recuperado (versión abierta)":
        if not doi and not o.get("arxiv"):
            motivo = "sin identificador estable (referencia sin DOI); no se localizó la obra"
        elif not us:
            motivo = "sin versión abierta localizada en OpenAlex, Semantic Scholar ni arXiv (2026-11-14)"
        else:
            estado = "identificado, no recuperado (hay URL abierta)"
            motivo = ("las fuentes informan una versión abierta, pero la descarga automática no entrega un PDF "
                      "(403, verificación anti-bot, página HTML o servidor sin respuesta); no se eludió. "
                      "Puede descargarse a mano desde: " + "; ".join(intentos)[:300])
    else:
        motivo = ""
    filas.append((rid, o["id"], d[1], d[3], o.get("titulo", "")[:110], o.get("anio"), estado, url_ok, motivo))
    # BibTeX
    tipo = "inproceedings" if re.search(r"conference|proceed|symposium|workshop|congress", (o.get("sede") or ""), re.I) \
        else "article"
    clave = pref + rid
    autores = " and ".join(a.strip() for a in (o.get("autores") or "").split(";") if a.strip())
    campo_sede = "booktitle" if tipo == "inproceedings" else "journal"
    lineas = [f"@{tipo}{{{clave},", f"  title = {{{(o.get('titulo') or '').replace('{', '').replace('}', '')}}},"]
    if autores:
        lineas.append(f"  author = {{{autores}}},")
    if o.get("anio"):
        lineas.append(f"  year = {{{o['anio']}}},")
    if o.get("sede"):
        lineas.append(f"  {campo_sede} = {{{o['sede']}}},")
    if doi:
        lineas.append(f"  doi = {{{doi}}},")
    if url_ok:
        lineas.append(f"  url = {{{url_ok}}},")
    lineas.append(f"  note = {{Candidato {rid}; primer cribado: {d[1]} ({d[2]}); {estado}}},")
    lineas.append("}")
    bib.append("\n".join(lineas))
    print(rid, estado)

with open(sal_md, "w", encoding="utf-8") as f:
    f.write("| id | clave | decisión | clase | título | año | texto completo | URL abierta | motivo |\n")
    f.write("|---|---|---|---|---|---:|---|---|---|\n")
    for x in filas:
        f.write("| " + " | ".join(str(v).replace("|", "/") for v in x) + " |\n")
open(sal_bib, "w", encoding="utf-8").write("\n\n".join(bib) + "\n")
print("pasan", len(filas), "recuperados", sum(1 for x in filas if x[6].startswith("recuperado")))
