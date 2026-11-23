"""Acuerdo entre el primer y el segundo cribado de los candidatos identificados por otros métodos.

Aplica el análisis inscrito en `protocolo.md` (variable principal: pasa o no pasa a texto completo;
`incluir` y `frontera` cuentan como «pasa»; kappa de Cohen con intervalo por remuestreo, 10 000 réplicas,
semilla 20261114) a los candidatos de la bola de nieve y de la búsqueda suplementaria.

Uso, desde la raíz del repositorio:
    python3 documentacion/slr/segundoCribado/kappaCandidatos.py
"""
import os
import random
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
SLR = os.path.dirname(AQUI)
SEMILLA = 20261114
REPLICAS = 10000
VIAS = {
    "bolaDeNieve": {"prefijo": "BN", "primero": ["cribado.md"], "segundo": ["cribado2.md"]},
    "busquedaSuplementaria": {"prefijo": "BS", "primero": ["cribado.md"],
                              "segundo": ["cribado2-parte1.md", "cribado2-parte2.md"]},
}


def leer(ruta, prefijo):
    filas = {}
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            s = linea.strip()
            if not re.match(r"\|\s*" + prefijo + r"\d+\s*\|", s):
                continue
            c = [x.strip() for x in s.replace("\\|", "\u0000").strip("|").split("|")]
            c = [x.replace("\u0000", "|") for x in c]
            if len(c) > 7:
                c = c[:5] + [" | ".join(c[5:-1]), c[-1]]
            if len(c) != 7:
                raise SystemExit(f"{ruta}: fila con {len(c)} columnas: {s[:80]}")
            ident = c[0].replace("`", "")
            if ident in filas:
                raise SystemExit(f"{ruta}: identificador repetido {ident}")
            dec = c[2].lower().strip("* ")
            if dec not in ("incluir", "excluir", "frontera"):
                raise SystemExit(f"{ruta}: decisión no válida en {ident}: {c[2]}")
            filas[ident] = {"clave": c[1], "decision": dec, "criterio": c[3], "clase": c[4],
                            "evidencia": c[5], "nota": c[6]}
    return filas


def kappa(a, b, c, d):
    n = a + b + c + d
    po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


def celdas(pares):
    a = sum(1 for p, s in pares if p and s)
    b = sum(1 for p, s in pares if p and not s)
    c = sum(1 for p, s in pares if not p and s)
    d = sum(1 for p, s in pares if not p and not s)
    return a, b, c, d


def intervalo(pares):
    r = random.Random(SEMILLA)
    n = len(pares)
    ks = []
    for _ in range(REPLICAS):
        k = kappa(*celdas([pares[r.randrange(n)] for _ in range(n)]))
        if k is not None:
            ks.append(k)
    ks.sort()
    return ks[int(0.025 * (len(ks) - 1))], ks[int(0.975 * (len(ks) - 1))]


def num(x):
    return "no definido" if x is None else f"{x:.3f}".replace(".", ",")


def procesar(via, conf):
    carpeta = os.path.join(SLR, via)
    primero, segundo = {}, {}
    for nombre in conf["primero"]:
        primero.update(leer(os.path.join(carpeta, nombre), conf["prefijo"]))
    for nombre in conf["segundo"]:
        parte = leer(os.path.join(carpeta, nombre), conf["prefijo"])
        if set(parte) & set(segundo):
            raise SystemExit(f"{via}: identificadores repetidos entre partes")
        segundo.update(parte)
    if set(primero) != set(segundo):
        raise SystemExit(f"{via}: los dos cribados no cubren los mismos registros: "
                         f"{sorted(set(primero) ^ set(segundo))[:10]}")
    ids = sorted(primero)
    pasa = lambda f: f["decision"] in ("incluir", "frontera")
    pares = [(pasa(primero[i]), pasa(segundo[i])) for i in ids]
    a, b, c, d = celdas(pares)
    n = len(pares)
    k = kappa(a, b, c, d)
    li, ls = intervalo(pares)
    po = (a + d) / n
    lineas = [
        f"# Acuerdo entre cribados de los candidatos: {via}", "",
        "Generado por `../segundoCribado/kappaCandidatos.py` con el análisis inscrito en "
        "`../segundoCribado/protocolo.md`. No editar a mano.", "",
        "| | Segundo: pasa | Segundo: no pasa | Total |", "|---|---:|---:|---:|",
        f"| **Primero: pasa** | {a} | {b} | {a + b} |",
        f"| **Primero: no pasa** | {c} | {d} | {c + d} |",
        f"| **Total** | {a + c} | {b + d} | {n} |", "",
        "| Medida | Valor |", "|---|---:|",
        f"| Kappa de Cohen | {num(k)} |",
        f"| IC 95 % (remuestreo, {REPLICAS} réplicas, semilla {SEMILLA}, percentiles) | [{num(li)}; {num(ls)}] |",
        f"| Acuerdo observado | {num(po)} |",
        f"| Acuerdo positivo, 2a/(2a+b+c) | {num(2 * a / (2 * a + b + c))} |",
        f"| Acuerdo negativo, 2d/(2d+b+c) | {num(2 * d / (2 * d + b + c))} |",
        f"| PABAK, 2·Po − 1 | {num(2 * po - 1)} |",
        f"| Discrepancias (b + c) | {b + c} |", "",
        "## Discrepancias", "",
        "Cada una la resuelven los autores con el resumen delante. Un candidato que la adjudicación hace "
        "pasar entra a la elegibilidad a texto completo solo si tiene una versión abierta; si no, queda "
        "como identificado y no recuperado.", "",
    ]
    for i in ids:
        p, s = primero[i], segundo[i]
        if pasa(p) == pasa(s):
            continue
        lineas += [
            f"### {i} · {p['clave']}", "",
            f"- **Primer cribado:** {p['decision']} · {p['criterio']} · {p['clase']}",
            f"  - Evidencia: {p['evidencia']}", f"  - Nota: {p['nota']}",
            f"- **Segundo cribado:** {s['decision']} · {s['criterio']} · {s['clase']}",
            f"  - Evidencia: {s['evidencia']}", f"  - Nota: {s['nota']}",
            "- **Resolución de los autores:**", "- **Motivo:**", "",
        ]
    with open(os.path.join(carpeta, "acuerdoCribado.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    print(f"{via}: n={n} a={a} b={b} c={c} d={d} kappa={num(k)} IC95=[{num(li)}; {num(ls)}] "
          f"Po={num(po)} discrepancias={b + c}")


if __name__ == "__main__":
    for via, conf in VIAS.items():
        procesar(via, conf)
