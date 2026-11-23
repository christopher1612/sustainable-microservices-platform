#!/usr/bin/env python3
"""Solapamiento entre los primarios de O'Dea et al. (2026, arXiv:2608.04070) y el corpus de la revisión.

Fecha de ejecución registrada: 2026-11-14.
Solo biblioteca estándar de Python 3. Usa `pdftotext` (poppler) para leer la lista de referencias del PDF.

Entradas (por argumento):
  --pdf          PDF de arXiv:2608.04070v1 (35 páginas).
  --final-csv    `4-data-extraction/dataset/final-dataset.csv` del paquete de replicación
                 https://github.com/eoanodea/slr, commit d97d364bc0d5540b32139f8e8abefa812451c498.
  --ris          RIS congelado de Scopus (273 registros, exportado el 2026-10-18).
  --corpus       documentacion/mejora/analisis/revision/corpus273.json (clave Zotero -> DOI).
  --inc          documentacion/mejora/analisis/revision/inc41.json (las 41 fichas).
  --lista118     documentacion/slr/listaMaestra118.md.
  --out          carpeta de salida (datos/).
  --offline      no consulta OpenAlex; reutiliza competidoras_openalex_primarios.json de --out.

Parámetros fijos:
  - Normalización de DOI: minúsculas, sin prefijo https://doi.org/.
  - Normalización de título: minúsculas, solo [a-z0-9]; coincidencia si es exacta o
    difflib.SequenceMatcher >= 0.93.
  - Primarios = entradas de la lista de referencias marcadas «[n. d.]» con DOI (formato que deja la
    exportación del conjunto final); se comprueba que coinciden con final-dataset.csv.
  - OpenAlex: una sola petición anónima `filter=doi:a|b|...` con los DOI de los 40 primarios
    (cliente genérico, sin correo).
  - Facetas de la cadena congelada (aproximación por expresiones regulares sobre título + resumen;
    sin palabras clave indexadas de Scopus):
      P = microservic*|micro-servic*
      V = frases de la faceta verde de la cadena, o sustainab* a <= 3 palabras de microservic*
      L = architectur*|refactor*|tactic*|design pattern*|observability|monitor*|metric*|measurement*
"""
import argparse
import csv
import difflib
import json
import os
import re
import subprocess
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "generic-research-client/1.0"}


def nd(x):
    return (x or "").strip().lower().replace("https://doi.org/", "").replace("http://dx.doi.org/", "")


def nt(x):
    return re.sub(r"[^a-z0-9]", "", (x or "").lower())


def parse_ris(path):
    recs, cur = [], {}
    for line in open(path, encoding="utf-8-sig"):
        line = line.rstrip("\n")
        if line.startswith("ER  -"):
            recs.append(cur)
            cur = {}
            continue
        m = re.match(r"^([A-Z][A-Z0-9])  - ?(.*)$", line)
        if m:
            tag, val = m.groups()
            cur.setdefault(tag, []).append(val)
    out = []
    for r in recs:
        out.append({
            "doi": nd((r.get("DO") or [""])[0]),
            "title": (r.get("TI") or [""])[0],
            "year": (r.get("PY") or [""])[0],
            "eid": next((n.replace("EID: ", "") for n in r.get("N1", []) if n.startswith("EID:")), ""),
        })
    return out


def refs_from_pdf(pdf):
    txt = subprocess.run(["pdftotext", "-layout", "-f", "32", "-l", "35", pdf, "-"],
                         capture_output=True, text=True, check=True).stdout
    txt = re.sub(r"Manuscript submitted to ACM", "", txt)
    txt = re.sub(r"\n\s*\d+\s+O’Dea et al\.\s*\n", "\n", txt)
    txt = re.sub(r"Energy Efficiency in Microservice Architectures: A Systematic Literature Review\s+\d+", "", txt)
    txt = txt[txt.index("References"):]
    parts = re.split(r"\n\s*\[(\d+)\]\s", txt)
    refs = {}
    for i in range(1, len(parts), 2):
        body = " ".join(parts[i + 1].split())
        body = re.sub(r"(10\.\S+?)- (\d)", r"\1-\2", body)
        body = re.sub(r"(doi:10\.\d+/) ", r"\1", body)
        refs[int(parts[i])] = body
    return refs


GREEN = [r"energy consumption", r"energy efficiency", r"energy[- ]efficient", r"power consumption",
         r"energy[- ]aware", r"power[- ]aware", r"carbon[- ]aware", r"carbon intensity", r"carbon footprint",
         r"software carbon", r"green software", r"green computing", r"greenability"]
RE_P = re.compile(r"micro-?servic", re.I)
RE_V = re.compile("|".join(GREEN), re.I)
RE_SUST = re.compile(r"sustainab\w*\W+(?:\w+\W+){0,3}micro-?servic|micro-?servic\w*\W+(?:\w+\W+){0,3}sustainab", re.I)
RE_L = re.compile(r"architectur|refactor|tactic|design patterns?|observability|monitor|metric|measurement", re.I)


def abstract(inv):
    if not inv:
        return ""
    pos = {}
    for w, ps in inv.items():
        for p in ps:
            pos[p] = w
    return " ".join(pos[i] for i in sorted(pos))


def main():
    ap = argparse.ArgumentParser()
    for a in ["--pdf", "--final-csv", "--ris", "--corpus", "--inc", "--lista118", "--out"]:
        ap.add_argument(a, required=True)
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()

    refs = refs_from_pdf(a.pdf)
    prim = []
    for n, body in sorted(refs.items()):
        if "[n. d.]" not in body:
            continue
        m = re.search(r"doi:\s*(10\.\S+)", body)
        prim.append({"rid": n, "ref": body, "doi": nd(m.group(1).rstrip(".")) if m else ""})
    final = list(csv.DictReader(open(a.final_csv, encoding="utf-8-sig")))
    fdois = {nd(r["DOI"]): r for r in final}
    assert {p["doi"] for p in prim} == set(fdois), "la lista del PDF no coincide con final-dataset.csv"

    oa_path = os.path.join(a.out, "competidoras_openalex_primarios.json")
    if a.offline:
        oa = json.load(open(oa_path))
    else:
        flt = "doi:" + "|".join(p["doi"] for p in prim)
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": flt, "per-page": 100,
            "select": "id,doi,title,publication_year,type,language,primary_location,abstract_inverted_index,keywords"})
        oa = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        oa["_consulta"] = {"url": url, "fecha": time.strftime("%Y-%m-%d")}
        json.dump(oa, open(oa_path, "w"), ensure_ascii=False, indent=1)
    oam = {nd(w.get("doi")): w for w in oa.get("results", [])}
    # Resúmenes que faltan en OpenAlex: respuesta guardada de Semantic Scholar (POST /paper/batch,
    # 2026-11-14), y Crossref consultado a mano para los tres sin resumen en ninguna fuente.
    s2p = os.path.join(a.out, "competidoras_s2_resumenes_faltantes.json")
    s2 = {}
    if os.path.exists(s2p):
        for x in json.load(open(s2p)):
            if x and x.get("abstract"):
                s2[nd((x.get("externalIds") or {}).get("DOI"))] = x["abstract"]

    ris = parse_ris(a.ris)
    corpus = json.load(open(a.corpus))
    doi2key = {v["doi"]: k for k, v in corpus.items()}
    inc = json.load(open(a.inc))
    inckeys = set(inc)
    l118, lote = {}, None
    for line in open(a.lista118, encoding="utf-8"):
        h = re.match(r"^## Lote (\d)", line)
        if h:
            lote = int(h.group(1))
        m = re.match(r"^\| `(\w{8})` \| ([^|]+)\|.*\| (10\.[^|]+?) \|\s*$", line)
        if m:
            clase = m.group(2).strip() if lote in (1, 2) else "Operacional"
            l118[nd(m.group(3))] = (m.group(1), "lote %s, %s" % (lote, clase))

    out = []
    for p in prim:
        f = fdois[p["doi"]]
        w = oam.get(p["doi"], {})
        title = f.get("Title") or w.get("title") or ""
        # 1) DOI contra el RIS; 2) título contra el RIS
        hit = next((r for r in ris if r["doi"] and r["doi"] == p["doi"]), None)
        via = "doi" if hit else ""
        if not hit:
            best, br = None, 0.0
            for r in ris:
                s = difflib.SequenceMatcher(None, nt(title), nt(r["title"])).ratio()
                if s > br:
                    best, br = r, s
            if br >= 0.93:
                hit, via = best, "titulo(%.3f)" % br
        key = doi2key.get(hit["doi"]) if hit else None
        ab = abstract(w.get("abstract_inverted_index"))
        fuente_resumen = "OpenAlex" if ab else ""
        if not ab and p["doi"] in s2:
            ab, fuente_resumen = s2[p["doi"]], "Semantic Scholar"
        tab = (w.get("title") or title) + " " + ab
        fac = {"P": bool(RE_P.search(tab)), "V": bool(RE_V.search(tab) or RE_SUST.search(tab)),
               "L": bool(RE_L.search(tab))}
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
        out.append({
            "rid": p["rid"], "title": title, "year": w.get("publication_year"), "doi": p["doi"],
            "venue": src or f.get("Publication Title"), "type_openalex": w.get("type"),
            "doi_fuente": "lista de referencias de arXiv:2608.04070v1 (entrada [n. d.]) y final-dataset.csv",
            "en273": bool(hit), "via273": via, "clave": key, "eid": hit["eid"] if hit else None,
            "en41": key in inckeys if key else False,
            "en118": l118.get(hit["doi"], (None, None))[1] if hit else None,
            "ventana2020_2027": bool(w.get("publication_year") and 2020 <= w["publication_year"] <= 2027),
            "resumen_openalex": fuente_resumen == "OpenAlex", "fuente_resumen": fuente_resumen or None,
            "facetas_titulo_resumen": fac,
        })
    json.dump(out, open(os.path.join(a.out, "competidoras_odea2026_primarios.json"), "w"),
              ensure_ascii=False, indent=1)
    n = len(out)
    e273 = [o for o in out if o["en273"]]
    print("primarios", n, "| en 273", len(e273), "| en 118", sum(1 for o in out if o["en118"]),
          "| en 41", sum(1 for o in out if o["en41"]), "| ausentes", n - len(e273))
    print("ausentes en ventana 2020-2027", sum(1 for o in out if not o["en273"] and o["ventana2020_2027"]))
    for o in sorted(out, key=lambda o: (o["en273"], o["year"] or 0)):
        f = o["facetas_titulo_resumen"]
        print("[%2d] %s %s 273=%s key=%s 41=%s 118=%s PVL=%d%d%d abs=%s | %s" % (
            o["rid"], o["year"], o["doi"], o["en273"], o["clave"], o["en41"], o["en118"],
            f["P"], f["V"], f["L"], o["resumen_openalex"], o["title"][:70]))


if __name__ == "__main__":
    main()
