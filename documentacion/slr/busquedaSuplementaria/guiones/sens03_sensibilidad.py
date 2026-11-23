"""Validación de sensibilidad, paso 3: calcula la sensibilidad de la cadena canónica y del
conjunto ampliado contra el conjunto de referencia (protocolo.md §6).

Fecha: 2026-11-14. Solo biblioteca estándar.
Uso: python3 sens03_sensibilidad.py <dir_datos_sup> <dir_datos_bola>
Entradas: qgs_union.json y qgs_decisiones.tsv (sens01, sens02), las decisiones de cribado de la
bola de nieve y de esta búsqueda, y los candidatos de ambas vías.
Miembro del QGS: primario único publicado de 2020 a 2027 que pasa el cribado de título y
resumen (incluir o frontera) según la vía donde se cribó: corpus canónico (pertenece a los 118
que pasaron), bola de nieve, búsqueda suplementaria o cribado propio del QGS.
Medidas: canónica = miembro en los 273; ampliada (identificado) = en los 273 o identificado por la
bola de nieve o por la búsqueda suplementaria (cualquier estado); ampliada (llega al cribado) =
en los 273, o candidato que superó el prefiltro en alguna vía. Intervalo de Wilson al 95 %.
Variante: sin los miembros que no cumplen CI1 (tesis), marcados «no-CI1» en la nota.
Facetas de la cadena congelada (P, V, L) por expresión regular sobre título y resumen.
Salidas: sensibilidad.json y sensibilidad_miembros.tsv en <dir_datos_sup>.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bolaDeNieve", "guiones"))
from comun import guardar, ntit  # noqa: E402

ds, db = sys.argv[1:3]
union = json.load(open(os.path.join(ds, "qgs_union.json")))


def leer_dec(paths):
    d = {}
    for p in paths:
        if os.path.exists(p):
            for l in open(p, encoding="utf-8"):
                if l.strip() and not l.startswith("#"):
                    x = l.rstrip("\n").split("\t")
                    d[x[0]] = {"decision": x[1], "criterio": x[2], "nota": x[5] if len(x) > 5 else ""}
    return d


qdec = leer_dec([os.path.join(ds, "qgs_decisiones.tsv")])
qids = json.load(open(os.path.join(ds, "qgs_paquete_ids.json")))
qk2id = {v: k for k, v in qids.items()}
bdec = leer_dec([os.path.join(db, "decisiones.tsv")])
sdec = leer_dec([os.path.join(ds, "decisiones.tsv")])
bcand = {o["id"]: o for o in json.load(open(os.path.join(db, "candidatos.json")))}
scand = {o["id"]: o for o in json.load(open(os.path.join(ds, "candidatos.json")))}
resumenes = {}
for o in list(bcand.values()) + list(scand.values()):
    for d in o.get("dois", []):
        if o.get("resumen"):
            resumenes[d] = o["resumen"]

P = re.compile(r"micro-?\s?servic", re.I)
V = re.compile(r"energy consumption|energy efficiency|energy[\s-]efficient|power consumption|energy[\s-]aware|"
               r"power[\s-]aware|carbon[\s-]aware|carbon intensity|carbon footprint|software carbon|green software|"
               r"green computing|greenability|sustainab\w*(?:\W+\w+){0,3}?\W+micro-?\s?servic|"
               r"micro-?\s?servic\w*(?:\W+\w+){0,3}?\W+sustainab", re.I)
L = re.compile(r"architectur|refactor|tactic|design pattern|observability|monitor|metric|measurement", re.I)

filas = []
for u in union:
    if not u["ventana"]:
        continue
    via, dec, nota = "", "", ""
    if u["en273"]:
        via, dec = "corpus", ("pasa" if u["en118"] else "excluido")
    elif u["bola_id"]:
        x = bdec.get(u["bola_id"], {})
        via, dec, nota = "bola", x.get("decision", "?"), x.get("nota", "")
    elif u["sup_id"]:
        x = sdec.get(u["sup_id"], {})
        via, dec, nota = "suplementaria", x.get("decision", "?"), x.get("nota", "")
    else:
        k = u["dois"][0] if u["dois"] else "qgs:" + ntit(u["titulo"])[:50]
        x = qdec.get(qk2id.get(k, ""), {})
        via, dec, nota = "qgs", x.get("decision", "?"), x.get("nota", "")
    miembro = dec in ("pasa", "incluir", "frontera")
    llega = u["en273"] or u["bola_estado"] in ("a_cribado",) or u["sup_estado"] in ("a_cribado",)
    identificado = u["en273"] or bool(u["bola_estado"]) or bool(u["sup_estado"])
    txt = (u.get("titulo") or "") + " " + (u.get("resumen") or next((resumenes[d] for d in u["dois"] if d in resumenes), ""))
    filas.append({"dois": u["dois"], "titulo": u["titulo"], "anio": u["anio"], "revs": u["revs"],
                  "particion": u["particion"], "via_cribado": via, "decision": dec, "miembro": miembro,
                  "noCI1": "no-CI1" in nota, "en273": u["en273"], "clave": u["clave"], "en41": u["en41"],
                  "bola_estado": u["bola_estado"], "sup_estado": u["sup_estado"], "sup_ruta": u.get("sup_ruta", ""),
                  "identificado_ampliado": identificado, "llega_cribado_ampliado": llega,
                  "P": bool(P.search(txt)), "V": bool(V.search(txt)), "L": bool(L.search(txt)),
                  "con_resumen": len(txt) > len(u.get("titulo") or "") + 40})


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def medir(sub):
    n = len(sub)
    out = {"n": n}
    for clave, campo in (("canonica", "en273"), ("ampliada_identificado", "identificado_ampliado"),
                         ("ampliada_llega_cribado", "llega_cribado_ampliado")):
        k = sum(1 for f in sub if f[campo])
        out[clave] = {"k": k, "n": n, "sensibilidad": round(k / n, 3) if n else None, "wilson95": wilson(k, n)}
    return out


res = {"fecha": "2026-11-14", "primarios_unicos": len(union),
       "en_ventana": len(filas), "miembros": sum(f["miembro"] for f in filas)}
for nombre, filtro in (("total", lambda f: True), ("QGS-E", lambda f: f["particion"] == "E"),
                       ("QGS-I", lambda f: f["particion"] == "I")):
    m = [f for f in filas if f["miembro"] and filtro(f)]
    res[nombre] = medir(m)
    res[nombre + "_sin_noCI1"] = medir([f for f in m if not f["noCI1"]])
aus = [f for f in filas if f["miembro"] and not f["en273"]]
res["ausentes_de_273"] = [{"doi": f["dois"][0] if f["dois"] else "", "titulo": f["titulo"][:120], "anio": f["anio"],
                           "particion": f["particion"], "revs": f["revs"], "via": f["via_cribado"],
                           "decision": f["decision"], "bola": f["bola_estado"], "sup": f["sup_estado"],
                           "facetas": "".join(x for x in "PVL" if f[x]), "con_resumen": f["con_resumen"],
                           "noCI1": f["noCI1"]} for f in aus]
guardar(res, os.path.join(ds, "sensibilidad.json"))
with open(os.path.join(ds, "sensibilidad_miembros.tsv"), "w", encoding="utf-8") as fh:
    cols = ["doi", "anio", "particion", "revs", "via_cribado", "decision", "miembro", "noCI1", "en273", "clave",
            "en41", "bola_estado", "sup_estado", "identificado_ampliado", "llega_cribado_ampliado", "P", "V", "L", "titulo"]
    fh.write("\t".join(cols) + "\n")
    for f in filas:
        row = dict(f, doi=f["dois"][0] if f["dois"] else "", revs=",".join(f["revs"]))
        fh.write("\t".join(str(row[c]) for c in cols) + "\n")
print(json.dumps({k: v for k, v in res.items() if k != "ausentes_de_273"}, ensure_ascii=False, indent=1))
for a in res["ausentes_de_273"]:
    print(a)
