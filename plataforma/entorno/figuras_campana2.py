"""Vector figures of Campaign 2 for the manuscript, built from the raw capture.

    python plataforma/entorno/figuras_campana2.py [campana2.json [campana2Resultados.json [out_dir]]]
    rsvg-convert -f pdf -o <out_dir>/<name>.pdf <out_dir>/<name>.svg

Two figures at 10 users (the level with a confirmatory test). The manuscript now draws
R2 from Campaign 3 (figuras_campana3.py owns cpu_por_pedido_r2 and efectos_r2_bloques),
so these keep a "_campana2" suffix and are not part of the manuscript:

- cpu_por_pedido_r2_campana2.svg: CPU time per order of orders, user and the pair, reference
  against R2, as bars from zero with the relative change and its interval.
- efectos_r2_bloques_campana2.svg: relative change R2 - reference of every metric, one dot per
  paired block and the Hodges-Lehmann estimate with its interval, around zero.

Block values come from analisis_campana2.block_differences on the raw windows; the
estimates and intervals come from the inscribed record. Labels are in Spanish because
the figures go into the Spanish manuscript. Layout follows documentacion/README.md 3.1:
159 mm wide, direct labels instead of a legend box, no gridlines, 18 px text in a
920-unit viewBox (about 8.8 pt printed).
"""

import json
import statistics
import sys
from pathlib import Path
from xml.sax.saxutils import escape

if __package__ and "." in __package__:
    from .analisis_campana2 import block_differences, windows_of
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno.analisis_campana2 import block_differences, windows_of

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "documentacion" / "solucion" / "campana2.json"
RECORD = ROOT / "documentacion" / "solucion" / "campana2Resultados.json"
OUT = ROOT / "tesis" / "figuras"
LEVEL = 10

WIDTH = 920
REFERENCE = "#a3adba"
TREATMENT = "#047857"
DECREASE = "#047857"
INCREASE = "#b45309"
INK = "#0f172a"
MUTED = "#475569"
AXIS = "#94a3b8"

STYLE = f"""  <style>
    text {{ font-family: "Liberation Sans", Helvetica, Arial, sans-serif; fill: {INK}; font-size: 18px; }}
    .muted {{ fill: {MUTED}; }}
    .bold {{ font-weight: 700; }}
  </style>"""

DECOMPOSITION = (
    ("cpu_orders", "orders"),
    ("cpu_user", "user"),
    ("cpu_pair", "orders + user"),
)

EFFECTS = (
    ("cpu_orders", "CPU de orders"),
    ("cpu_user", "CPU de user"),
    ("cpu_pair", "CPU de orders + user"),
    ("cpu_namespace", "CPU del namespace"),
    ("rapl_package", "RAPL package"),
    ("rapl_dram", "RAPL dram"),
    ("order_latency_p50_s", "Latencia p50 de pedido"),
    ("order_latency_p95_s", "Latencia p95 de pedido"),
)


def number(value, decimals=1, sign=False):
    """Spanish decimal comma and a true minus sign."""
    text = f"{value:+.{decimals}f}" if sign else f"{value:.{decimals}f}"
    return text.replace("-", "−").replace(".", ",")


def percent_with_ci(row):
    low, high = row["relative_ci95"]
    return f"{number(row['relative'] * 100, sign=True)} % [{number(low * 100, sign=True)}; {number(high * 100, sign=True)}]"


def svg_document(height, body, title):
    mm = 159 * height / WIDTH
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="159mm" height="{mm:.1f}mm"'
        f' role="img" aria-label="{escape(title)}">\n'
        f"{STYLE}\n"
        f'  <rect width="{WIDTH}" height="{height}" fill="#ffffff"/>\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


def svg_text(x, y, content, cls=None, anchor=None):
    attrs = f'x="{x:.1f}" y="{y:.1f}"'
    if cls:
        attrs += f' class="{cls}"'
    if anchor:
        attrs += f' text-anchor="{anchor}"'
    return f"  <text {attrs}>{escape(content)}</text>"


def block_rows(windows, metric, level=LEVEL):
    return block_differences(windows, metric).get(level, [])


def decomposition_svg(windows, levels):
    """Bars from zero: per-order CPU (ms), reference and R2, with the relative change."""
    rows = []
    for metric, label in DECOMPOSITION:
        blocks = block_rows(windows, metric)
        rows.append({
            "label": label,
            "a": statistics.median(b["a"] for b in blocks) * 1000,
            "b": statistics.median(b["b"] for b in blocks) * 1000,
            "summary": levels[metric],
        })
    x0, x1 = 170, 600
    top = max(max(r["a"], r["b"]) for r in rows)
    scale = (x1 - x0) / top
    bar, gap, group = 28, 4, 34
    y = 74
    body = [
        svg_text(x0, 28, f"Tiempo de CPU por pedido (ms) · mediana de {len(block_rows(windows, 'cpu_pair'))} bloques · {LEVEL} usuarios", "muted"),
        svg_text(910, 28, "R2 − referencia", "muted", "end"),
        svg_text(910, 52, "IC de Hodges–Lehmann", "muted", "end"),
    ]
    for index, row in enumerate(rows):
        if index == len(rows) - 1:
            body.append(f'  <line x1="{x0}" y1="{y - group / 2:.1f}" x2="910" y2="{y - group / 2:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        centre = y + bar + gap / 2
        body.append(svg_text(x0 - 14, centre + 6, row["label"], "bold" if index == len(rows) - 1 else None, "end"))
        for offset, (value, colour, series) in enumerate(((row["a"], REFERENCE, "referencia"), (row["b"], TREATMENT, "R2"))):
            top_y = y + offset * (bar + gap)
            length = value * scale
            body.append(f'  <rect x="{x0}" y="{top_y:.1f}" width="{length:.1f}" height="{bar}" rx="4" fill="{colour}"/>')
            tag = f"{number(value, 2)} ms" + (f" · {series}" if index == 0 else "")
            body.append(svg_text(x0 + length + 8, top_y + bar - 8, tag))
        body.append(svg_text(910, centre + 6, percent_with_ci(row["summary"]), "bold", "end"))
        y += 2 * bar + gap + group
    axis_bottom = y - group + 6
    body.append(f'  <line x1="{x0}" y1="62" x2="{x0}" y2="{axis_bottom:.1f}" stroke="{INK}" stroke-width="1.5"/>')
    body.append(svg_text(x0, axis_bottom + 22, "0", "muted", "middle"))
    return svg_document(int(axis_bottom + 34), body, "CPU por pedido de orders, user y el par, referencia frente a R2")


def effects_svg(windows, levels):
    """Relative change per metric: one dot per block, the estimate and its interval."""
    x_left, x_right = 270, 700
    low, high = -25.0, 62.0
    scale = (x_right - x_left) / (high - low)

    def px(value):
        return x_left + (value - low) * scale

    step = 46
    top = 96
    body = [
        svg_text(x_left, 28, f"Cambio por pedido, R2 − referencia (%) · {LEVEL} usuarios", "muted"),
        svg_text(910, 28, "Estimación e IC", "muted", "end"),
        svg_text(x_left, 52, "Círculos: bloques pareados · barra: estimación de Hodges–Lehmann", "muted"),
    ]
    zero = px(0)
    bottom = top + step * len(EFFECTS) - step / 2
    body.append(f'  <line x1="{zero:.1f}" y1="{top - 24}" x2="{zero:.1f}" y2="{bottom:.1f}" stroke="{INK}" stroke-width="1.5"/>')
    body.append(svg_text(zero, bottom + 24, "0", "muted", "middle"))
    for index, (metric, label) in enumerate(EFFECTS):
        row = levels[metric]
        y = top + index * step
        colour = DECREASE if row["relative"] < 0 else INCREASE
        primary = metric == "cpu_pair"
        body.append(svg_text(x_left - 18, y + 6, label, "bold" if primary else None, "end"))
        for block in block_rows(windows, metric):
            value = block["diff"] / block["a"] * 100
            body.append(f'  <circle cx="{px(value):.1f}" cy="{y + 12:.1f}" r="3.5" fill="none" stroke="{colour}" stroke-width="1.5" opacity="0.7"/>')
        ci_low, ci_high = (v * 100 for v in row["relative_ci95"])
        body.append(f'  <line x1="{px(ci_low):.1f}" y1="{y - 2:.1f}" x2="{px(ci_high):.1f}" y2="{y - 2:.1f}" stroke="{colour}" stroke-width="3"/>')
        body.append(f'  <rect x="{px(row["relative"] * 100) - 2:.1f}" y="{y - 10:.1f}" width="4" height="16" rx="1" fill="{colour}"/>')
        body.append(svg_text(910, y + 6, percent_with_ci(row), "bold" if primary else None, "end"))
    return svg_document(int(bottom + 36), body, "Cambio relativo de R2 por métrica y por bloque")


def build(raw, record):
    windows = windows_of(raw)
    levels = record["analisis"]["levels"][str(LEVEL)]
    return {
        "cpu_por_pedido_r2_campana2.svg": decomposition_svg(windows, levels),
        "efectos_r2_bloques_campana2.svg": effects_svg(windows, levels),
    }


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    raw_path = Path(args[0]) if args else RAW
    record_path = Path(args[1]) if len(args) > 1 else RECORD
    out_dir = Path(args[2]) if len(args) > 2 else OUT
    figures = build(json.loads(raw_path.read_text()), json.loads(record_path.read_text()))
    for name, svg in figures.items():
        (out_dir / name).write_text(svg)
        print(out_dir / name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
