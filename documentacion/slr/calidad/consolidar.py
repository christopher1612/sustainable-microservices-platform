"""Tabla final de la evaluación de calidad: resultados.csv.

Lee todas las fichas de `evaluaciones/` (primera evaluación o evaluación única) y,
para los estudios de la muestra, las de `segundaEvaluacion/`. Para cada ficha:

1. recalcula rigor, metrología, global y banda desde los ítems y falla si no
   coinciden con lo que declara la ficha (instrumento §3, reglas 6–8);
2. si la ficha lleva sección «Normalización del …», aplica sus cambios, recalcula
   y falla si no coinciden con las líneas de puntuación normalizada;
3. comprueba que la lista de cambios de `reglasDeAplicacion.md` §3 coincide fila a
   fila con las secciones de normalización de las fichas, de la primera y de la
   segunda evaluación;
4. si la ficha de primera evaluación lleva sección «Conciliación del …», aplica sus
   valores encima de la normalización, recalcula y falla si no coinciden con las
   líneas de puntuación conciliada; y comprueba que cada entrada de
   `conciliacion.md` tiene valor conciliado y que ese valor es el que queda en la
   ficha de primera evaluación (instrumento §6.4: la puntuación definitiva es la
   conciliada donde la hay).

Añade la vía de identificación, el destino de elegibilidad y la versión leída. Para
los estudios del corpus de Scopus, el destino sale de `../elegibilidad/registro.csv`;
para los identificados por otros métodos (claves `BNnnn` y `BSnnn`), de los
`elegibilidad-*.csv` de `../bolaDeNieve/` y `../busquedaSuplementaria/`, y la ruta de
la búsqueda suplementaria (PRINCIPAL o S-L), de su `datos/candidatos.json`. Escribe `resultados.csv` (punto decimal y dos decimales; la
fracción exacta va en las columnas `*_fraccion`). Las columnas `*_def` dan la
puntuación definitiva (normalizada y, donde la hay, conciliada), que es la que usa la
síntesis. Sale con código 1 si algo no cuadra.

Uso: python3 consolidar.py
"""

import csv
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import fichas

CARPETA = Path(__file__).resolve().parent
REGISTRO = CARPETA.parent / "elegibilidad" / "registro.csv"
BOLA = CARPETA.parent / "bolaDeNieve"
SUPL = CARPETA.parent / "busquedaSuplementaria"
RE_CLAVE = r"(?:[A-Z0-9]{8}|B[NS]\d{3})"


def otras_vias():
    """Vía y destino de los candidatos de la bola de nieve y de la búsqueda suplementaria."""
    paquete = json.load(open(SUPL / "datos" / "paquete_ids.json", encoding="utf-8"))
    rutas = {c["id"]: c["ruta"] for c in json.load(open(SUPL / "datos" / "candidatos.json", encoding="utf-8"))}
    out = {}
    for carpeta in (BOLA, SUPL):
        for ruta in sorted(carpeta.glob("elegibilidad-*.csv")):
            for r in csv.DictReader(open(ruta, encoding="utf-8")):
                if r["id"].startswith("BN"):
                    via = "bola de nieve"
                else:
                    via = f"búsqueda suplementaria {rutas[paquete[r['id']]]}"
                destino = {"incluido": "incluido", "excluido": "excluido a texto completo"}.get(r["decision"], r["decision"])
                out[r["id"]] = {"via": via, "destino": destino}
    return out


def dec(fr):
    return "NA" if fr is None else f"{float(fr) + 1e-12:.2f}"


def frac(suma, n):
    return f"{float(suma):g}/{n}"


def version(pdf_leido):
    m = re.search(r"versión (publicada|preprint|no determinable)", pdf_leido)
    return m.group(1) if m else "sin dato"


def cambios_reglas():
    texto = (CARPETA / "reglasDeAplicacion.md").read_text(encoding="utf-8")
    filas = re.findall(
        r"^\| (primera|segunda) \| ([A-Z0-9]{8}) \| (TIPO|[GEPCRSM]\d) \| (\S+) \| (\S+) \| (R\d) \|$",
        texto,
        re.M,
    )
    out = {}
    for ev, clave, item, orig, norm, regla in filas:
        out.setdefault((ev, clave), []).append(
            {"item": item, "original": orig, "normalizado": norm, "regla": regla}
        )
    return out


def cotejar_norm(clave, decl, p, errores, etiqueta="normalizado"):
    def uno(nombre, m, valor, suma, n):
        if m is None:
            errores.append(f"{clave}: falta la línea de {nombre} ({etiqueta})")
            return
        if m.group(1) != fichas.dos_decimales(valor):
            errores.append(f"{clave} {nombre} {etiqueta}: declara {m.group(1)}, calculado {fichas.dos_decimales(valor)}")
        if fichas.num(m.group(2)) != suma or int(m.group(3)) != n:
            errores.append(f"{clave} {nombre} {etiqueta}: declara ({m.group(2)} / {m.group(3)}), calculado ({suma} / {n})")

    uno("rigor", decl.get("rigor"), p["rigor"], p["suma_rigor"], p["n_rigor"])
    if p["metrologia"] is None:
        m = decl.get("metrologia")
        if m is None or m.group(1) != "NA":
            errores.append(f"{clave}: metrología ({etiqueta}) debería ser NA")
    else:
        uno("metrología", decl.get("metrologia"), p["metrologia"], p["suma_m"], p["n_m"])
    uno("global", decl.get("global"), p["global"], p["suma_rigor"] + p["suma_m"], p["n_rigor"] + p["n_m"])
    g = decl.get("global")
    if g and g.group(4) != fichas.banda(p["global"]):
        errores.append(f"{clave}: banda ({etiqueta}) {g.group(4)}, calculada {fichas.banda(p['global'])}")


def entradas_conciliacion():
    """Entradas de conciliacion.md: {(clave, ítem): {primera, segunda, conciliado, motivo}}."""
    texto = (CARPETA / "conciliacion.md").read_text(encoding="utf-8")
    out = {}
    bloques = re.split(r"^### \d+\. ", texto, flags=re.M)[1:]
    for b in bloques:
        cab = re.match(r"`([A-Z0-9]{8})` · ([GEPCRSM]\d)", b)
        prim = re.search(r"^- Primera evaluación: \*\*(\S+)\*\*", b, re.M)
        seg = re.search(r"^- Segunda evaluación: \*\*(\S+)\*\*", b, re.M)
        conc = re.search(r"^- Valor conciliado: ?(.*)$", b, re.M)
        mot = re.search(r"^- Motivo: ?(.*)$", b, re.M)
        out[(cab.group(1), cab.group(2))] = {
            "primera": prim.group(1), "segunda": seg.group(1),
            "conciliado": conc.group(1).strip().strip("*") if conc else "",
            "motivo": mot.group(1).strip() if mot else "",
        }
    return out


def evaluar(ruta, errores):
    f = fichas.leer(ruta)
    errores.extend(fichas.comprobar(f))
    resp = fichas.respuestas(f)
    p0 = fichas.puntuar(f["tipo"], f["bloque_m"], resp)
    cambios = f["normalizacion"]
    tipo_n, resp_n = f["tipo"], resp
    if cambios:
        try:
            tipo_n, resp_n = fichas.normalizar(f["tipo"], f["bloque_m"], resp, cambios)
        except ValueError as e:
            errores.append(f"{f['clave']}: {e}")
    pn = fichas.puntuar(tipo_n, f["bloque_m"], resp_n)
    if f["normalizacion"]:
        cotejar_norm(f["clave"], f["declarado_norm"], pn, errores)
    resp_d, pd = resp_n, pn
    if f["conciliacion"]:
        try:
            resp_d = fichas.conciliar(resp_n, f["conciliacion"])
        except ValueError as e:
            errores.append(f"{f['clave']}: {e}")
        pd = fichas.puntuar(tipo_n, f["bloque_m"], resp_d)
        cotejar_norm(f["clave"], f["declarado_conc"], pd, errores, "conciliado")
    return {"ficha": f, "p0": p0, "tipo_n": tipo_n, "pn": pn, "normalizada": bool(cambios),
            "resp": resp, "resp_d": resp_d, "pd": pd}


def cotejar_reglas(ev, clave, f, externos, errores):
    """La lista de reglasDeAplicacion.md §3 debe coincidir con la sección de normalización de la ficha."""
    en_reglas = [(c["item"], c["original"], c["normalizado"], c["regla"]) for c in externos.get((ev, clave), [])]
    en_ficha = [(c["item"], c["original"], c["normalizado"], c["regla"]) for c in f["normalizacion"]]
    if en_reglas != en_ficha:
        errores.append(f"{clave} ({ev}): los cambios de reglasDeAplicacion.md {en_reglas} no coinciden con la ficha {en_ficha}")


def main():
    errores = []
    externos = cambios_reglas()
    registro = {r["clave"]: r for r in csv.DictReader(open(REGISTRO, encoding="utf-8"))}
    otras = otras_vias()
    muestra = re.findall(
        r"^- `([A-Z0-9]{8})`", (CARPETA / "muestraSegundaEvaluacion.md").read_text(encoding="utf-8"), re.M
    )

    filas = []
    rutas = sorted(p for p in (CARPETA / "evaluaciones").glob("*.md") if re.fullmatch(RE_CLAVE + r"\.md", p.name))
    conc = entradas_conciliacion()
    for ruta in rutas:
        r1 = evaluar(ruta, errores)
        f, p0, tipo_n, pn, normalizada = r1["ficha"], r1["p0"], r1["tipo_n"], r1["pn"], r1["normalizada"]
        pd = r1["pd"]
        clave = f["clave"]
        cotejar_reglas("primera", clave, f, externos, errores)
        if f["conciliacion"] and clave not in muestra:
            errores.append(f"{clave}: tiene sección de conciliación pero no está en la muestra")
        if clave in otras:
            via, destino = otras[clave]["via"], otras[clave]["destino"]
        else:
            via, destino = "Scopus", registro.get(clave, {}).get("destino", "no está en el registro")
        if clave in otras and destino != "incluido":
            errores.append(f"{clave}: tiene ficha de calidad pero su destino es «{destino}»")
        fila = {
            "clave": clave,
            "via": via,
            "destino_elegibilidad": destino,
            "version_leida": version(f["pdf_leido"]),
            "tipo": f["tipo"],
            "bloque_m": f["bloque_m"],
            "rigor": dec(p0["rigor"]),
            "metrologia": dec(p0["metrologia"]),
            "global": dec(p0["global"]),
            "global_fraccion": frac(p0["suma_rigor"] + p0["suma_m"], p0["n_rigor"] + p0["n_m"]),
            "banda": fichas.banda(p0["global"]),
            "normalizada": "sí" if normalizada else "no",
            "tipo_norm": tipo_n,
            "rigor_norm": dec(pn["rigor"]),
            "metrologia_norm": dec(pn["metrologia"]),
            "global_norm": dec(pn["global"]),
            "global_norm_fraccion": frac(pn["suma_rigor"] + pn["suma_m"], pn["n_rigor"] + pn["n_m"]),
            "banda_norm": fichas.banda(pn["global"]),
            "conciliada": "sí" if f["conciliacion"] else "no",
            "rigor_def": dec(pd["rigor"]),
            "metrologia_def": dec(pd["metrologia"]),
            "global_def": dec(pd["global"]),
            "global_def_fraccion": frac(pd["suma_rigor"] + pd["suma_m"], pd["n_rigor"] + pd["n_m"]),
            "banda_def": fichas.banda(pd["global"]),
        }
        seg = {k: "" for k in ("tipo_2a", "rigor_2a", "metrologia_2a", "global_2a", "banda_2a",
                               "rigor_2a_norm", "metrologia_2a_norm", "global_2a_norm", "banda_2a_norm")}
        if clave in muestra:
            ruta2 = CARPETA / "segundaEvaluacion" / f"{clave}.md"
            r2 = evaluar(ruta2, errores)
            f2, q0, qn = r2["ficha"], r2["p0"], r2["pn"]
            cotejar_reglas("segunda", clave, f2, externos, errores)
            if f2["conciliacion"]:
                errores.append(f"{clave}: la conciliación va en la ficha de primera evaluación, no en la segunda")
            # Cada entrada de conciliacion.md: valores de partida, valor conciliado y su reflejo en la ficha.
            filas_c = {c["item"]: c for c in f["conciliacion"]}
            for (cc, item), e in conc.items():
                if cc != clave:
                    continue
                if e["primera"] != r1["resp"].get(item, "NA") or e["segunda"] != r2["resp"].get(item, "NA"):
                    errores.append(f"conciliacion.md {clave} {item}: valores de partida que no son los de las fichas")
                if e["conciliado"] not in ("Sí", "Parcial", "No", "NA"):
                    errores.append(f"conciliacion.md {clave} {item}: sin valor conciliado")
                    continue
                if not e["motivo"]:
                    errores.append(f"conciliacion.md {clave} {item}: sin motivo")
                if r1["resp_d"].get(item, "NA") != e["conciliado"]:
                    errores.append(f"{clave} {item}: conciliado {e['conciliado']} en conciliacion.md y "
                                   f"{r1['resp_d'].get(item, 'NA')} en la ficha de primera evaluación")
                if item in filas_c and (filas_c[item]["segunda"] != e["segunda"]
                                        or filas_c[item]["conciliado"] != e["conciliado"]):
                    errores.append(f"{clave} {item}: la sección de conciliación de la ficha no coincide con conciliacion.md")
            for item in filas_c:
                if (clave, item) not in conc:
                    errores.append(f"{clave} {item}: conciliado en la ficha sin entrada en conciliacion.md")
            seg = {
                "tipo_2a": f2["tipo"],
                "rigor_2a": dec(q0["rigor"]),
                "metrologia_2a": dec(q0["metrologia"]),
                "global_2a": dec(q0["global"]),
                "banda_2a": fichas.banda(q0["global"]),
                "rigor_2a_norm": dec(qn["rigor"]),
                "metrologia_2a_norm": dec(qn["metrologia"]),
                "global_2a_norm": dec(qn["global"]),
                "banda_2a_norm": fichas.banda(qn["global"]),
            }
        fila.update(seg)
        filas.append(fila)

    claves = {f["clave"] for f in filas}
    for (ev, clave) in externos:
        if clave not in claves or (ev == "segunda" and clave not in muestra):
            errores.append(f"reglasDeAplicacion.md: cambio de {ev} para {clave}, que no tiene ficha")
    sin_ficha = sorted(c for c, o in otras.items() if o["destino"] == "incluido" and c not in claves)
    if sin_ficha:
        errores.append(f"incluidos por otros métodos sin ficha de calidad: {sin_ficha}")
    faltan = [m for m in muestra if m not in claves]
    if faltan:
        errores.append(f"estudios de la muestra sin ficha de primera evaluación: {faltan}")

    with open(CARPETA / "resultados.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(filas)

    print(f"{len(filas)} estudios; {sum(f['normalizada'] == 'sí' for f in filas)} con normalización; "
          f"{sum(f['banda'] != f['banda_norm'] for f in filas)} cambian de banda al normalizar; "
          f"{sum(f['conciliada'] == 'sí' for f in filas)} con conciliación; "
          f"{sum(f['banda_norm'] != f['banda_def'] for f in filas)} cambian de banda al conciliar")
    if errores:
        print("ERRORES:")
        for e in errores:
            print(" -", e)
        sys.exit(1)
    print("Aritmética correcta en todas las fichas.")


if __name__ == "__main__":
    main()
