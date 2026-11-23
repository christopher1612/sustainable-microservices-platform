"""Caja PRISMA 2020 de «identificación por otros métodos»: recuento y comprobación.

Recalcula, para la bola de nieve y la búsqueda suplementaria (enmienda E5), cada
cifra de la caja desde los datos de cada vía y falla si no coincide con lo que
declaran su `resumen.md` y su `datos/conteos.json`:

- identificados, duplicados y prefiltrados: estado de cada obra en `datos/candidatos.json`;
- cribados en título y resumen y excluidos por criterio: `datos/paquete_ids.json` y
  `datos/decisiones.tsv` (primer cribado; pasa = «incluir» o «frontera»), con la
  resolución de las discrepancias entre los dos cribados que los autores registran en la
  tabla «Resolución de las discrepancias» de `acuerdoCribado.md` (falla si alguna
  discrepancia de ese archivo no tiene resolución);
- recuperados y no recuperados: `textoCompleto.md`;
- evaluados, excluidos por criterio e incluidos: `elegibilidad-*.csv` de cada vía.

Después suma los incluidos por otros métodos a los dos escenarios de
`../elegibilidad/recuentos.json`, con y sin la ruta S-L de la búsqueda
suplementaria (cuya entrada en la caja deciden los autores, protocolo de esa vía §2).

Solo biblioteca estándar. Uso, desde cualquier carpeta:

    python3 documentacion/slr/sintesis/contarOtrasFuentes.py

Sale con código 1 si alguna cifra no cuadra.
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

SLR = Path(__file__).resolve().parent.parent
BN = SLR / "bolaDeNieve"
BS = SLR / "busquedaSuplementaria"
RECUENTOS = SLR / "elegibilidad" / "recuentos.json"

errores = []


def igual(nombre, calculado, esperado):
    if calculado != esperado:
        errores.append(f"{nombre}: calculado {calculado}, declarado {esperado}")


def en_resumen(ruta, patron, nombre):
    """Primer grupo numérico de la línea de resumen.md que casa con el patrón."""
    m = re.search(patron, ruta.read_text(encoding="utf-8"), re.M)
    if not m:
        errores.append(f"{ruta.name}: no se encontró la línea de «{nombre}»")
        return None
    return [int(g) for g in m.groups()]


def decisiones(ruta):
    out = {}
    with open(ruta, encoding="utf-8") as fh:
        for linea in fh:
            if linea.startswith("#") or not linea.strip():
                continue
            campos = linea.rstrip("\n").split("\t")
            out[campos[0]] = {"decision": campos[1], "criterio": campos[2]}
    return out


def adjudicar(decis, ruta):
    """Aplica a las decisiones del primer cribado la resolución de las discrepancias.

    Lee la tabla «## Resolución de las discrepancias» de `acuerdoCribado.md`
    (| id | clave | resolución | criterio | motivo |), con resolución «no pasa»,
    «pasa (incluir)» o «pasa (frontera)», y comprueba que cada discrepancia del archivo
    (encabezados «### <id> · ») tiene una y solo una."""
    texto = ruta.read_text(encoding="utf-8")
    nombre = f"{ruta.parent.name}/{ruta.name}"
    discrepancias = set(re.findall(r"^### (B[NS]\d{3}) · ", texto, re.M))
    m = re.search(r"^## Resolución de las discrepancias\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    resueltas = {}
    for linea in (m.group(1).splitlines() if m else []):
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if celdas and re.fullmatch(r"B[NS]\d{3}", celdas[0]):
            if celdas[0] in resueltas:
                errores.append(f"{nombre}: resolución repetida de {celdas[0]}")
            resueltas[celdas[0]] = (celdas[2], celdas[3])
    if sorted(discrepancias - set(resueltas)):
        errores.append(f"{nombre}: discrepancias sin resolución: {sorted(discrepancias - set(resueltas))}")
    if sorted(set(resueltas) - discrepancias):
        errores.append(f"{nombre}: resoluciones sin discrepancia: {sorted(set(resueltas) - discrepancias)}")
    out = dict(decis)
    for i, (resolucion, criterio) in resueltas.items():
        if i not in out:
            errores.append(f"{nombre}: {i} no está en decisiones.tsv")
            continue
        if resolucion == "no pasa":
            out[i] = {"decision": "excluir", "criterio": criterio}
            continue
        pm = re.fullmatch(r"pasa \((incluir|frontera)\)", resolucion)
        if not pm:
            errores.append(f"{nombre}: resolución no válida en {i}: {resolucion}")
            continue
        out[i] = {"decision": pm.group(1), "criterio": criterio}
    return out


def texto_completo(ruta):
    out = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| (B[NS]\d{3}) \|", linea)
        if m:
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            out[m.group(1)] = celdas[6]
    return out


def criterio_te(texto):
    """Código del criterio de exclusión a texto completo («CI4 (no se cumple)» → no-CI4)."""
    m = re.match(r"\s*(C[IE])(\d)", texto)
    if not m:
        return "sin código"
    return f"no-CI{m.group(2)}" if m.group(1) == "CI" else f"CE{m.group(2)}"


def elegibilidad(*rutas):
    filas = {}
    for ruta in rutas:
        for r in csv.DictReader(open(ruta, encoding="utf-8")):
            if r["id"] in filas:
                errores.append(f"{r['id']} aparece en dos archivos de elegibilidad")
            filas[r["id"]] = r
    return filas


def caja(nombre, candidatos, paquete, decis, tc, eleg, filtro=None):
    """Cuenta la caja de una vía (o de una ruta, si `filtro` selecciona sus obras)."""
    obras = [c for c in candidatos if filtro is None or filtro(c)]
    estados = Counter(c["estado"] for c in obras)
    ids_obras = {c["id"] for c in obras}
    por_id = {c["id"]: c for c in obras}
    cribados = [i for i, clave in paquete.items() if clave in ids_obras]
    a_cribado = {c["id"] for c in obras if c["estado"] == "a_cribado"}
    igual(f"{nombre}: cribados del paquete frente a estado a_cribado", len(cribados), len(a_cribado))
    faltan = [i for i in cribados if i not in decis]
    if faltan:
        errores.append(f"{nombre}: cribados sin decisión: {faltan}")
    pasan = sorted(i for i in cribados if decis[i]["decision"] in ("incluir", "frontera"))
    excluidos = [i for i in cribados if decis[i]["decision"] == "excluir"]
    otras = [i for i in cribados if decis[i]["decision"] not in ("incluir", "frontera", "excluir")]
    if otras:
        errores.append(f"{nombre}: decisiones desconocidas en {otras}")
    sin_tc = [i for i in pasan if i not in tc]
    if sin_tc:
        errores.append(f"{nombre}: pasan sin fila en textoCompleto.md: {sin_tc}")
    recuperados = sorted(i for i in pasan if tc.get(i, "").startswith("recuperado"))
    no_rec_url = [i for i in pasan if tc.get(i, "").startswith("identificado, no recuperado (hay")]
    no_rec = [i for i in pasan if tc.get(i, "") == "identificado, no recuperado"]
    igual(f"{nombre}: recuperados + no recuperados = pasan", len(recuperados) + len(no_rec_url) + len(no_rec), len(pasan))
    evaluados = sorted(i for i in eleg if i in pasan)
    igual(f"{nombre}: evaluados a texto completo = recuperados", evaluados, recuperados)
    incluidos = sorted(i for i in evaluados if eleg[i]["decision"] == "incluido")
    excl_te = [i for i in evaluados if eleg[i]["decision"] == "excluido"]
    igual(f"{nombre}: incluidos + excluidos = evaluados", len(incluidos) + len(excl_te), len(evaluados))
    return {
        "obras": len(obras),
        "estados": estados,
        "cribados": len(cribados),
        "sin_resumen": sum(1 for i in a_cribado if por_id[i].get("sin_resumen")),
        "excluidos_tr": len(excluidos),
        "criterios_tr": Counter(decis[i]["criterio"] for i in excluidos),
        "pasan": pasan,
        "pasan_incluir": sum(1 for i in pasan if decis[i]["decision"] == "incluir"),
        "recuperados": recuperados,
        "no_rec_url": len(no_rec_url),
        "no_rec": len(no_rec),
        "evaluados": evaluados,
        "excluidos_te": Counter(criterio_te(eleg[i]["criterio"]) for i in excl_te),
        "incluidos": incluidos,
    }


def bola():
    cand = json.load(open(BN / "datos" / "candidatos.json", encoding="utf-8"))
    paquete = json.load(open(BN / "datos" / "paquete_ids.json", encoding="utf-8"))
    conteos = json.load(open(BN / "datos" / "conteos.json", encoding="utf-8"))
    decis = adjudicar(decisiones(BN / "datos" / "decisiones.tsv"), BN / "acuerdoCribado.md")
    r = caja("bola de nieve", cand, paquete, decis,
             texto_completo(BN / "textoCompleto.md"), elegibilidad(BN / "elegibilidad-1.csv"))
    e = r["estados"]
    # Contra conteos.json (estado tras la resolución de referencias, bn03).
    tras = conteos["estado_tras_bn03"]
    igual("bola: obras únicas (conteos.json)", r["obras"], conteos["obras_unicas_sin_semillas"])
    for clave_c, clave_e in [("P1", "P1"), ("P4", "P4"), ("a_cribado", "a_cribado"), ("dup_corpus", "dup_corpus"),
                             ("P2", "P2"), ("P2_preprint", "P2_preprint"), ("P3", "P3"), ("dup_interno", "dup_interno")]:
        igual(f"bola: estado {clave_e} (conteos.json)", e.get(clave_e, 0), tras[clave_c])
    igual("bola: sin resumen (conteos.json)", r["sin_resumen"], conteos["a_cribado_sin_resumen_tras_bn03"])
    # Contra resumen.md.
    R = BN / "resumen.md"
    for patron, valor, nombre in [
        (r"^\| Obras únicas identificadas, sin las semillas \| (\d+) \|", [r["obras"]], "obras únicas"),
        (r"^\| Duplicados del corpus canónico \(ya en los 273\) \| (\d+) \|", [e["dup_corpus"]], "duplicados del corpus"),
        (r"^\| Duplicados internos .*\| (\d+) \|", [e["dup_interno"]], "duplicados internos"),
        (r"^\| Retirados por el prefiltro P1 .*\| (\d+) \|", [e["P1"]], "P1"),
        (r"^\| Retirados por P2 \(tipo.*\| (\d+) \|", [e["P2"]], "P2"),
        (r"^\| Retirados por P2-preprint .*\| (\d+) \|", [e["P2_preprint"]], "P2-preprint"),
        (r"^\| Retirados por P3 .*\| (\d+) \|", [e["P3"]], "P3"),
        (r"^\| Retirados por P4 .*\| (\d+) \|", [e["P4"]], "P4"),
        (r"^\| \*\*Cribados en título y resumen\*\* \| \*\*(\d+)\*\* \((\d+) sin resumen", [r["cribados"], r["sin_resumen"]], "cribados"),
        (r"^\| Excluidos en título y resumen \| (\d+) \|", [r["excluidos_tr"]], "excluidos"),
        (r"^\| \*\*Pasan a texto completo\*\* \(incluir (\d+), frontera (\d+)\) \| \*\*(\d+)\*\* \|",
         [r["pasan_incluir"], len(r["pasan"]) - r["pasan_incluir"], len(r["pasan"])], "pasan"),
        (r"^\| Recuperados en versión abierta \| (\d+) ", [len(r["recuperados"])], "recuperados"),
        (r"^\| Identificados, no recuperados \| (\d+) \|", [r["no_rec_url"] + r["no_rec"]], "no recuperados"),
    ]:
        decl = en_resumen(R, patron, nombre)
        if decl is not None:
            igual(f"bola: {nombre} (resumen.md)", valor, decl)
    texto = R.read_text(encoding="utf-8")
    m = re.search(r"^Exclusiones por criterio: (.+?) \(", texto, re.M)
    decl = {k: int(v) for k, v in re.findall(r"([\w-]+) (\d+)", m.group(1))} if m else {}
    igual("bola: exclusiones por criterio (resumen.md)", dict(r["criterios_tr"]), decl)
    return r


def suplementaria():
    cand = json.load(open(BS / "datos" / "candidatos.json", encoding="utf-8"))
    paquete = json.load(open(BS / "datos" / "paquete_ids.json", encoding="utf-8"))
    conteos = json.load(open(BS / "datos" / "conteos.json", encoding="utf-8"))
    decis = adjudicar(decisiones(BS / "datos" / "decisiones.tsv"), BS / "acuerdoCribado.md")
    tc = texto_completo(BS / "textoCompleto.md")
    eleg = elegibilidad(BS / "elegibilidad-1.csv", BS / "elegibilidad-2.csv")
    total = caja("suplementaria", cand, paquete, decis, tc, eleg)
    rutas = {}
    for ruta in ("PRINCIPAL", "S-L"):
        rutas[ruta] = caja(f"suplementaria {ruta}", cand, paquete, decis, tc, eleg,
                           filtro=lambda c, ruta=ruta: c["ruta"] == ruta)
        for estado, n in rutas[ruta]["estados"].items():
            igual(f"suplementaria {ruta}: estado {estado} (conteos.json)", n,
                  conteos["por_ruta_y_estado"].get(f"{ruta}|{estado}", 0))
    igual("suplementaria: obras únicas (conteos.json)", total["obras"], conteos["obras_unicas"])
    devueltos = conteos["devueltos_por_fuente"]
    registros = devueltos["openalex_PVL"] + devueltos["s2_PVL"] + devueltos["arxiv_PVL"] + (
        devueltos["openalex_PV"] - devueltos["openalex_PVL"])
    R = BS / "resumen.md"
    P, S = rutas["PRINCIPAL"], rutas["S-L"]
    for patron, valor, nombre in [
        (r"^\| Registros devueltos \|.*\| (\d+) \|$", [registros], "registros devueltos"),
        (r"^\| Registros únicos tras unir fuentes \| (\d+) \| (\d+) \| (\d+) \|", [P["obras"], S["obras"], total["obras"]], "únicos"),
        (r"^\| Duplicados del corpus canónico .*\| (\d+) \| (\d+) \| (\d+) \|",
         [P["estados"]["dup_corpus"], S["estados"]["dup_corpus"], total["estados"]["dup_corpus"]], "duplicados del corpus"),
        (r"^\| Duplicados de la bola de nieve .*\| (\d+) \| (\d+) \| (\d+) \|",
         [P["estados"]["dup_bola"], S["estados"]["dup_bola"], total["estados"]["dup_bola"]], "duplicados de la bola"),
        (r"^\| Retirados por P2 \(tipo.*\| (\d+) \| (\d+) \| (\d+) \|", [P["estados"]["P2"], S["estados"]["P2"], total["estados"]["P2"]], "P2"),
        (r"^\| Retirados por P2-preprint .*\| (\d+) \| (\d+) \| (\d+) \|",
         [P["estados"]["P2_preprint"], S["estados"]["P2_preprint"], total["estados"]["P2_preprint"]], "P2-preprint"),
        (r"^\| Retirados por P3 .*\| (\d+) \| (\d+) \| (\d+) \|", [P["estados"]["P3"], S["estados"]["P3"], total["estados"]["P3"]], "P3"),
        (r"^\| Retirados por P4 .*\| (\d+) \| (\d+) \| (\d+) \|", [P["estados"]["P4"], S["estados"]["P4"], total["estados"]["P4"]], "P4"),
        (r"^\| \*\*Cribados en título y resumen\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \((\d+) sin resumen",
         [P["cribados"], S["cribados"], total["cribados"], total["sin_resumen"]], "cribados"),
        (r"^\| Excluidos \| (\d+) \| (\d+) \| (\d+) \|", [P["excluidos_tr"], S["excluidos_tr"], total["excluidos_tr"]], "excluidos"),
        (r"^\| \*\*Pasan a texto completo\*\* \| \*\*(\d+)\*\* \(incluir (\d+), frontera (\d+)\) \| \*\*(\d+)\*\* \(incluir (\d+), frontera (\d+)\) \| \*\*(\d+)\*\* \|",
         [len(P["pasan"]), P["pasan_incluir"], len(P["pasan"]) - P["pasan_incluir"],
          len(S["pasan"]), S["pasan_incluir"], len(S["pasan"]) - S["pasan_incluir"], len(total["pasan"])], "pasan"),
        (r"^\| Recuperados en versión abierta \| \| \| (\d+) \|", [len(total["recuperados"])], "recuperados"),
        (r"^\| Identificados, no recuperados, con URL abierta .*\| (\d+) \|", [total["no_rec_url"]], "no recuperados con URL"),
        (r"^\| Identificados, no recuperados, sin versión abierta .*\| (\d+) \|", [total["no_rec"]], "no recuperados sin URL"),
    ]:
        decl = en_resumen(R, patron, nombre)
        if decl is not None:
            igual(f"suplementaria: {nombre} (resumen.md)", valor, decl)
    texto = R.read_text(encoding="utf-8")
    for ruta, rotulo in (("PRINCIPAL", "PRINCIPAL"), ("S-L", "S-L")):
        m = re.search(rf"{rotulo}: ((?:[\w-]+ \d+(?:, )?)+)\.", texto)
        decl = {k: int(v) for k, v in re.findall(r"([\w-]+) (\d+)", m.group(1))} if m else {}
        igual(f"suplementaria {ruta}: exclusiones por criterio (resumen.md)", dict(rutas[ruta]["criterios_tr"]), decl)
    return total, rutas


def fila(nombre, *valores):
    print("| " + nombre + " | " + " | ".join(str(v) for v in valores) + " |")


def main():
    b = bola()
    s, rutas = suplementaria()
    P, S = rutas["PRINCIPAL"], rutas["S-L"]
    # Los incluidos por otros métodos no pueden ser duplicados del corpus: el prefiltro los habría retirado.
    rec = json.load(open(RECUENTOS, encoding="utf-8"))
    i = rec["prisma_escenario_i_propuestas"]["estudios_incluidos"]
    ii = rec["prisma_escenario_ii_sin_exclusiones_de_previos"]["estudios_incluidos"]
    otros = len(b["incluidos"]) + len(s["incluidos"])
    sin_sl = len(b["incluidos"]) + len(P["incluidos"])

    def te(r):
        return ", ".join(f"{k} {v}" for k, v in sorted(r["excluidos_te"].items(), key=lambda x: (-x[1], x[0]))) or "—"

    print("Caja PRISMA de identificación por otros métodos (recalculada)\n")
    fila("Caja", "Bola de nieve", "Suplementaria PRINCIPAL", "Suplementaria S-L", "Suplementaria total")
    fila("---", "---:", "---:", "---:", "---:")
    fila("Obras identificadas (únicas)", b["obras"], P["obras"], S["obras"], s["obras"])
    fila("Duplicados del corpus de Scopus", b["estados"]["dup_corpus"], P["estados"]["dup_corpus"], S["estados"]["dup_corpus"], s["estados"]["dup_corpus"])
    fila("Duplicados internos o de la otra vía", b["estados"]["dup_interno"], P["estados"]["dup_bola"], S["estados"]["dup_bola"], s["estados"]["dup_bola"])
    pre = lambda r: sum(r["estados"].get(k, 0) for k in ("P1", "P2", "P2_preprint", "P3", "P4"))
    fila("Retirados por el prefiltro (P1–P4)", pre(b), pre(P), pre(S), pre(s))
    fila("Cribados en título y resumen", b["cribados"], P["cribados"], S["cribados"], s["cribados"])
    fila("— sin resumen abierto", b["sin_resumen"], P["sin_resumen"], S["sin_resumen"], s["sin_resumen"])
    fila("Excluidos en título y resumen", b["excluidos_tr"], P["excluidos_tr"], S["excluidos_tr"], s["excluidos_tr"])
    fila("Pasan (buscados a texto completo)", len(b["pasan"]), len(P["pasan"]), len(S["pasan"]), len(s["pasan"]))
    fila("Recuperados en versión abierta", len(b["recuperados"]), len(P["recuperados"]), len(S["recuperados"]), len(s["recuperados"]))
    fila("No recuperados", b["no_rec_url"] + b["no_rec"], P["no_rec_url"] + P["no_rec"], S["no_rec_url"] + S["no_rec"], s["no_rec_url"] + s["no_rec"])
    fila("— con URL abierta cuya descarga se rechazó", b["no_rec_url"], P["no_rec_url"], S["no_rec_url"], s["no_rec_url"])
    fila("Evaluados a texto completo", len(b["evaluados"]), len(P["evaluados"]), len(S["evaluados"]), len(s["evaluados"]))
    fila("Excluidos a texto completo", sum(b["excluidos_te"].values()), sum(P["excluidos_te"].values()), sum(S["excluidos_te"].values()), sum(s["excluidos_te"].values()))
    fila("— por criterio", te(b), te(P), te(S), te(s))
    fila("Incluidos", len(b["incluidos"]), len(P["incluidos"]), len(S["incluidos"]), len(s["incluidos"]))
    print()
    print("Incluidos por otros métodos:", ", ".join(b["incluidos"] + s["incluidos"]))
    print(f"Total de estudios incluidos: escenario (i) {i} + {otros} = {i + otros} "
          f"(sin la ruta S-L: {i + sin_sl}); escenario (ii) {ii} + {otros} = {ii + otros} (sin la ruta S-L: {ii + sin_sl}).")
    if errores:
        print("\nERRORES:")
        for e in errores:
            print(" -", e)
        sys.exit(1)
    print("\nTodas las cifras coinciden con resumen.md, conteos.json, acuerdoCribado.md (resoluciones), textoCompleto.md y los CSV de elegibilidad.")


if __name__ == "__main__":
    main()
