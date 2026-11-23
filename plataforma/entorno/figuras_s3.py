"""Figura de dosis y respuesta de R4 nativo (S3) para el manuscrito.

    python3 plataforma/entorno/figuras_s3.py [s3Resultados.json [dir_salida]]
    rsvg-convert -f pdf -o tesis/figuras/dosis_respuesta_r4.pdf tesis/figuras/dosis_respuesta_r4.svg

dosis_respuesta_r4.svg: efecto relativo de la proyección en el CPU del espacio de nombres por pedido frente a
los KiB que deja de transferir por pedido (0,436; 4,448; 16,448; 64,448), con:

- un punto por dosis con su intervalo: en la dosis nula, el de H1 al 90 % (TOST) con la banda de equivalencia
  de ±0,5 %; en las otras tres, el de H3 al 95 %;
- la recta de pendiente Hodges–Lehmann de H2 (escala logarítmica, por KiB) y su banda al 95 %, anclada en la
  media de las cuatro dosis: la pendiente es por bloque y sin ordenada común, así que el ancla solo sitúa la
  recta para leerla junto a los puntos;
- la anotación del costo por KiB y pedido en tiempo de CPU.

Todo sale de `s3Resultados.json`; estilo y utilidades de figuras_campana2.py (documentacion/README.md §3.1).
"""

import json
import math
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from .figuras_campana2 import AXIS, DECREASE, INK, MUTED, WIDTH, number, svg_document, svg_text
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno.figuras_campana2 import AXIS, DECREASE, INK, MUTED, WIDTH, number, svg_document, svg_text

ROOT = Path(__file__).resolve().parents[2]
RESULTADOS = ROOT / "documentacion" / "solucion" / "s3Resultados.json"
OUT = ROOT / "tesis" / "figuras"
NOMBRE = "dosis_respuesta_r4.svg"
DOSIS_KIB = {"S0": 0.436, "S4": 4.448, "S16": 16.448, "S64": 64.448}
MARGEN_H1 = 0.005
HEIGHT = 470
X0, X1 = 120, 880          # área de trazado
Y0, Y1 = 30, 400
XMAX = 70.0
YMIN, YMAX = -2.0, 0.6     # en %


def puntos(r):
    """[(dosis, x_kib, efecto %, (bajo %, alto %), confianza)]."""
    h1 = r["h1"]["principal"]
    out = [("S0", DOSIS_KIB["S0"], 100 * h1["hl_relativo"], tuple(100 * v for v in h1["ic90_relativo"]), 90)]
    for d in ("S4", "S16", "S64"):
        m = r["h3"][d]["cpu_namespace"]
        out.append((d, DOSIS_KIB[d], 100 * m["hl_relativo"], tuple(100 * v for v in m["ic95_relativo"]), 95))
    return out


def recta(r, pts):
    """(pendiente log por KiB, (bajo, alto), ancla (x, log)) de H2."""
    h2 = r["h2"]["cpu_namespace"]
    xs = [x for _, x, _, _, _ in pts]
    logs = [math.log1p(e / 100) for _, _, e, _, _ in pts]
    ancla = (sum(xs) / len(xs), sum(logs) / len(logs))
    return h2["pendiente_log_por_kib"], tuple(h2["ic95"]), ancla


def sx(x):
    return X0 + (X1 - X0) * x / XMAX


def sy(y):
    return Y0 + (Y1 - Y0) * (YMAX - y) / (YMAX - YMIN)


def svg(r):
    pts = puntos(r)
    b, (b_lo, b_hi), (xa, la) = recta(r, pts)
    h2 = r["h2"]["cpu_namespace"]
    us = -1e6 * h2["por_kib_y_pedido"]
    us_lo, us_hi = sorted(-1e6 * v for v in h2["ic95_por_kib_y_pedido"])
    body = []
    # Rejilla y ejes, recesivos.
    for y in (0.5, 0.0, -0.5, -1.0, -1.5, -2.0):
        body.append(f'  <line x1="{X0}" y1="{sy(y):.1f}" x2="{X1}" y2="{sy(y):.1f}" stroke="{AXIS}" stroke-width="{1.5 if y == 0 else 0.8}"'
                    f'{"" if y == 0 else " stroke-dasharray=\"3 5\""}/>')
        body.append(svg_text(X0 - 12, sy(y) + 6, f"{number(y, sign=y != 0)} %", "muted", "end"))
    for x in (0, 16, 32, 48, 64):
        body.append(f'  <line x1="{sx(x):.1f}" y1="{Y1}" x2="{sx(x):.1f}" y2="{Y1 + 6}" stroke="{AXIS}" stroke-width="1"/>')
        body.append(svg_text(sx(x), Y1 + 28, f"{x}", "muted", "middle"))
    body.append(svg_text((X0 + X1) / 2, Y1 + 60, "KiB que la proyección deja de transferir por pedido", None, "middle"))
    body.append(f'  <text x="26" y="{(Y0 + Y1) / 2:.1f}" transform="rotate(-90 26 {(Y0 + Y1) / 2:.1f})" text-anchor="middle">'
                "CPU del espacio de nombres por pedido</text>")
    # Banda de equivalencia de H1 en la dosis nula.
    m = 100 * MARGEN_H1
    body.append(f'  <rect x="{sx(0) + 1:.1f}" y="{sy(m):.1f}" width="{sx(3.2) - sx(0):.1f}" height="{sy(-m) - sy(m):.1f}" fill="{DECREASE}" fill-opacity="0.10"/>')
    body.append(svg_text(sx(3.6), sy(m) + 2, "equivalencia ±0,5 %", "muted"))
    # Banda y recta de H2, ancladas en la media de las dosis.
    def linea(pend, x):
        return 100 * math.expm1(la + pend * (x - xa))
    xs = [0.0, XMAX * 0.98]
    malla = [xs[1] * i / 40 for i in range(41)]
    borde_sup = [(x, max(linea(b_lo, x), linea(b_hi, x))) for x in malla]
    borde_inf = [(x, min(linea(b_lo, x), linea(b_hi, x))) for x in malla]
    poligono = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in borde_sup + borde_inf[::-1])
    body.append(f'  <polygon points="{poligono}" fill="{MUTED}" fill-opacity="0.12"/>')
    body.append(f'  <line x1="{sx(xs[0]):.1f}" y1="{sy(linea(b, xs[0])):.1f}" x2="{sx(xs[1]):.1f}" y2="{sy(linea(b, xs[1])):.1f}"'
                f' stroke="{MUTED}" stroke-width="2"/>')
    # Puntos por dosis con su intervalo y su valor.
    for d, x, e, (lo, hi), conf in pts:
        body.append(f'  <line x1="{sx(x):.1f}" y1="{sy(hi):.1f}" x2="{sx(x):.1f}" y2="{sy(lo):.1f}" stroke="{DECREASE}" stroke-width="2"/>')
        for yy in (lo, hi):
            body.append(f'  <line x1="{sx(x) - 6:.1f}" y1="{sy(yy):.1f}" x2="{sx(x) + 6:.1f}" y2="{sy(yy):.1f}" stroke="{DECREASE}" stroke-width="2"/>')
        body.append(f'  <circle cx="{sx(x):.1f}" cy="{sy(e):.1f}" r="5.5" fill="{DECREASE}" stroke="#ffffff" stroke-width="2"/>')
        if d == "S64":
            body.append(svg_text(sx(x) - 14, sy(e) + 6, f"{number(e, 2, sign=True)} %", None, "end"))
        elif d != "S0":
            body.append(svg_text(sx(x) + 14, sy(e) - 10, f"{number(e, 2, sign=True)} %", None, "start"))
    # Anotación del costo por KiB.
    body.append(svg_text(sx(2), sy(-1.18), f"pendiente: {number(us, 1)} µs de CPU por KiB y pedido", "bold"))
    body.append(svg_text(sx(2), sy(-1.18) + 24, f"IC 95 % [{number(us_lo, 1)}; {number(us_hi, 1)}], {h2['n']} bloques", "muted"))
    titulo = "Dosis y respuesta de R4: efecto de la proyección en el CPU del espacio de nombres por pedido"
    return svg_document(HEIGHT, body, titulo)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    resultados = Path(argv[0]) if argv else RESULTADOS
    salida = Path(argv[1]) if len(argv) > 1 else OUT
    texto = svg(json.loads(resultados.read_text()))
    (salida / NOMBRE).write_text(texto)
    print(salida / NOMBRE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
