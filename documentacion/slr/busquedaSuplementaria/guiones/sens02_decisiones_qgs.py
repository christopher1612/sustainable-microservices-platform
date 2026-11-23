"""Escribe las decisiones de cribado de los primarios del QGS que no se cribaron en otra vía.

Fecha: 2026-11-14. Solo biblioteca estándar.
Uso: python3 sens02_decisiones_qgs.py <qgs_candidatos.json> <qgs_paquete_ids.json> <salida.tsv>
Decisión por defecto: excluir, no-CI3 (fog, edge, MEC, contenedores o máquinas virtuales sin
microservicios como objeto). Las excepciones se listan abajo, una por id, con su criterio.
La evidencia es la primera oración del resumen o, sin resumen, el título (literal, para que
cr02_tabla.py la compruebe); en las excepciones se da una frase literal elegida.
"""
import json
import re
import sys

cand_p, ids_p, sal = sys.argv[1:4]
c = {o["id"]: o for o in json.load(open(cand_p))}
ids = json.load(open(ids_p))
EXC = {
    # id: (decisión, criterio, clase, evidencia o None, nota)
    "QG004": ("excluir", "CE6", "-", None, "Sin resumen; orquestación eficiente en recursos, sin energía en el título."),
    "QG006": ("excluir", "CE1", "-", None, "Volumen de actas."),
    "QG053": ("excluir", "CE6", "-", None, "Autoescalado de microservicios sin energía."),
    "QG058": ("frontera", "no-CI3/CI", "arquitectónica", "we introduce a Sustainable Application Design Architecture (SADA) for enriching cloud-native application components with sustainability", "Componentes cloud-native; el resumen no nombra microservicios."),
    "QG065": ("excluir", "CE6", "-", None, "Recursos y latencia de microservicios sin energía."),
    "QG066": ("excluir", "CE6", "-", None, "Latencia y recursos con Istio, sin energía."),
    "QG076": ("excluir", "CE6", "-", None, "Caché de imágenes de microservicios en MEC, sin energía."),
    "QG080": ("excluir", "CE6", "-", None, "Enrutamiento con malla de servicios en edge, sin energía."),
    "QG083": ("excluir", "CE6", "-", None, "Autoescalado con aprendizaje por refuerzo, sin energía."),
    "QG084": ("excluir", "CE6", "-", None, "Agrupación de microservicios en contenedores; rendimiento y recursos, sin energía."),
    "QG102": ("excluir", "CE6", "-", None, "Despliegue y enrutamiento de microservicios en edge, sin energía."),
    "QG104": ("excluir", "CE6", "-", None, "Despliegue en el continuo, sin energía."),
    "QG115": ("excluir", "CE6", "-", None, "Gestión de recursos de microservicios, sin energía."),
    "QG117": ("excluir", "CE6", "-", None, "Aprovisionamiento de contenedores para DAG de microservicios, sin energía."),
    "QG118": ("excluir", "CE6", "-", None, "Réplicas de microservicios, sin energía."),
    "QG120": ("excluir", "CE6", "-", None, "Autoescalado de microservicios, sin energía."),
    "QG122": ("excluir", "CE6", "-", None, "Gestión de recursos de microservicios compartidos, sin energía."),
    "QG132": ("incluir", "CI", "operacional", None, "Tesis de máster (no-CI1): autoescalado consciente del carbono en microservicios."),
    "QG133": ("excluir", "CE6", "-", None, "Sin resumen; utilización de recursos con MAPE-K."),
    "QG136": ("incluir", "CI", "operacional", None, "Tesis de máster (no-CI1): despliegue adaptativo de microservicios sostenibles."),
}


def primera(o):
    a = re.sub(r"\s+", " ", (o.get("resumen") or "")).strip()
    if not a:
        return (o.get("titulo") or "")[:150].replace("|", "/").replace("\t", " ")
    m = re.match(r"(.{20,220}?[.;:])\s", a + " ")
    frase = m.group(1) if m else a[:200]
    return frase.replace("|", "/").replace("\t", " ")


with open(sal, "w", encoding="utf-8") as f:
    f.write("# id\tdecisión\tcriterio\tclase\tevidencia\tnota\n")
    for rid, k in ids.items():
        o = c[k]
        if rid in EXC:
            d, cr, cl, ev, nota = EXC[rid]
            ev = re.sub(r"\s+", " ", ev or primera(o))
        else:
            d, cr, cl, ev, nota = "excluir", "no-CI3", "-", primera(o), "El objeto no son microservicios en título y resumen."
            if not o.get("resumen"):
                nota = "Sin resumen; el título no establece microservicios."
        f.write("\t".join([rid, d, cr, cl, ev, nota]) + "\n")
print(sal)
