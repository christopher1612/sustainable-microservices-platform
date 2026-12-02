#!/usr/bin/env python3
"""Comprueba que las cifras de la revisión que usa el manuscrito coinciden con sus fuentes.

Lee las macros de ``tesis/cifras-revision.tex`` y recalcula cada una a partir de los archivos de
``documentacion/slr/`` (y del protocolo), sin escribir nada. Termina con código 1 si alguna macro no
coincide, si alguna macro no tiene comprobación o si alguna comprobación no tiene macro. Comprueba
además que todos los estudios incluidos estén citados en la tabla del anexo F y que la tabla de
síntesis del capítulo 2 contenga exactamente los estudios que selecciona la regla de
``metodo.md`` §6.

Uso, desde la raíz del repositorio::

    python3 documentacion/slr/sintesis/comprobarCifrasManuscrito.py

Solo usa la biblioteca estándar.
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
SLR = RAIZ / "documentacion" / "slr"
TESIS = RAIZ / "tesis"


def leer(ruta):
    return (RAIZ / ruta).read_text(encoding="utf-8")


def coma(x, dec=3):
    return f"{x:.{dec}f}".replace(".", ",")


def buscar(patron, texto, grupo=1, flags=0):
    m = re.search(patron, texto, flags)
    if not m:
        raise ValueError(f"patrón no encontrado: {patron}")
    return m.group(grupo)


def macros_manuscrito():
    texto = (TESIS / "cifras-revision.tex").read_text(encoding="utf-8")
    pares = re.findall(r"\\newcommand\{\\(Rev[A-Za-z]+)\}\{([^}]*)\}", texto)
    return {k: v.replace("$-$", "-") for k, v in pares}


# --- Fuentes -----------------------------------------------------------------------------------

def fuentes():
    f = {}
    f["protocolo"] = leer("documentacion/protocoloRevisionSistematica.md")
    f["recuentos"] = json.loads(leer("documentacion/slr/elegibilidad/recuentos.json"))
    f["registro"] = list(csv.DictReader(open(SLR / "elegibilidad" / "registro.csv", encoding="utf-8")))
    f["kappa"] = leer("documentacion/slr/segundoCribado/resultados.md")
    f["kappaBN"] = leer("documentacion/slr/bolaDeNieve/acuerdoCribado.md")
    f["kappaBS"] = leer("documentacion/slr/busquedaSuplementaria/acuerdoCribado.md")
    f["contab"] = leer("documentacion/slr/sintesis/contabilidadPrisma.md")
    f["metodo"] = leer("documentacion/slr/sintesis/metodo.md")
    f["hallazgos"] = leer("documentacion/slr/sintesis/hallazgos.md")
    f["calidad"] = list(csv.DictReader(open(SLR / "calidad" / "resultados.csv", encoding="utf-8")))
    f["acuerdoCal"] = leer("documentacion/slr/calidad/acuerdo.md")
    f["resumenCal"] = leer("documentacion/slr/calidad/resumen.md")
    f["bnResumen"] = leer("documentacion/slr/bolaDeNieve/resumen.md")
    f["bsResumen"] = leer("documentacion/slr/busquedaSuplementaria/resumen.md")
    f["sens"] = json.loads(leer("documentacion/slr/busquedaSuplementaria/datos/sensibilidad.json"))
    f["sensMd"] = leer("documentacion/slr/busquedaSuplementaria/sensibilidad.md")
    f["odea"] = json.loads(leer(
        "documentacion/slr/busquedaSuplementaria/datos/competidoras_odea2026_primarios.json"))
    f["calib"] = leer("documentacion/slr/cribadoMuestra30.md")
    f["eleReadme"] = leer("documentacion/slr/elegibilidad/README.md")
    f["slrReadme"] = leer("documentacion/slr/README.md")
    return f


def fila_contab(texto, etiqueta):
    """Columnas numéricas de una fila de la tabla de otros métodos de contabilidadPrisma.md §3."""
    for linea in texto.splitlines():
        if linea.startswith("| ") and etiqueta in linea.split("|")[1]:
            celdas = [c.strip().strip("*") for c in linea.strip().strip("|").split("|")[1:]]
            return [int(c) for c in celdas]
    raise ValueError(f"fila no encontrada en contabilidadPrisma.md: {etiqueta}")


def tabla_metodo(texto):
    """Filas de las tablas de metodo.md §5.1 (corpus) y §5.3 (otras fuentes)."""
    sec51 = texto.split("### 5.1.")[1].split("### 5.2.")[0]
    sec53 = texto.split("### 5.3.")[1].split("## 6.")[0]
    corpus, otras = {}, {}
    for linea in sec51.splitlines():
        m = re.match(r"\| `(\w+)` \|(.*)\|\s*$", linea)
        if m:
            c = [x.strip() for x in m.group(2).split("|")]
            corpus[m.group(1)] = dict(clase=c[0], p=c[1:4], do=c[4], linea=c[5])
    for linea in sec53.splitlines():
        m = re.match(r"\| `(\w+)` \|(.*)\|\s*$", linea)
        if m:
            c = [x.strip() for x in m.group(2).split("|")]
            otras[m.group(1)] = dict(via=c[0], clase=c[1], p=c[2:5], do=c[5], linea=c[6])
    return corpus, otras


def kappa_md(texto, medida):
    return buscar(rf"\| {re.escape(medida)} \| ([^|]+) \|", texto).strip()


# --- Cálculo de cada cifra ---------------------------------------------------------------------

def esperadas(f):
    e = {}
    pr = f["recuentos"]["prisma_escenario_i_propuestas"]
    pr2 = f["recuentos"]["prisma_escenario_ii_sin_exclusiones_de_previos"]
    prot = f["protocolo"]

    # Identificación (protocolo).
    e["RevFechaBusqueda"] = ("protocolo §12", "18 de octubre de 2026"
                             if "| Fecha de registro | 2026-10-18 |" in prot else "?")
    e["RevPilotoUno"] = ("protocolo §4.2", buscar(r"\| 1 \| Población = .*?\| (\d+) \|", prot))
    e["RevIdentificados"] = ("recuentos.json", str(pr["identificados_scopus"]))
    e["RevRetiradosTipo"] = ("recuentos.json", str(pr["eliminados_antes_del_cribado_tipo_documental"]))
    e["RevRetiradosResena"] = ("protocolo §5", buscar(r"Salieron (\d+) Conference review", prot))
    e["RevRetiradosCarta"] = ("protocolo §5", buscar(r"Conference review \(`cr`\) y (\d+) Letter", prot))
    e["RevCribados"] = ("recuentos.json", str(pr["registros_cribados"]))
    e["RevPilotoMuestra"] = ("protocolo §4.3", buscar(r"inspeccionaron (\d+) registros", prot))
    e["RevPilotoUtiles"] = ("protocolo §4.3", buscar(r"\| Útiles para atributo[^|]*\| (\d+) \|", prot))
    e["RevPilotoFrontera"] = ("protocolo §4.3", buscar(r"\| Frontera operacional \| (\d+) \|", prot))
    e["RevPilotoRuido"] = ("protocolo §4.3", buscar(r"\| Ruido excluible[^|]*\| (\d+) \|", prot))

    # Cribado de título y resumen.
    d = pr["desglose_titulo_resumen"]
    e["RevExcluidosTA"] = ("recuentos.json", str(pr["excluidos_titulo_resumen"]))
    e["RevExclTASinCodigo"] = ("recuentos.json", str(d["no registrado"]))
    e["RevExclTACEtres"] = ("recuentos.json", str(d["CE3"]))
    e["RevExclTACEcuatro"] = ("recuentos.json", str(d.get("CE4", 0)))
    e["RevExclTANoCIcuatro"] = ("recuentos.json", str(d["no-CI4"]))
    e["RevExclTACEseis"] = ("recuentos.json", str(d["CE6"]))
    e["RevExclTACEdos"] = ("recuentos.json", str(d["CE2"]))
    e["RevExclTANoCItres"] = ("recuentos.json", str(d["no-CI3"]))
    e["RevExclTACEcinco"] = ("recuentos.json", str(d["CE5"]))
    pc = f["recuentos"]["primer_cribado"]
    e["RevPasanTA"] = ("recuentos.json (primer cribado)", str(pc["pasan"]))
    e["RevExcluidosTAPrimero"] = ("recuentos.json (primer cribado)", str(pc["excluidos"]))
    e["RevExclTAPrimeroSinCodigo"] = ("recuentos.json (primer cribado)", str(pc["desglose"]["no registrado"]))
    sc = f["recuentos"]["segundo_cribado"]
    e["RevAdjPasan"] = ("recuentos.json (adjudicación)", str(len(sc["adjudicacion_pasan"])))
    e["RevAdjSalen"] = ("recuentos.json (adjudicación)", str(len(sc["adjudicacion_salen_de_los_118"])))
    m = re.search(r"Acuerdo de decisión: (\d+) de (\d+)", f["calib"])
    e["RevCalibracionAcuerdo"] = ("cribadoMuestra30.md", m.group(1))
    e["RevCalibracionN"] = ("cribadoMuestra30.md", m.group(2))

    # Segundo cribado.
    k = f["kappa"]
    e["RevKappa"] = ("segundoCribado/resultados.md", kappa_md(k, "Kappa de Cohen"))
    ic = re.search(r"\[(\d,\d+); (\d,\d+)\]", k)
    e["RevKappaInf"] = ("segundoCribado/resultados.md", ic.group(1))
    e["RevKappaSup"] = ("segundoCribado/resultados.md", ic.group(2))
    e["RevAcuerdoObs"] = ("segundoCribado/resultados.md", kappa_md(k, "Acuerdo observado"))
    e["RevAcuerdoPos"] = ("segundoCribado/resultados.md", kappa_md(k, "Acuerdo positivo, 2a/(2a+b+c)"))
    e["RevAcuerdoNeg"] = ("segundoCribado/resultados.md", kappa_md(k, "Acuerdo negativo, 2d/(2d+b+c)"))
    e["RevPABAK"] = ("segundoCribado/resultados.md", kappa_md(k, "PABAK, 2·Po − 1"))
    a, b = map(int, re.search(r"\*\*Primero: pasa\*\* \| (\d+) \| (\d+) \|", k).groups())
    c, dd = map(int, re.search(r"\*\*Primero: no pasa\*\* \| (\d+) \| (\d+) \|", k).groups())
    e["RevDosPasan"] = ("segundoCribado/resultados.md", str(a))
    e["RevPrimeroSolo"] = ("segundoCribado/resultados.md", str(b))
    e["RevSegundoSolo"] = ("segundoCribado/resultados.md", str(c))
    e["RevDosExcluyen"] = ("segundoCribado/resultados.md", str(dd))
    e["RevSegundoPasaTotal"] = ("segundoCribado/resultados.md", str(a + c))
    e["RevSegundoExcluyeTotal"] = ("segundoCribado/resultados.md", str(b + dd))
    e["RevDiscrepancias"] = ("segundoCribado/resultados.md", kappa_md(k, "Discrepancias (b + c)"))
    paquetes = [float(x.replace(",", ".")) for x in
                re.findall(r"^\| (?:calibracion|ola\d-[AB]) \|(?:[^|]*\|){6} ([\d,]+) \|", k, re.M)]
    e["RevKappaPaqueteMin"] = ("segundoCribado/resultados.md", coma(min(paquetes)))
    e["RevKappaPaqueteMax"] = ("segundoCribado/resultados.md", coma(max(paquetes)))
    e["RevCodigoComparables"] = ("segundoCribado/resultados.md", kappa_md(k, "Registros comparables"))
    e["RevCodigoIguales"] = ("segundoCribado/resultados.md", kappa_md(k, "Mismo código"))
    e["RevCodigoKappa"] = ("segundoCribado/resultados.md", kappa_md(k, "Kappa de Cohen (nominal)"))
    e["RevMuestraAcuerdos"] = ("documentacion/slr/README.md §4",
                               buscar(r"`segundoCribado/muestraAcuerdos.md`: (\d+) de \d+ acuerdos",
                                      f["slrReadme"]))

    # Elegibilidad.
    de = pr["desglose_exclusiones"]
    e["RevBuscados"] = ("recuentos.json", str(pr["informes_buscados"]))
    e["RevNoRecuperados"] = ("recuentos.json", str(pr["informes_no_recuperados"]))
    ct = f["contab"]
    m = re.search(r"Motivos de los (\d+) no recuperados[^:]*: (\d+) del lote 3.*?\n?.*?(\d+) con versión "
                  r"abierta tras un control.*?y (\d+) de los lotes 1 y 2", ct, re.S)
    e["RevNoRecLoteTres"] = ("contabilidadPrisma.md §2", m.group(2))
    e["RevNoRecAcceso"] = ("contabilidadPrisma.md §2", m.group(3))
    e["RevNoRecPago"] = ("contabilidadPrisma.md §2", m.group(4))
    e["RevEvaluados"] = ("recuentos.json", str(pr["informes_evaluados"]))
    e["RevExcluidosTC"] = ("recuentos.json", str(pr["informes_excluidos_por_criterio"]))
    e["RevExclTCNoCItres"] = ("recuentos.json", str(de["no-CI3"]))
    e["RevExclTCCEcuatro"] = ("recuentos.json", str(de["CE4"]))
    e["RevExclTCNoCIcuatro"] = ("recuentos.json", str(de["no-CI4"]))
    e["RevExclTCCEuno"] = ("recuentos.json", str(de["CE1"]))
    e["RevExclTCCEcinco"] = ("recuentos.json", str(de["CE5"]))
    e["RevDuplicados"] = ("recuentos.json", str(pr["informes_duplicados_ce7"]))
    e["RevIncluidosCorpus"] = ("recuentos.json", str(pr["estudios_incluidos"]))
    e["RevInformesIncluidos"] = ("recuentos.json", str(pr["informes_de_estudios_incluidos"]))
    e["RevIncluidosPrevios"] = ("recuentos.json", str(f["recuentos"]["previos_incluidos_46"]["incluido"]))
    e["RevIncluidosLoteTres"] = ("recuentos.json",
                                 str(f["recuentos"]["lote3_64_sin_los_3_ya_incluidos"]["incluido"]))
    previos = f["recuentos"]["previos_incluidos_46"]
    salen_previos = sum(v for k, v in previos.items() if k != "incluido")
    e["RevExclPrevios"] = ("recuentos.json", str(salen_previos))
    numeros = {9: "Nueve", 10: "Diez", 8: "Ocho", 11: "Once", 12: "Doce", 7: "Siete"}
    e["RevExclPreviosTexto"] = ("recuentos.json (en letra)", numeros.get(salen_previos, "?"))
    e["RevPreviosCuarentaYUno"] = ("elegibilidad/README.md §2",
                                   buscar(r"\| Evaluados a texto completo y con ficha admitida \| (\d+)",
                                          f["eleReadme"]))
    e["RevArmonizados"] = ("recuentos.json", str(f["recuentos"]["armonizados"]))
    e["RevIncluidosCorpusAlt"] = ("recuentos.json (ii)", str(pr2["estudios_incluidos"]))
    e["RevExcluidosTCAlt"] = ("recuentos.json (ii)", str(pr2["informes_excluidos_por_criterio"]))

    # Otros métodos (contabilidadPrisma.md §3: bola, principal, S-L, suplementaria total).
    idt = fila_contab(ct, "Obras identificadas")
    dupc = fila_contab(ct, "Duplicados del corpus de Scopus")
    dupi = fila_contab(ct, "Duplicados internos")
    pref = fila_contab(ct, "Retirados por el prefiltro")
    crib = fila_contab(ct, "Cribados en título y resumen")
    sinr = fila_contab(ct, "sin resumen en ninguna fuente abierta")
    exta = fila_contab(ct, "Excluidos en título y resumen")
    pasa = fila_contab(ct, "Pasan (informes buscados")
    norec = fila_contab(ct, "No recuperados")
    url = fila_contab(ct, "con URL abierta cuya descarga")
    ev = fila_contab(ct, "Evaluados a texto completo")
    extc = fila_contab(ct, "Excluidos a texto completo")
    inc = fila_contab(ct, "Incluidos")
    fuente3 = "contabilidadPrisma.md §3"
    e["RevBNSemillas"] = ("bolaDeNieve/resumen.md §1", buscar(r"\| Semillas \| (\d+) \|", f["bnResumen"]))
    e["RevBNEnlaces"] = ("bolaDeNieve/resumen.md §1",
                         buscar(r"\| Enlaces de cita obtenidos[^|]*\| (\d+) \|", f["bnResumen"]))
    e["RevBNIdentificadas"] = (fuente3, str(idt[0]))
    e["RevBNDupCorpus"] = (fuente3, str(dupc[0]))
    e["RevBNDupInternos"] = (fuente3, str(dupi[0]))
    e["RevBNPrefiltro"] = (fuente3, str(pref[0]))
    e["RevBNCribados"] = (fuente3, str(crib[0]))
    e["RevBNSinResumen"] = (fuente3, str(sinr[0]))
    e["RevBNExcluidosTA"] = (fuente3, str(exta[0]))
    e["RevBNPasan"] = (fuente3, str(pasa[0]))
    e["RevBNNoRecuperados"] = (fuente3, str(norec[0]))
    e["RevBNEvaluados"] = (fuente3, str(ev[0]))
    e["RevBNExcluidosTC"] = (fuente3, str(extc[0]))
    e["RevBNIncluidos"] = (fuente3, str(inc[0]))
    e["RevBNKappa"] = ("bolaDeNieve/acuerdoCribado.md", kappa_md(f["kappaBN"], "Kappa de Cohen"))
    e["RevBNDiscrepancias"] = ("bolaDeNieve/acuerdoCribado.md", kappa_md(f["kappaBN"], "Discrepancias (b + c)"))
    e["RevBNReferenciasNivelDos"] = ("bolaDeNieve/resumen.md §4",
                                     buscar(r"y (\d+) a obras únicas no vistas", f["bnResumen"]))
    bs = f["bsResumen"]
    e["RevBSDevueltos"] = ("busquedaSuplementaria/resumen.md §1",
                           buscar(r"\| Registros devueltos \|[^|]*\|[^|]*\| (\d+) \|", bs))
    e["RevBSIdentificadas"] = (fuente3, str(idt[3]))
    e["RevBSIdentPrincipal"] = (fuente3, str(idt[1]))
    e["RevBSIdentSL"] = (fuente3, str(idt[2]))
    e["RevBSDupCorpus"] = (fuente3, str(dupc[3]))
    e["RevBSDupBola"] = (fuente3, str(dupi[3]))
    e["RevBSPrefiltro"] = (fuente3, str(pref[3]))
    e["RevBSCribados"] = (fuente3, str(crib[3]))
    e["RevBSCribPrincipal"] = (fuente3, str(crib[1]))
    e["RevBSCribSL"] = (fuente3, str(crib[2]))
    e["RevBSSinResumen"] = (fuente3, str(sinr[3]))
    e["RevBSExcluidosTA"] = (fuente3, str(exta[3]))
    e["RevBSPasan"] = (fuente3, str(pasa[3]))
    e["RevBSPasanPrincipal"] = (fuente3, str(pasa[1]))
    e["RevBSPasanSL"] = (fuente3, str(pasa[2]))
    e["RevBSNoRecuperados"] = (fuente3, str(norec[3]))
    e["RevBSEvaluados"] = (fuente3, str(ev[3]))
    e["RevBSExcluidosTC"] = (fuente3, str(extc[3]))
    e["RevBSIncluidos"] = (fuente3, str(inc[3]))
    e["RevBSIncPrincipal"] = (fuente3, str(inc[1]))
    e["RevBSIncSL"] = (fuente3, str(inc[2]))
    e["RevBSKappa"] = ("busquedaSuplementaria/acuerdoCribado.md", kappa_md(f["kappaBS"], "Kappa de Cohen"))
    e["RevBSDiscrepancias"] = ("busquedaSuplementaria/acuerdoCribado.md",
                               kappa_md(f["kappaBS"], "Discrepancias (b + c)"))
    m = re.search(r"reencuentran (\d+) de los 273 registros del corpus \((\d+) %\)", bs)
    e["RevBSCobertura"] = ("busquedaSuplementaria/resumen.md §1", m.group(1))
    e["RevBSCoberturaPct"] = ("busquedaSuplementaria/resumen.md §1", m.group(2))
    e["RevOtrasNoRecURL"] = (fuente3, str(url[0] + url[3]))
    e["RevOtrasNoRecTotal"] = (fuente3, str(norec[0] + norec[3]))
    e["RevOtrasPasanTotal"] = (fuente3, str(pasa[0] + pasa[3]))
    e["RevOtrasIdentificadas"] = (fuente3, str(idt[0] + idt[3]))
    e["RevOtrasDupCorpus"] = (fuente3, str(dupc[0] + dupc[3]))
    e["RevOtrasDupInternos"] = (fuente3, str(dupi[0] + dupi[3]))
    e["RevOtrasPrefiltro"] = (fuente3, str(pref[0] + pref[3]))
    e["RevOtrasCribados"] = (fuente3, str(crib[0] + crib[3]))
    e["RevOtrasSinResumen"] = (fuente3, str(sinr[0] + sinr[3]))
    e["RevOtrasExcluidosTA"] = (fuente3, str(exta[0] + exta[3]))
    e["RevOtrasEvaluados"] = (fuente3, str(ev[0] + ev[3]))
    e["RevOtrasExcluidosTC"] = (fuente3, str(extc[0] + extc[3]))
    # Criterios de las exclusiones de otras vías, desde los CSV de elegibilidad.
    crit = Counter()
    for ruta in ["bolaDeNieve/elegibilidad-1.csv", "busquedaSuplementaria/elegibilidad-1.csv",
                 "busquedaSuplementaria/elegibilidad-2.csv"]:
        for r in csv.DictReader(open(SLR / ruta, encoding="utf-8")):
            if r["decision"] == "excluido":
                c0 = r["criterio"]
                if c0.startswith("CI3"):
                    crit["no-CI3"] += 1
                elif c0.startswith("CI4"):
                    crit["no-CI4"] += 1
                elif c0.startswith("CI2"):
                    crit["no-CI2"] += 1
                else:
                    crit[c0.split()[0]] += 1
    fe = "elegibilidad-*.csv de las otras vías"
    e["RevOtrasExclNoCItres"] = (fe, str(crit["no-CI3"]))
    e["RevOtrasExclNoCIcuatro"] = (fe, str(crit["no-CI4"]))
    e["RevOtrasExclCEuno"] = (fe, str(crit["CE1"]))
    e["RevOtrasExclCEcuatro"] = (fe, str(crit["CE4"]))
    e["RevOtrasExclNoCIdos"] = (fe, str(crit["no-CI2"]))
    tot = re.search(r"\*\*Total con las otras fuentes y la ruta S-L\*\* \| \*\*(\d+)\*\*", ct).group(1)
    sinsl = re.search(r"\| Total con las otras fuentes, sin la ruta S-L \| (\d+) \|", ct).group(1)
    e["RevIncluidosOtras"] = (fuente3, str(inc[0] + inc[3]))
    e["RevIncluidosTotal"] = ("contabilidadPrisma.md §3.1", tot)
    e["RevIncluidosTotalSinSL"] = ("contabilidadPrisma.md §3.1", sinsl)
    e["RevOtrasPreprint"] = ("contabilidadPrisma.md §3.2",
                             buscar(r"El texto leído de (\d+) de los\s+\d+\s+incluidos es un preprint", ct, flags=re.S))

    # Sensibilidad.
    s = f["sens"]
    e["RevQGSRevisiones"] = ("sensibilidad.md §1",
                             str(len(re.findall(r"^\| [^|]*20\d\d[^|]*\| (?:no|sí) \(QGS-[EI]\)", f["sensMd"], re.M))))
    e["RevQGSPrimarios"] = ("sensibilidad.md §1",
                            buscar(r"\| Primarios extraídos \(con repeticiones[^|]*\| (\d+) \|", f["sensMd"]))
    e["RevQGSUnicos"] = ("sensibilidad.json", str(s["primarios_unicos"]))
    e["RevQGSVentana"] = ("sensibilidad.json", str(s["en_ventana"]))
    e["RevQGSMiembros"] = ("sensibilidad.json", str(s["miembros"]))
    qe = s["QGS-E"]
    e["RevQGSEn"] = ("sensibilidad.json", str(qe["n"]))
    e["RevQGSEcan"] = ("sensibilidad.json", str(qe["canonica"]["k"]))
    e["RevQGSEcanPct"] = ("sensibilidad.json", coma(100 * qe["canonica"]["sensibilidad"], 1))
    e["RevQGSEcanInf"] = ("sensibilidad.json", coma(100 * qe["canonica"]["wilson95"][0], 1))
    e["RevQGSEcanSup"] = ("sensibilidad.json", coma(100 * qe["canonica"]["wilson95"][1], 1))
    e["RevQGSEamp"] = ("sensibilidad.json", str(qe["ampliada_identificado"]["k"]))
    e["RevQGSEampPct"] = ("sensibilidad.json", coma(100 * qe["ampliada_identificado"]["sensibilidad"], 1))
    e["RevQGSEampInf"] = ("sensibilidad.json", coma(100 * qe["ampliada_identificado"]["wilson95"][0], 1))
    e["RevQGSEampSup"] = ("sensibilidad.json", coma(100 * qe["ampliada_identificado"]["wilson95"][1], 1))
    e["RevQGSIn"] = ("sensibilidad.json", str(s["QGS-I"]["n"]))
    e["RevQGSIcan"] = ("sensibilidad.json", str(s["QGS-I"]["canonica"]["k"]))
    e["RevQGSTotcan"] = ("sensibilidad.json", str(s["total"]["canonica"]["k"]))
    e["RevQGSTotcanPct"] = ("sensibilidad.json", coma(100 * s["total"]["canonica"]["sensibilidad"], 1))
    sec3 = f["sensMd"].split("## 3.")[1].split("Lectura:")[0]
    filas = [l for l in sec3.splitlines() if l.startswith("| ") and not l.startswith("| DOI")
             and not l.startswith("|---")]
    con_doi = [l for l in filas if l.startswith("| 10.")]
    sin_lente = [l for l in con_doi if "sin L" in l.split("|")[6]
                 or ("P V" in l.split("|")[6] and "sin resumen" in l.split("|")[6])]
    e["RevQGSAusentes"] = ("sensibilidad.md §3", str(len(filas)))
    e["RevQGSAusentesDOI"] = ("sensibilidad.md §3", str(len(con_doi)))
    e["RevQGSAusentesSinLente"] = ("sensibilidad.md §3", str(len(sin_lente)))

    # O'Dea et al.
    od = f["odea"]
    destino = {r["clave"]: r["destino"] for r in f["registro"]}
    otras_doi = {"10.1007/978-3-031-07472-1_6", "10.1109/tsusc.2020.3014943", "10.1109/ipdpsw66978.2025.00162",
                 "10.24193/ubbi.2026.05", "10.5120/ijca2025925975", "10.5120/ijca2025926171",
                 "10.71238/snnst.v1i02.182"}
    fo = "competidoras_odea2026_primarios.json"
    e["RevODeaPrimarios"] = (fo, str(len(od)))
    e["RevODeaEnCorpus"] = (fo, str(sum(1 for x in od if x["en273"])))
    e["RevODeaPasanTA"] = (fo + " + registro.csv", str(sum(1 for x in od if x["clave"] in destino)))
    e["RevODeaVentana"] = (fo, str(sum(1 for x in od if x["ventana2020_2027"])))
    e["RevODeaAntesVentana"] = (fo, str(sum(1 for x in od if not x["ventana2020_2027"])))
    e["RevODeaAusentesVentana"] = (fo, str(sum(1 for x in od if x["ventana2020_2027"] and not x["en273"])))
    e["RevODeaIncluidos"] = (fo + " + registro.csv",
                             str(sum(1 for x in od if destino.get(x["clave"]) == "incluido")))
    e["RevODeaIncluidosOtras"] = (fo, str(sum(1 for x in od if (x["doi"] or "").lower() in otras_doi)))

    # Calidad.
    cal = f["calidad"]
    inc_c = [r for r in cal if r["via"] == "Scopus" and r["destino_elegibilidad"] == "incluido"]
    inc_o = [r for r in cal if r["via"] != "Scopus" and r["destino_elegibilidad"] == "incluido"]

    def banda(r):
        # Banda definitiva: normalizada y, en la muestra, conciliada (calidad/consolidar.py).
        return r.get("banda_def") or r["banda_norm"] or r["banda"]

    def tipo(r):
        return r["tipo_norm"] or r["tipo"]

    bc = Counter(banda(r) for r in inc_c)
    fc = "calidad/resultados.csv"
    e["RevCalAlta"], e["RevCalMedia"], e["RevCalBaja"] = ((fc, str(bc[x])) for x in ("alta", "media", "baja"))
    bv = Counter((r["version_leida"], banda(r)) for r in inc_c)
    for v, nombre in (("publicada", "Pub"), ("preprint", "Prep"), ("no determinable", "ND")):
        for b_, sufijo in (("alta", "Alta"), ("media", "Media"), ("baja", "Baja")):
            clave = f"RevCal{nombre}{sufijo}"
            e[clave] = (fc, str(bv[(v, b_)]))
        e[f"RevCal{nombre}"] = (fc, str(sum(bv[(v, b_)] for b_ in ("alta", "media", "baja"))))
    for k_ in ("RevCalNDAlta",):
        e.pop(k_, None)  # sin macro: ningún estudio no determinable es de banda alta
    e["RevCalNoPublicada"] = (fc, str(sum(1 for r in inc_c if r["version_leida"] != "publicada")))
    tc = Counter(tipo(r) for r in inc_c)
    for t in "PECRS":
        e[f"RevCalTipo{t}"] = (fc, str(tc[t]))
    e["RevCalBajaP"] = (fc, str(sum(1 for r in inc_c if banda(r) == "baja" and tipo(r) == "P")))
    rc = f["resumenCal"]
    borde = rc.split("## 3.")[1].split("Fuera de los incluidos")[0]
    e["RevCalBorde"] = ("calidad/resumen.md §3", str(len(re.findall(r"^\| `\w+` \|", borde, re.M))))
    ac = f["acuerdoCal"]
    e["RevCalSegunda"] = ("calidad/acuerdo.md", buscar(r"Estudios comparados: (\d+)", ac))
    m = re.search(r"ítems: (\d+)/(\d+) = (\d+) % \((\d+) discrepancias\)", ac)
    e["RevCalItemsIguales"], e["RevCalItems"], e["RevCalItemsPct"], e["RevCalItemsDiscrep"] = (
        ("calidad/acuerdo.md", g) for g in m.groups())
    m = re.search(r"global media (-?\d,\d+) \(absoluta \d,\d+, máxima (\d,\d+)\)", ac)
    e["RevCalDifMedia"] = ("calidad/acuerdo.md", m.group(1))
    e["RevCalDifMax"] = ("calidad/acuerdo.md", m.group(2))
    bo = Counter(banda(r) for r in inc_o)
    e["RevCalOFAlta"], e["RevCalOFMedia"], e["RevCalOFBaja"] = ((fc, str(bo[x])) for x in ("alta", "media", "baja"))
    m = re.search(r"son (\d+) líneas independientes,\s+o (\d+) si", rc)
    e["RevLineasIndependientes"] = ("calidad/resumen.md §4", m.group(1))
    e["RevLineasIndepAlt"] = ("calidad/resumen.md §4", m.group(2))

    # Síntesis.
    corpus, otras = tabla_metodo(f["metodo"])
    incluidos = {r["clave"] for r in f["registro"] if r["destino"] == "incluido"}
    if set(corpus) != incluidos:
        raise ValueError("metodo.md §5.1 no coincide con los incluidos de registro.csv")
    fm = "sintesis/metodo.md §5"
    for i, nombre in enumerate(("RevPuno", "RevPdos", "RevPtres")):
        e[nombre] = (fm, str(sum(1 for v in corpus.values() if v["p"][i])))
    lc = Counter(v["linea"] for v in corpus.values())
    lo = Counter(v["linea"] for v in otras.values())
    for n, l in (("uno", "L1"), ("dos", "L2"), ("tres", "L3"), ("cuatro", "L4"), ("cinco", "L5")):
        e[f"RevL{n}"] = (fm, str(lc[l]))
    e["RevOFLuno"] = (fm, str(lo["L1"]))
    e["RevOFLcinco"] = (fm, str(lo["L5"]))
    p2 = Counter(v["do"] for v in corpus.values() if v["p"][1])
    e["RevPdosO"] = (fm, str(p2["O"]))
    e["RevPdosD"] = (fm, str(p2["D"]))
    e["RevPdosDO"] = (fm, str(p2["D y O"]))
    bandas = {r["clave"]: banda(r) for r in cal}
    for n, l in (("uno", "L1"), ("dos", "L2"), ("tres", "L3"), ("cuatro", "L4"), ("cinco", "L5")):
        for b_, s_ in (("alta", "A"), ("media", "M"), ("baja", "B")):
            e[f"RevTL{n}{s_}"] = (fm + " + " + fc,
                                  str(sum(1 for k_, v in corpus.items() if v["linea"] == l and bandas[k_] == b_)))
    e["RevHallazgos"] = ("sintesis/hallazgos.md", str(len(re.findall(r"^### H\d+\.", f["hallazgos"], re.M))))
    e["RevVacios"] = ("sintesis/hallazgos.md", str(len(re.findall(r"^### N\d+\.", f["hallazgos"], re.M))))
    tipos = {r["clave"]: tipo(r) for r in cal}

    def regla(clave, v):
        return (tipos[clave] in "ECP" and v["linea"] in ("L1", "L2") and v["p"][1]
                and v["do"] in ("D", "D y O"))

    sel = sorted(k_ for k_, v in corpus.items() if regla(k_, v))
    sel_o = sorted(k_ for k_, v in otras.items() if regla(k_, v))
    e["RevTablaSintesis"] = ("sintesis/metodo.md §6 (regla aplicada a §5.1)", str(len(sel)))
    e["RevTablaSintesisOF"] = ("sintesis/metodo.md §6 (regla aplicada a §5.3)", str(len(sel_o)))
    return e, corpus, otras, sel + sel_o


# --- Comprobaciones sobre el texto del manuscrito ----------------------------------------------

# DOI del registro de cribado -> DOI impreso en el artículo, que es el que usa citas.bib.
# BS155: el paquete de candidatos dio 10.24193/ubbi.2026.05 y el PDF imprime
# 10.24193/subbi.2026.05; ambos resuelven al mismo artículo (busquedaSuplementaria/fichas/BS155.md).
DOI_IMPRESO = {"10.24193/ubbi.2026.05": "10.24193/subbi.2026.05"}


def claves_bib_por_doi():
    bib = (TESIS / "citas.bib").read_text(encoding="utf-8")
    mapa = {}
    for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", bib, re.S):
        d = re.search(r"doi\s*=\s*\{([^}]*)\}", m.group(2), re.I)
        if d:
            mapa[d.group(1).lower()] = m.group(1)
    for registro, impreso in DOI_IMPRESO.items():
        if impreso in mapa:
            mapa.setdefault(registro, mapa[impreso])
    return mapa


def doi_de(clave):
    corpus = {r["clave"]: r["doi"] for r in json.loads(
        (SLR / "bolaDeNieve" / "datos" / "corpus273_referencia.json").read_text(encoding="utf-8"))}
    otras = {}
    for ruta in ["bolaDeNieve/elegibilidad-1.csv", "busquedaSuplementaria/elegibilidad-1.csv",
                 "busquedaSuplementaria/elegibilidad-2.csv"]:
        for r in csv.DictReader(open(SLR / ruta, encoding="utf-8")):
            otras[r["id"]] = r["doi"]
    return (corpus.get(clave) or otras.get(clave) or "").lower()


def comprobar_texto(incluidos, seleccion, errores):
    bib = claves_bib_por_doi()
    anexo = (TESIS / "capitulos" / "anexo-revision.tex").read_text(encoding="utf-8")
    cap = (TESIS / "capitulos" / "02-estado-del-arte.tex").read_text(encoding="utf-8")
    tabla = cap.split(r"\label{tab:sintesis}")[1].split(r"\end{longtable}")[0]
    citadas_tabla = set(re.findall(r"\\cite\{([^}]+)\}", tabla))
    for clave in incluidos:
        k = bib.get(doi_de(clave))
        if not k:
            errores.append(f"incluido sin entrada en citas.bib: {clave} ({doi_de(clave)})")
        elif "\\cite{" + k + "}" not in anexo:
            errores.append(f"incluido no citado en la tabla del anexo F: {clave} ({k})")
    esperadas_tabla = {bib.get(doi_de(c)) for c in seleccion}
    if esperadas_tabla != citadas_tabla:
        errores.append("la tabla de síntesis no coincide con la regla de metodo.md §6: "
                       f"faltan {sorted(esperadas_tabla - citadas_tabla)}, "
                       f"sobran {sorted(citadas_tabla - esperadas_tabla)}")


def main():
    f = fuentes()
    manuscrito = macros_manuscrito()
    esperado, corpus, otras, seleccion = esperadas(f)
    errores = []
    for nombre, valor in sorted(manuscrito.items()):
        if nombre not in esperado:
            errores.append(f"macro sin comprobación: \\{nombre} = {valor}")
            continue
        fuente, val = esperado[nombre]
        if valor != val:
            errores.append(f"\\{nombre}: manuscrito {valor!r}, fuente {val!r} ({fuente})")
    for nombre in sorted(set(esperado) - set(manuscrito)):
        errores.append(f"comprobación sin macro en cifras-revision.tex: \\{nombre}")
    comprobar_texto(list(corpus) + list(otras), seleccion, errores)
    if errores:
        print("Discrepancias entre el manuscrito y las fuentes de la revisión:")
        for e in errores:
            print(" -", e)
        return 1
    print(f"Las {len(manuscrito)} macros de tesis/cifras-revision.tex coinciden con sus fuentes; "
          f"los {len(corpus) + len(otras)} estudios incluidos están citados en el anexo F y la tabla "
          f"de síntesis contiene los {len(seleccion)} que selecciona la regla de metodo.md §6.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
