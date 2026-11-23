"""Utilidades comunes de la bola de nieve y la búsqueda suplementaria.

Fecha: 2026-11-14. Solo biblioteca estándar de Python 3.
Cliente HTTP anónimo y genérico, con pausas y reintentos. Normalización de DOI y
títulos, lectura del RIS congelado y prefiltro P1-P5 (bolaDeNieve/protocolo.md §5).
"""
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

UA = "generic-research-client/1.0"
PAUSA = {"openalex": 0.25, "crossref": 1.0, "s2": 1.3, "opencitations": 0.4,
         "arxiv": 3.1, "dblp": 1.0}


def http(url, fuente, data=None, intentos=5, aceptar=(200,), cabeceras=None):
    """GET (o POST si data) con pausa por fuente y reintento ante 429/5xx.
    Devuelve (codigo, texto)."""
    h = {"User-Agent": UA}
    if cabeceras:
        h.update(cabeceras)
    espera = 3.0
    ultimo = (None, "")
    for _ in range(intentos):
        time.sleep(PAUSA.get(fuente, 0.5))
        try:
            req = urllib.request.Request(url, headers=h, data=data)
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode("utf-8", "replace") if e.fp else ""
            ultimo = (e.code, cuerpo)
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(espera)
                espera *= 2
                continue
            return ultimo
        except Exception as e:  # red
            ultimo = (None, str(e))
            time.sleep(espera)
            espera *= 2
    return ultimo


def http_json(url, fuente, **kw):
    cod, txt = http(url, fuente, **kw)
    try:
        return cod, json.loads(txt)
    except Exception:
        return cod, {"_texto": txt[:2000]}


def ndoi(x):
    if not x:
        return ""
    x = x.strip().lower()
    for p in ("https://doi.org/", "http://doi.org/", "http://dx.doi.org/", "https://dx.doi.org/", "doi:"):
        if x.startswith(p):
            x = x[len(p):]
    return x.strip()


def ntit(t):
    if not t:
        return ""
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"[^a-z0-9]+", "", t.lower())


def sim(a, b):
    return SequenceMatcher(None, a, b).ratio()


def leer_ris(ruta):
    """Devuelve lista de dict(doi,title,year,abstract,type) del RIS."""
    regs, cur = [], {}
    for linea in open(ruta, encoding="utf-8-sig"):
        linea = linea.rstrip("\n")
        m = re.match(r"^([A-Z][A-Z0-9])  - ?(.*)$", linea)
        if not m:
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "TY":
            cur = {"type": val}
        elif tag == "ER":
            regs.append(cur)
            cur = {}
        elif tag in ("TI", "T1") and "title" not in cur:
            cur["title"] = val
        elif tag == "PY":
            cur["year"] = int(val[:4]) if val[:4].isdigit() else None
        elif tag == "DO":
            cur["doi"] = ndoi(val)
        elif tag == "AB":
            cur["abstract"] = val
    return regs


def abstract_oa(inv):
    if not inv:
        return ""
    pos = {}
    for w, ps in inv.items():
        for p in ps:
            pos[p] = w
    return " ".join(pos[i] for i in sorted(pos))


# --- Prefiltro (bolaDeNieve/protocolo.md §5) ---
RE_POB = re.compile(r"micro-?\s?servic", re.I)
RE_VERDE = re.compile(r"\benerg|power[\s-]consum|power[\s-]aware|power usage|power[\s-]efficien|"
                      r"\bcarbon|\bgreen|sustainab|\bemission|\bwatt|\bjoule", re.I)
RE_VERDE_ESTRICTO = re.compile(
    r"energy consumption|energy efficiency|energy[\s-]efficient|power consumption|energy[\s-]aware|"
    r"power[\s-]aware|carbon[\s-]aware|carbon intensity|carbon footprint|software carbon|"
    r"green software|green computing|greenability", re.I)
RE_SOST_PROX = re.compile(
    r"sustainab\w*(?:\W+\w+){0,3}?\W+micro-?\s?servic|micro-?\s?servic\w*(?:\W+\w+){0,3}?\W+sustainab", re.I)

TIPOS_OK = {"article", "journal-article", "proceedings-article", "book-chapter", "review",
            "conference", "journalarticle", "conference paper", "chapter", "letter-to-editor-no"}
TIPOS_FUERA = {"book", "dissertation", "dataset", "editorial", "letter", "erratum", "paratext",
               "report", "standard", "peer-review", "other", "libguides", "supplementary-materials",
               "retraction", "reference-entry", "grant", "proceedings", "monograph", "posted-content"}


def p1_anio(y):
    return y is None or 2020 <= y <= 2027


def p2_tipo(tipo):
    """Devuelve 'ok', 'preprint' o 'fuera'."""
    if not tipo:
        return "ok"
    t = tipo.lower()
    if t == "preprint" or t == "posted-content":
        return "preprint"
    if t in TIPOS_FUERA:
        return "fuera"
    return "ok"


def p3_idioma(lang):
    return (not lang) or lang.lower().startswith("en")


def p4_terminos(titulo, resumen):
    titulo = titulo or ""
    if resumen:
        txt = titulo + " " + resumen
        return bool(RE_POB.search(txt) and RE_VERDE.search(txt)), False
    return bool(RE_POB.search(titulo) or RE_VERDE.search(titulo)), True


def p5_estricto(titulo, resumen):
    txt = (titulo or "") + " " + (resumen or "")
    return bool(RE_POB.search(txt) and (RE_VERDE_ESTRICTO.search(txt) or RE_SOST_PROX.search(txt)))


def guardar(obj, ruta):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
