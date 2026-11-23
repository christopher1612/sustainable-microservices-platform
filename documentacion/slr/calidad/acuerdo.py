"""Acuerdo entre la primera y la segunda evaluación de calidad (instrumento, §6.3).

Lee, para los estudios de `muestraSegundaEvaluacion.md`, la ficha de la primera
evaluación (`evaluaciones/<CLAVE>.md`) y la de la segunda
(`segundaEvaluacion/<CLAVE>.md`), tal como se escribieron: la tabla de ítems
original, sin la sección de normalización que pueda añadirse después. Calcula:

- acuerdo exacto por ítem y global sobre las respuestas Sí / Parcial / No / NA;
- acuerdo en el tipo de estudio y en la aplicabilidad del bloque M;
- diferencia media (con signo y absoluta) y máxima de rigor, metrología y global;
- kappa ponderado cuadrático sobre las tres bandas y la tabla cruzada;
- la lista de discrepancias ítem a ítem.

Escribe `acuerdo.md` y, solo si no existe, `conciliacion.md` (los autores
rellenan allí el valor conciliado; regenerarlo borraría su trabajo). Con
`--conciliacion` lo reescribe igualmente. La sección 7 de `acuerdo.md` da, aparte del
acuerdo, la puntuación definitiva de la muestra después de normalizar y conciliar.

Uso: python3 acuerdo.py [--conciliacion]
"""

import re
import sys
from fractions import Fraction
from pathlib import Path

import fichas

CARPETA = Path(__file__).resolve().parent
BANDAS = ["baja", "media", "alta"]
RESPUESTAS = ["Sí", "Parcial", "No", "NA"]


def muestra():
    texto = (CARPETA / "muestraSegundaEvaluacion.md").read_text(encoding="utf-8")
    return re.findall(r"^- `([A-Z0-9]{8})`", texto, re.M)


def pct(a, n):
    return f"{100 * a / n:.0f} %" if n else "—"


def coma(x, d=2):
    return f"{float(x):.{d}f}".replace(".", ",")


def kappa_cuadratico(pares, categorias):
    """Kappa ponderado con pesos cuadráticos (Cohen, 1968) sobre categorías ordenadas."""
    k = len(categorias)
    idx = {c: i for i, c in enumerate(categorias)}
    n = len(pares)
    obs = [[Fraction(0)] * k for _ in range(k)]
    for a, b in pares:
        obs[idx[a]][idx[b]] += 1
    fil = [sum(obs[i]) for i in range(k)]
    col = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    w = [[Fraction((i - j) ** 2, (k - 1) ** 2) for j in range(k)] for i in range(k)]
    d_obs = sum(w[i][j] * obs[i][j] for i in range(k) for j in range(k)) / n
    d_esp = sum(w[i][j] * fil[i] * col[j] for i in range(k) for j in range(k)) / (n * n)
    kappa = None if d_esp == 0 else 1 - d_obs / d_esp
    return kappa, obs


def main():
    claves = muestra()
    pares = []
    errores = []
    for c in claves:
        a = fichas.leer(CARPETA / "evaluaciones" / f"{c}.md")
        b = fichas.leer(CARPETA / "segundaEvaluacion" / f"{c}.md")
        for f in (a, b):
            e = fichas.comprobar(f)
            errores.extend(f"{f['evaluador']}: {x}" for x in e)
        pares.append((a, b))
    if errores:
        print("La aritmética de alguna ficha no cuadra; se corrige antes de calcular el acuerdo:")
        for e in errores:
            print(" -", e)
        sys.exit(1)

    # Ítems comparados: los del bloque G, los del bloque de tipo de cada evaluación y,
    # si alguna de las dos aplica el bloque M, los siete ítems M. Cuando ambas dicen
    # que el bloque M es NA (tipo R o S sin medición), sus siete NA no se cuentan:
    # inflarían el acuerdo con coincidencias que solo repiten la aplicabilidad del bloque.
    por_item = {}
    discrepancias = []
    acuerdo_tipo = acuerdo_m = 0
    puntos = []
    for a, b in pares:
        acuerdo_tipo += a["tipo"] == b["tipo"]
        acuerdo_m += a["bloque_m"] == b["bloque_m"]
        ra, rb = fichas.respuestas(a), fichas.respuestas(b)
        items = fichas.ITEMS_G + fichas.ITEMS_TIPO[a["tipo"]]
        if b["tipo"] != a["tipo"]:
            items += [i for i in fichas.ITEMS_TIPO[b["tipo"]] if i not in items]
        if "aplica" in (a["bloque_m"], b["bloque_m"]):
            items += fichas.ITEMS_M
        for item in items:
            x, y = ra.get(item, "NA"), rb.get(item, "NA")
            cont = por_item.setdefault(item, {"n": 0, "acuerdo": 0, "tabla": {}})
            cont["n"] += 1
            cont["acuerdo"] += x == y
            cont["tabla"][(x, y)] = cont["tabla"].get((x, y), 0) + 1
            if x != y:
                ea = a["filas"].get(item, {}).get("evidencia", "")
                eb = b["filas"].get(item, {}).get("evidencia", "")
                discrepancias.append((a["clave"], item, x, y, fichas.paginas(ea), fichas.paginas(eb)))
        pa = fichas.puntuar(a["tipo"], a["bloque_m"], ra)
        pb = fichas.puntuar(b["tipo"], b["bloque_m"], rb)
        puntos.append((a["clave"], a, b, pa, pb))

    n_total = sum(v["n"] for v in por_item.values())
    a_total = sum(v["acuerdo"] for v in por_item.values())

    # Diferencias de puntuación (segunda − primera).
    difs = {}
    for medida in ("rigor", "metrologia", "global"):
        lista = [
            pb[medida] - pa[medida]
            for _, _, _, pa, pb in puntos
            if pa[medida] is not None and pb[medida] is not None
        ]
        difs[medida] = {
            "n": len(lista),
            "media": sum(lista) / len(lista),
            "media_abs": sum(abs(x) for x in lista) / len(lista),
            "max_abs": max(abs(x) for x in lista),
        }

    bandas = [(fichas.banda(pa["global"]), fichas.banda(pb["global"])) for _, _, _, pa, pb in puntos]
    kappa, cruzada = kappa_cuadratico(bandas, BANDAS)
    acuerdo_banda = sum(x == y for x, y in bandas)

    # ---- acuerdo.md ----
    L = []
    L.append("# Acuerdo entre la primera y la segunda evaluación de calidad")
    L.append("")
    L.append(
        "Generado por `acuerdo.py` a partir de las fichas tal como se escribieron, antes de conciliar y "
        "antes de la normalización de la aplicación (`reglasDeAplicacion.md`). Instrumento: "
        "`instrumento.md`, versión 2, §6.3. Muestra: los 10 estudios de `muestraSegundaEvaluacion.md`. "
        "Primera evaluación: `evaluaciones/<CLAVE>.md`; segunda: `segundaEvaluacion/<CLAVE>.md`."
    )
    L.append("")
    L.append("## 1. Incidencias de proceso")
    L.append("")
    L.append(
        "1. **Lectura incidental de puntuaciones globales durante la primera evaluación.** La primera "
        "evaluación se hizo en tres lotes que guardaban sus fichas en la misma carpeta. Durante esa "
        "evaluación, dos búsquedas de texto sobre la carpeta compartida mostraron en sus resultados la línea "
        "de puntuación global (`**Global:** …`) de algunas fichas de otros lotes de la primera evaluación. No "
        "mostraron ninguna ficha de la segunda evaluación. El efecto posible es un anclaje entre lotes de la "
        "primera evaluación, no una contaminación entre la primera y la segunda; no se puede descartar ni "
        "cuantificar."
    )
    L.append(
        "2. **Independencia de la segunda evaluación.** La segunda evaluación se hizo sin consultar las fichas "
        "de la primera evaluación ni las del piloto, como exige el instrumento (§6.1)."
    )
    L.append("")
    L.append("## 2. Resumen")
    L.append("")
    L.append(f"- Estudios comparados: {len(pares)}.")
    L.append(f"- Acuerdo en el tipo de estudio: {acuerdo_tipo}/{len(pares)}.")
    L.append(f"- Acuerdo en la aplicabilidad del bloque M: {acuerdo_m}/{len(pares)}.")
    L.append(
        f"- Acuerdo exacto global en los ítems: {a_total}/{n_total} = {pct(a_total, n_total)} "
        f"({n_total - a_total} discrepancias)."
    )
    L.append(f"- Acuerdo en la banda: {acuerdo_banda}/{len(pares)}.")
    if kappa is None:
        L.append("- Kappa ponderado cuadrático sobre las bandas: no calculable (sin variación esperada).")
    else:
        L.append(f"- Kappa ponderado cuadrático sobre las bandas: {coma(kappa)}.")
    L.append(
        "- Diferencia de puntuación (segunda − primera): rigor media {r} (absoluta {ra}, máxima {rm}); "
        "metrología media {m} (absoluta {ma}, máxima {mm}); global media {g} (absoluta {ga}, máxima {gm}).".format(
            r=coma(difs["rigor"]["media"], 3), ra=coma(difs["rigor"]["media_abs"], 3), rm=coma(difs["rigor"]["max_abs"], 3),
            m=coma(difs["metrologia"]["media"], 3), ma=coma(difs["metrologia"]["media_abs"], 3),
            mm=coma(difs["metrologia"]["max_abs"], 3),
            g=coma(difs["global"]["media"], 3), ga=coma(difs["global"]["media_abs"], 3), gm=coma(difs["global"]["max_abs"], 3),
        )
    )
    L.append("")
    L.append(
        "Se comparan, para cada estudio, los seis ítems G, los del bloque de su tipo y, si alguna de las dos "
        "evaluaciones aplica el bloque M, sus siete ítems. En `MP2NQLGA` (tipo R) las dos evaluaciones dejan "
        "el bloque M en NA; esos siete NA no se cuentan en el acuerdo por ítem, porque solo repetirían el "
        "acuerdo en la aplicabilidad del bloque, que se informa aparte."
    )
    L.append("")
    L.append("## 3. Puntuaciones por estudio")
    L.append("")
    L.append("| Clave | Tipo (1.ª / 2.ª) | Bloque M | Rigor 1.ª | Rigor 2.ª | Metrología 1.ª | Metrología 2.ª | Global 1.ª | Global 2.ª | Diferencia global | Banda 1.ª | Banda 2.ª |")
    L.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|")
    for clave, a, b, pa, pb in puntos:
        met = lambda p: "NA" if p["metrologia"] is None else coma(p["metrologia"])
        L.append(
            f"| `{clave}` | {a['tipo']} / {b['tipo']} | {a['bloque_m']} / {b['bloque_m']} | {coma(pa['rigor'])} | "
            f"{coma(pb['rigor'])} | {met(pa)} | {met(pb)} | {coma(pa['global'])} | {coma(pb['global'])} | "
            f"{coma(pb['global'] - pa['global'], 3)} | {fichas.banda(pa['global'])} | {fichas.banda(pb['global'])} |"
        )
    L.append("")
    L.append(
        "Las puntuaciones se recalculan con fracciones exactas a partir de los ítems; las diferencias se dan "
        "con tres decimales para que no desaparezcan por redondeo."
    )
    L.append("")
    L.append("## 4. Acuerdo por ítem")
    L.append("")
    L.append("| Ítem | Comparaciones | Coinciden | Acuerdo | Pares discrepantes (1.ª → 2.ª) |")
    L.append("|---|---:|---:|---:|---|")
    for item in fichas.ORDEN:
        if item not in por_item:
            continue
        v = por_item[item]
        disc = ", ".join(
            f"{x} → {y} ({k})" for (x, y), k in sorted(v["tabla"].items()) if x != y
        ) or "—"
        L.append(f"| {item} | {v['n']} | {v['acuerdo']} | {pct(v['acuerdo'], v['n'])} | {disc} |")
    bajos = [i for i in fichas.ORDEN if i in por_item and por_item[i]["acuerdo"] / por_item[i]["n"] < 0.8]
    L.append("")
    L.append(
        "Ítems con acuerdo inferior al 80 %: " + (", ".join(bajos) if bajos else "ninguno") + ". Con 10 "
        "estudios (y solo 2 de tipo E, 7 de tipo P y 1 de tipo R), un porcentaje por ítem descansa en muy "
        "pocos casos: en los ítems de bloque de tipo, una sola discrepancia mueve el porcentaje entre un 14 % "
        "y un 50 %."
    )
    L.append("")
    L.append("## 5. Bandas: tabla cruzada y kappa")
    L.append("")
    L.append("| 1.ª \\ 2.ª | baja | media | alta | Total |")
    L.append("|---|---:|---:|---:|---:|")
    for i, f in enumerate(BANDAS):
        fila = [int(cruzada[i][j]) for j in range(3)]
        L.append(f"| {f} | " + " | ".join(str(x) for x in fila) + f" | {sum(fila)} |")
    tot = [int(sum(cruzada[i][j] for i in range(3))) for j in range(3)]
    L.append("| Total | " + " | ".join(str(x) for x in tot) + f" | {sum(tot)} |")
    L.append("")
    if kappa is None:
        L.append("El kappa no es calculable: todas las bandas caen en una sola categoría.")
    else:
        # Sensibilidad: kappa si un solo estudio cambiara una banda en la segunda evaluación.
        alternativos = []
        for i, (x, y) in enumerate(bandas):
            for d in (-1, 1):
                j = BANDAS.index(y) + d
                if 0 <= j < 3:
                    c = list(bandas)
                    c[i] = (x, BANDAS[j])
                    alternativos.append(kappa_cuadratico(c, BANDAS)[0])
        cerca = []
        for clave, a, b, pa, pb in puntos:
            for etiqueta, p in (("1.ª", pa), ("2.ª", pb)):
                g = p["global"]
                dist = min(abs(g - Fraction(1, 2)), abs(g - Fraction(3, 4)))
                if dist <= Fraction(1, 20):
                    cerca.append(f"`{clave}` ({etiqueta}: {coma(g, 3)})")
        L.append(
            f"Kappa ponderado cuadrático = {coma(kappa)} (pesos (i − j)² / 4 sobre baja < media < alta). Las "
            "tres bandas están representadas, así que el estadístico está definido, pero informa poco: si un "
            f"solo estudio cambiara de banda en una categoría, el kappa quedaría entre {coma(min(alternativos))} "
            f"y {coma(max(alternativos))}. Con pesos cuadráticos y 10 estudios repartidos entre los dos extremos, "
            "el kappa mide sobre todo que los estudios bajos y los altos no se confunden, no que la banda sea "
            "estable cerca de los umbrales. Lo informativo es la tabla cruzada junto con las diferencias de §3: "
            f"la mayor diferencia global es {coma(difs['global']['max_abs'], 3)}, y las puntuaciones a 0,05 o "
            "menos de un umbral de banda son " + (", ".join(cerca) if cerca else "ninguna") + ". En esos "
            "estudios la coincidencia de banda depende de pocos medios puntos."
        )
    L.append("")
    L.append("## 6. Discrepancias ítem a ítem")
    L.append("")
    L.append("| # | Clave | Ítem | 1.ª | 2.ª | Páginas de evidencia 1.ª | Páginas de evidencia 2.ª |")
    L.append("|---:|---|---|---|---|---|---|")
    for n, (clave, item, x, y, pa_, pb_) in enumerate(discrepancias, 1):
        L.append(f"| {n} | `{clave}` | {item} | {x} | {y} | {pa_} | {pb_} |")
    L.append("")
    L.append(
        "Cada discrepancia tiene una entrada en `conciliacion.md`, donde los autores anotan el valor "
        "conciliado y su motivo con el PDF delante (§6.4)."
    )
    L.append("")

    # ---- Después de conciliar ----
    # Valor definitivo de cada ítem en la ficha de primera evaluación: normalización
    # (reglasDeAplicacion.md) y, encima, conciliación (sección «Conciliación del …»).
    definitivas = {}
    for clave, a, b, pa, pb in puntos:
        ra = fichas.respuestas(a)
        tipo_a, ra_n = fichas.normalizar(a["tipo"], a["bloque_m"], ra, a["normalizacion"]) if a["normalizacion"] else (a["tipo"], ra)
        ra_d = fichas.conciliar(ra_n, a["conciliacion"]) if a["conciliacion"] else ra_n
        rb = fichas.respuestas(b)
        tipo_b, rb_n = fichas.normalizar(b["tipo"], b["bloque_m"], rb, b["normalizacion"]) if b["normalizacion"] else (b["tipo"], rb)
        definitivas[clave] = (ra_d, fichas.puntuar(tipo_a, a["bloque_m"], ra_n),
                              fichas.puntuar(tipo_b, b["bloque_m"], rb_n), fichas.puntuar(tipo_a, a["bloque_m"], ra_d))
    resueltas = [definitivas[c][0].get(i, "NA") for c, i, *_ in discrepancias]
    con_1 = sum(1 for d, (_, _, x, y, _, _) in zip(resueltas, discrepancias) if d == x)
    con_2 = sum(1 for d, (_, _, x, y, _, _) in zip(resueltas, discrepancias) if d == y)
    ninguna = sum(1 for d, (_, _, x, y, _, _) in zip(resueltas, discrepancias) if d not in (x, y))
    L.append("## 7. Después de conciliar")
    L.append("")
    L.append(
        "Esta sección no forma parte del acuerdo: da, para los 10 estudios, la puntuación global de cada "
        "evaluación con la normalización de `reglasDeAplicacion.md` (adoptada por los autores antes de "
        "conciliar) y la definitiva, que es la de la primera evaluación normalizada con los valores "
        "conciliados de `conciliacion.md`. "
        f"El valor conciliado coincide con el de la primera evaluación en {con_1} de las "
        f"{len(discrepancias)} discrepancias, con el de la segunda en {con_2} y con ninguno de los dos en "
        f"{ninguna}."
    )
    L.append("")
    L.append("| Clave | Global 1.ª normalizada | Global 2.ª normalizada | Global definitiva | Banda definitiva |")
    L.append("|---|---:|---:|---:|---|")
    for clave, (_, pn1, pn2, pd) in definitivas.items():
        L.append(f"| `{clave}` | {coma(pn1['global'])} | {coma(pn2['global'])} | {coma(pd['global'])} | "
                 f"{fichas.banda(pd['global'])} |")
    L.append("")
    cambian = [c for c, (_, pn1, _, pd) in definitivas.items() if fichas.banda(pn1["global"]) != fichas.banda(pd["global"])]
    L.append(
        "Cambian de banda con la conciliación: "
        + (", ".join(f"`{c}`" for c in cambian) if cambian else "ninguno")
        + ". La puntuación que usa la síntesis es la definitiva (columnas `*_def` de `resultados.csv`)."
    )
    L.append("")
    (CARPETA / "acuerdo.md").write_text("\n".join(L), encoding="utf-8")

    # ---- conciliacion.md ----
    ruta_c = CARPETA / "conciliacion.md"
    if ruta_c.exists() and "--conciliacion" not in sys.argv:
        print("conciliacion.md ya existe; no se reescribe (use --conciliacion para forzarlo).")
    else:
        C = []
        C.append("# Conciliación de la primera y la segunda evaluación de calidad")
        C.append("")
        C.append(
            "Una entrada por discrepancia ítem a ítem de `acuerdo.md` §6. Los autores la resuelven por "
            "consenso con el PDF delante (instrumento §6.4) y anotan el valor conciliado (Sí, Parcial, No o "
            "NA) y el motivo. La puntuación que se usa en la síntesis es la conciliada donde la hay. Las "
            "páginas son las que cita cada ficha en la celda de evidencia; la cita completa está en "
            "`evaluaciones/<CLAVE>.md` y `segundaEvaluacion/<CLAVE>.md`."
        )
        C.append("")
        C.append(
            "Algunas discrepancias coinciden con una ambigüedad de aplicación que `reglasDeAplicacion.md` "
            "resuelve para todas las fichas (p. ej., P5 en validaciones sin ejecución física). Donde una regla "
            "adoptada decide el ítem, el valor conciliado es el que da la regla."
        )
        C.append("")
        actual = None
        for n, (clave, item, x, y, pa_, pb_) in enumerate(discrepancias, 1):
            if clave != actual:
                C.append(f"## `{clave}`")
                C.append("")
                actual = clave
            C.append(f"### {n}. `{clave}` · {item}")
            C.append("")
            C.append(f"- Primera evaluación: **{x}** ({pa_})")
            C.append(f"- Segunda evaluación: **{y}** ({pb_})")
            C.append("- Valor conciliado: ")
            C.append("- Motivo: ")
            C.append("")
        ruta_c.write_text("\n".join(C), encoding="utf-8")

    print(f"tipo {acuerdo_tipo}/{len(pares)}, bloque M {acuerdo_m}/{len(pares)}, "
          f"ítems {a_total}/{n_total} = {pct(a_total, n_total)}, bandas {acuerdo_banda}/{len(pares)}, "
          f"kappa {'NA' if kappa is None else coma(kappa)}")
    for m, d in difs.items():
        print(f"{m}: media {coma(d['media'], 3)}, absoluta {coma(d['media_abs'], 3)}, máxima {coma(d['max_abs'], 3)}")
    print(f"{len(discrepancias)} discrepancias")


if __name__ == "__main__":
    main()
