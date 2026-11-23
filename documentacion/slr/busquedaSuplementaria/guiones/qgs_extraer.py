#!/usr/bin/env python3
"""Extrae y resuelve los estudios primarios de las revisiones fuente del
conjunto de referencia (cuasi estándar de oro), protocolo §6.

Fecha de ejecución registrada: 2026-11-14.
Revisiones: araujo2024, perdigao2026, vali2026, xiao2024 (O'Dea 2026 va aparte).

Uso:
  python3 -I qgs_extraer.py --araujo-pre PDF --araujo-ieee PDF --perdigao PDF \
      --vali PDF --xiao PDF --salida DIR [--sin-red]

Requisitos: Python 3 (biblioteca estándar) y `pdftotext` (poppler) en el PATH.
Red: Crossref (query.bibliographic, rows=3) para resolver DOI y Semantic Scholar
(POST /graph/v1/paper/batch) para resúmenes; Crossref como respaldo del resumen.
Respaldos: Semantic Scholar /paper/search/match por título aproximado para las
citas que Crossref no resuelve; OpenAlex (filtro doi:, lotes de 50, como máximo
12 peticiones) para los resúmenes que falten.
Cliente genérico, sin datos de contacto. Pausas: Crossref 0,4 s; S2 1,5 s; OpenAlex 1 s.

Parámetros fijos:
  - Coincidencia aceptada: el título de Crossref aparece en la cita con razón de
    similitud >= 0,90 (SequenceMatcher sobre la mejor ventana de la cita) y el año
    difiere en 1 o menos. Si la cita imprime un DOI, se usa ese DOI.
  - Reglas de selección de primarios por revisión: ver REGLAS más abajo.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "generic-research-client/1.0"}
LIMITE_OPENALEX = 12  # peticiones anónimas como máximo en toda la ejecución
FECHA = "2026-11-14"

REGLAS = {
    "araujo2024": (
        "La revisión no publica una lista de primarios (ni tabla ni anexo). Declara "
        "37 artículos en el conjunto final (Fig. 3). Se reconstruye la lista con las "
        "referencias a estudios citadas en las secciones 4 y 5 (resultados) del "
        "preprint, más las referencias 13-25 de la introducción, que describen "
        "estudios de energía de microservicios y contenedores con el mismo marco de "
        "clasificación. Se descartan las referencias de definición o páginas web "
        "(39, 44, 60, 61, 63, 65) y las entradas repetidas de la bibliografía del "
        "preprint (42=23, 43=15, 56=45, 68=55, 66=16, 40=17, 48=19, 52=22, 49=24). "
        "Se añade Patel et al. (SPIN 2020), que el preprint menciona sin número "
        "('cites patel') y la versión IEEE Access cita como [41] en la sección IV. "
        "Es una reconstrucción, no la lista declarada por los autores."
    ),
    "perdigao2026": (
        "Lista explícita 'References selected by the SLR', S1-S25 (PDF p. 17-18 de "
        "la copia HAL). El diagrama de flujo (Fig. 1, PDF p. 5) da n = 25."
    ),
    "vali2026": (
        "La revisión declara 136 estudios (resumen y sección 1, PDF p. 1 y 3). Los "
        "primarios se toman de las filas de las cinco tablas de taxonomía: Tabla 2 "
        "(colocación, PDF p. 11), Tabla 4 (aprovisionamiento, p. 18), Tabla 6 "
        "(planificación y descarga, p. 22), Tabla 8 (asignación, p. 28) y Tabla 10 "
        "(selección de réplicas, p. 34). 138 filas, 134 referencias únicas."
    ),
    "xiao2024": (
        "Sección 3.5 (PDF p. 3): 'There are 22 studies that fulfill the condition at "
        "the end'. La lista se toma de la columna 'Research' de la Tabla 2 "
        "'Architectural Tactics Collection' (PDF p. 7), que reúne 22 referencias."
    ),
}

ARAUJO_NUMS = [13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 36, 37, 38, 41,
               45, 46, 47, 50, 51, 53, 54, 55, 57, 58, 59, 62, 64, 67]
ARAUJO_PATEL = ("D. Patel, M. K. Patra, and B. Sahoo, “Energy efficient genetic "
                "algorithm for container consolidation in cloud system,” in 2020 7th "
                "International Conference on Signal Processing and Integrated Networks "
                "(SPIN), 2020, pp. 1066-1071. DOI: 10.1109/SPIN48934.2020.9071005")
XIAO_NUMS = [10, 12, 16, 18, 19, 20, 22, 25, 28, 32, 34, 35, 36, 38, 39, 41, 45,
             52, 53, 55, 57, 60]
VALI_TABLAS = {"T2": ("Table 2. Optimization", "Table 3."),
               "T4": ("Table 4. Optimization", "Table 5."),
               "T6": ("Table 6. Key", "Table 7."),
               "T8": ("Table 8. Summary", "Table 9."),
               "T10": ("Table 10. Optimization", "Table 11.")}


def pdftext(path, layout=True):
    cmd = ["pdftotext"] + (["-layout"] if layout else []) + [path, "-"]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def split_refs(text, pattern):
    parts = re.split(pattern, text)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        c = " ".join(parts[i + 1].split())
        c = re.sub(r"\s*Energy-Efficient Resource Management in Microservices-Based Fog and Edge Computing: State-of-the-Art and Future Directions\s*\u2022\s*\d+:\d+", "", c)
        c = re.sub(r"\s*\d+:\d+\s*\u2022\s*Vali, Azizi, Shojafar, and Buyya", "", c)
        c = re.sub(r"\s*\d+\s+C\.P\. Batista et al\.\s*$", "", c)
        c = re.sub(r"(\w)- (\w)", r"\1\2", c)  # palabras cortadas al final de línea
        out[int(parts[i])] = c
    return out


def doi_in(s):
    m = re.search(r"(?:doi:|DOI:|doi\.org/)\s*(10\.\s*\d{4,9}\s*/\s*[^\s,;]+(?:\s*\.\s*[^\s,;]+)*)", s)
    if not m:
        return None
    d = re.sub(r"\s+", "", m.group(1)).rstrip(".")
    return d.lower()


def extraer_araujo(pre):
    t = pdftext(pre)
    r = t[t.index("\nReferences\n"):]
    r = re.sub(r"\n\s*Title Suppressed.*?\n", "\n", r)
    r = re.sub(r"\n\s*\d+\s+Gabriel Ara.*?\n", "\n", r)
    refs = split_refs(r, r"\n\s*(\d{1,2})\. ")
    items = [{"rid": f"A{n}", "cita": refs[n], "fuente_numeracion": "preprint"} for n in ARAUJO_NUMS]
    items.append({"rid": "A-Patel", "cita": ARAUJO_PATEL, "fuente_numeracion": "IEEE Access [41]"})
    return items


def extraer_perdigao(pdf):
    t = pdftext(pdf)
    a = t.index("References selected by the SLR")
    b = t.index("\nReferences\n", a)
    blk = re.sub(r"\n[^\n]*Energy Efficiency in Microservice-based Cloud Applications: A SLR[^\n]*\n", "\n", t[a:b])
    blk = re.sub(r"\n\d+\s+C\.P\. Batista et al\.\s*\n", "\n", blk)
    refs = split_refs(blk, r"\n\s*S(\d{1,2}) ")
    return [{"rid": f"S{n}", "cita": refs[n]} for n in sorted(refs)]


def extraer_vali(pdf):
    t = pdftext(pdf)
    lines = t.split("\n")
    rows = []
    for tab, (ini, fin) in VALI_TABLAS.items():
        i0 = next(i for i, l in enumerate(lines) if ini in l)
        i1 = next(i for i in range(i0 + 1, len(lines)) if fin in lines[i])
        for l in lines[i0:i1]:
            for m in re.finditer(r"\[(\d+)\]\s+(20\d\d)", l):
                rows.append((tab, int(m.group(1)), int(m.group(2))))
    r = t[t.index("\nReferences\n"):]
    r = re.sub(r"\n[^\n]*ACM Comput\. Surv\.[^\n]*\n", "\n", r)
    refs = split_refs(r, r"\n\s*\[(\d+)\]\s")
    seen = {}
    for tab, n, y in rows:
        seen.setdefault(n, {"tablas": [], "anio_tabla": y})["tablas"].append(tab)
    items = [{"rid": f"V{n}", "cita": refs[n], "tablas": v["tablas"], "anio_tabla": v["anio_tabla"]}
             for n, v in sorted(seen.items())]
    return items, len(rows)


def extraer_xiao(pdf):
    t = pdftext(pdf, layout=False)
    r = t[t.rindex("REFERENCES"):]
    refs = split_refs(r, r"\n\[(\d+)\]\s")
    return [{"rid": f"X{n}", "cita": refs[n]} for n in XIAO_NUMS]


def get(url, data=None, tries=4, pausa=2.0):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=dict(UA, **({"Content-Type": "application/json"} if data else {})))
            with urllib.request.urlopen(req, timeout=60) as f:
                return json.load(f)
        except Exception as e:  # 429 u otros: espera creciente
            err = e
            time.sleep(pausa * (i + 1) * (3 if "429" in str(e) else 1))
    return {"error": str(err)}


ESTILO = {"araujo2024": "autor_titulo", "perdigao2026": "springer", "vali2026": "acm", "xiao2024": "acm"}


def cita_anio(c, estilo):
    c = re.sub(r"arXiv:?\s*\d{4}\.\d{4,5}", " ", c)
    c = re.sub(r"10\.\S+", " ", c)
    if estilo == "acm":
        m = re.search(r"\.\s((?:19|20)\d\d)[a-z]?\.\s", c)
        if m:
            return int(m.group(1))
    ys = re.findall(r"\b(19[89]\d|20[0-2]\d)\b", c)
    return int(ys[-1]) if ys else None


def titulo_heur(c, estilo):
    """Título aproximado para la búsqueda de respaldo en Semantic Scholar."""
    if estilo == "acm":
        m = re.search(r"\.\s(?:19|20)\d\d[a-z]?\.\s(.+?)\.\s", c)
        return m.group(1) if m else c[:200]
    if estilo == "springer":
        m = re.search(r":\s*\u201c?(.+?)[\.\u201d]", c)
        return m.group(1) if m else c[:200]
    m = re.search(r"\u201c(.+?),?\u201d", c)
    if m:
        return m.group(1)
    partes = c.split(". ")
    return partes[1] if len(partes) > 1 else c[:200]


def sim_en_cita(titulo, cita):
    t, c = norm(titulo), norm(cita)
    if not t:
        return 0.0
    if t in c:
        return 1.0
    n = len(t)
    best = 0.0
    words = c.split()
    tw = len(t.split())
    for i in range(len(words)):
        for k in (tw - 1, tw, tw + 1):
            w = " ".join(words[i:i + k])
            best = max(best, difflib.SequenceMatcher(None, t, w).ratio())
    return best


def resolver(items, crudos, estilo):
    for it in items:
        c = it["cita"]
        it["anio_cita"] = it.get("anio_tabla") or cita_anio(c, estilo)
        d = doi_in(c)
        q = urllib.parse.quote(c[:400])
        url = f"https://api.crossref.org/works?rows=3&query.bibliographic={q}&select=DOI,title,issued,type,container-title,abstract"
        r = get(url)
        crudos[it["rid"]] = r
        time.sleep(0.4)
        cand = (r.get("message") or {}).get("items", []) if isinstance(r, dict) else []
        best = None
        for x in cand:
            ti = (x.get("title") or [""])[0]
            y = ((x.get("issued") or {}).get("date-parts") or [[None]])[0][0]
            s = sim_en_cita(ti, c)
            okyear = (y is None or it["anio_cita"] is None or abs(y - it["anio_cita"]) <= 1)
            if d and x["DOI"].lower() == d:
                best = (1.0, x, ti, y, "doi_impreso")
                break
            if s >= 0.90 and okyear and (best is None or s > best[0]):
                best = (s, x, ti, y, "crossref_titulo")
        if best:
            s, x, ti, y, met = best
            it.update(doi=x["DOI"].lower(), titulo=ti, anio=y, tipo_crossref=x.get("type"),
                      sede=(x.get("container-title") or [""])[0], metodo_doi=met, similitud=round(s, 3))
            if x.get("abstract"):
                it["resumen_crossref"] = re.sub(r"<[^>]+>", " ", x["abstract"]).strip()
        elif d:
            it.update(doi=d, metodo_doi="doi_impreso_sin_verificar")
        else:
            it.update(doi=None, metodo_doi="no_resuelto")
        if it["metodo_doi"] == "no_resuelto":
            respaldo_s2(it, crudos, estilo)


def respaldo_s2(it, crudos, estilo):
    ti = titulo_heur(it["cita"], estilo)
    url = ("https://api.semanticscholar.org/graph/v1/paper/search/match?query=" + urllib.parse.quote(ti[:300]) +
           "&fields=title,year,externalIds,abstract,venue,publicationTypes")
    r = get(url, tries=5, pausa=3)
    crudos[it["rid"] + "_s2match"] = r
    time.sleep(1.5)
    p = (r.get("data") or [None])[0] if isinstance(r, dict) else None
    if not p:
        return
    s = sim_en_cita(p.get("title") or "", it["cita"])
    y = p.get("year")
    if s >= 0.90 and (y is None or it["anio_cita"] is None or abs(y - it["anio_cita"]) <= 1):
        doi = ((p.get("externalIds") or {}).get("DOI") or "").lower() or None
        it.update(doi=doi, titulo=p.get("title"), anio=y, sede=p.get("venue"),
                  metodo_doi="s2_titulo" if doi else "s2_titulo_sin_doi", similitud=round(s, 3),
                  s2={k: p.get(k) for k in ("paperId", "title", "year", "venue", "publicationTypes", "externalIds")})
        if p.get("abstract"):
            it["resumen"] = p["abstract"]
            it["fuente_resumen"] = "semanticscholar"


def abstract_oa(inv):
    pos = {}
    for w, ps in (inv or {}).items():
        for q in ps:
            pos[q] = w
    return " ".join(pos[i] for i in sorted(pos))


def respaldo_openalex(items, crudos, contador):
    """Resúmenes que faltan, desde OpenAlex en lotes de 50 DOI (presupuesto anónimo limitado)."""
    falta = sorted({it["doi"] for it in items if it.get("doi") and not it.get("resumen")})
    res = {}
    for i in range(0, len(falta), 50):
        if contador[0] >= LIMITE_OPENALEX:
            break
        chunk = falta[i:i + 50]
        url = ("https://api.openalex.org/works?per-page=50&select=doi,abstract_inverted_index,type,language&filter=doi:" +
               "|".join(chunk))
        r = get(url)
        contador[0] += 1
        crudos[f"openalex_{i}"] = r
        for w in (r.get("results") or []) if isinstance(r, dict) else []:
            d = (w.get("doi") or "").lower().replace("https://doi.org/", "")
            if w.get("abstract_inverted_index"):
                res[d] = abstract_oa(w["abstract_inverted_index"])
        time.sleep(1.0)
    for it in items:
        if not it.get("resumen") and it.get("doi") in res:
            it["resumen"] = res[it["doi"]]
            it["fuente_resumen"] = "openalex"


def resumenes(items, crudos):
    dois = sorted({it["doi"] for it in items if it.get("doi")})
    fields = "title,abstract,year,externalIds,venue,publicationTypes"
    res = {}
    for i in range(0, len(dois), 400):
        chunk = dois[i:i + 400]
        body = json.dumps({"ids": ["DOI:" + d for d in chunk]}).encode()
        r = get(f"https://api.semanticscholar.org/graph/v1/paper/batch?fields={fields}", data=body, tries=6, pausa=3)
        crudos[f"s2_batch_{i}"] = r
        if isinstance(r, list):
            for d, p in zip(chunk, r):
                if p:
                    res[d] = p
        time.sleep(1.5)
    for it in items:
        p = res.get(it.get("doi"))
        if p:
            it["s2"] = {k: p.get(k) for k in ("paperId", "title", "year", "venue", "publicationTypes", "externalIds")}
            if p.get("abstract"):
                it["resumen"] = p["abstract"]
                it["fuente_resumen"] = "semanticscholar"
        if not it.get("resumen") and it.get("resumen_crossref") and len(it["resumen_crossref"]) > 80:
            it["resumen"] = it["resumen_crossref"]
            it["fuente_resumen"] = "crossref"
        it.pop("resumen_crossref", None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--araujo-pre", required=True)
    ap.add_argument("--araujo-ieee", required=False)
    ap.add_argument("--perdigao", required=True)
    ap.add_argument("--vali", required=True)
    ap.add_argument("--xiao", required=True)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--sin-red", action="store_true")
    a = ap.parse_args()
    vali, vali_filas = extraer_vali(a.vali)
    listas = {
        "araujo2024": (extraer_araujo(a.araujo_pre), 37, {
            "revision": "Araujo et al. 2024, IEEE Access, doi:10.1109/ACCESS.2024.3389064 (semilla MP2NQLGA)",
            "copias": ["preprint Research Square doi:10.21203/rs.3.rs-3069141/v1 (biblioteca del proyecto)",
                       "versión IEEE Access en acceso abierto (CC BY-NC-ND), descargada el 2026-11-14"],
            "donde": "Preprint: secciones 4 y 5 (PDF p. 11-33), bibliografía PDF p. 37-41; IEEE Access: sección IV (PDF p. 5 en adelante)"}),
        "perdigao2026": (extraer_perdigao(a.perdigao), 25, {
            "revision": "Perdigão Batista et al. 2026, SEAA 2025, doi:10.1007/978-3-032-04200-2_28 (semilla YIT7ZVC9)",
            "copias": ["copia HAL hal-05253474 (biblioteca del proyecto)"],
            "donde": "'References selected by the SLR', PDF p. 17-18; replicación https://zenodo.org/records/15514643 (no consultada)"}),
        "vali2026": (vali, 136, {
            "revision": "Vali et al. 2026, ACM Computing Surveys, doi:10.1145/3797911 (semilla WAFLHJ86)",
            "copias": ["preprint arXiv:2512.04093v1 (biblioteca del proyecto)"],
            "donde": "Tablas 2, 4, 6, 8 y 10 (PDF p. 11, 18, 22, 28, 34); bibliografía PDF p. 37-46",
            "filas_tablas": vali_filas}),
        "xiao2024": (extraer_xiao(a.xiao), 22, {
            "revision": "Xiao 2024, revisión rápida, arXiv:2407.16706",
            "copias": ["arXiv:2407.16706, PDF descargado el 2026-11-14"],
            "donde": "Sección 3.5 (PDF p. 3) y Tabla 2 (PDF p. 7); bibliografía PDF p. 10-11"}),
    }
    os.makedirs(a.salida, exist_ok=True)
    contador = [0]
    for clave, (items, declarados, meta) in listas.items():
        crudos = {}
        if not a.sin_red:
            resolver(items, crudos, ESTILO[clave])
            resumenes(items, crudos)
            respaldo_openalex(items, crudos, contador)
        meta.update({
            "fecha_consulta": FECHA,
            "regla_seleccion": REGLAS[clave],
            "primarios_declarados": declarados,
            "primarios_extraidos": len(items),
            "con_doi": sum(1 for i in items if i.get("doi")),
            "con_resumen": sum(1 for i in items if i.get("resumen")),
            "anio_2020_o_posterior": sum(1 for i in items if (i.get("anio") or i.get("anio_cita") or 0) >= 2020),
        })
        meta["metodo_doi"] = {str(m): sum(1 for i in items if i.get("metodo_doi") == m) for m in sorted({str(i.get("metodo_doi")) for i in items})}
        meta["fuente_resumen"] = {m: sum(1 for i in items if str(i.get("fuente_resumen")) == m) for m in sorted({str(i.get("fuente_resumen")) for i in items})}
        with open(os.path.join(a.salida, f"qgs_primarios_{clave}.json"), "w") as f:
            json.dump({"meta": meta, "primarios": items}, f, ensure_ascii=False, indent=1)
        with open(os.path.join(a.salida, f"qgs_crudo_{clave}.json"), "w") as f:
            json.dump(crudos, f, ensure_ascii=False)
        print(clave, {k: meta[k] for k in ("primarios_declarados", "primarios_extraidos", "con_doi", "con_resumen", "anio_2020_o_posterior")}, flush=True)
    print("peticiones OpenAlex:", contador[0], flush=True)

if __name__ == "__main__":
    sys.exit(main())
