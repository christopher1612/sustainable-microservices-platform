"""Vector figures of R2 for the manuscript: Campaign 3 (native) against Campaign 2 (proxy).

    python plataforma/entorno/figuras_campana3.py [campana3.json [campana3Resultados.json [campana2.json [campana2Resultados.json [out_dir]]]]]
    rsvg-convert -f pdf -o tesis/figuras/<name>.pdf tesis/figuras/<name>.svg

Two figures:

- cpu_por_pedido_r2.svg: CPU time per order of orders, user and the pair at 10 users,
  as bars from zero for the reference, R2 through a proxy (Campaign 2) and native R2
  (Campaign 3), with each change against its own reference and its interval. The
  reference bar is the Campaign 3 one; both campaigns measured their own reference, and
  the figure states the largest gap between them. Building it fails if that gap exceeds
  REFERENCE_TOLERANCE, because one shared bar would then misrepresent the proxy arm.
- efectos_r2_bloques.svg: relative change native R2 - reference of every metric at 10
  and 20 users, grouped as CPU time, RAPL energy and latency: a bar from zero to the
  Hodges-Lehmann estimate with a whisker for its 95 % interval, on an axis with numeric
  ticks. The per-block values are not drawn (the seven blocks of each level sit within a
  few tenths of a point and would overplot); the text and the caption report them. A note
  gives the Campaign 2 proxy estimate of the pair as contrast.

Block values come from analisis_campana3.block_differences (Campaign 3) and
analisis_campana2.block_differences (Campaign 2) on the raw windows; estimates and
intervals come from the inscribed records. Drawing helpers and style are those of
figuras_campana2.py; layout follows documentacion/README.md 3.1.
"""

import json
import math
import statistics
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from . import analisis_campana2 as a2
    from . import analisis_campana3 as a3
    from .figuras_campana2 import (
        AXIS,
        DECREASE,
        INCREASE,
        INK,
        OUT,
        RAW as RAW2,
        RECORD as RECORD2,
        REFERENCE,
        TREATMENT,
        number,
        percent_with_ci,
        svg_document,
        svg_text,
    )
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno import analisis_campana2 as a2
    from entorno import analisis_campana3 as a3
    from entorno.figuras_campana2 import (
        AXIS,
        DECREASE,
        INCREASE,
        INK,
        OUT,
        RAW as RAW2,
        RECORD as RECORD2,
        REFERENCE,
        TREATMENT,
        number,
        percent_with_ci,
        svg_document,
        svg_text,
    )

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "documentacion" / "solucion" / "campana3.json"
RECORD = ROOT / "documentacion" / "solucion" / "campana3Resultados.json"
LEVEL = 10
LEVELS = (10, 20)
REFERENCE_TOLERANCE = 0.005
PROXY = INCREASE
SECOND_LEVEL_OPACITY = 0.55

DECOMPOSITION = (
    ("cpu_orders", "orders"),
    ("cpu_user", "user"),
    ("cpu_pair", "orders + user"),
)

GROUPS = (
    ("Tiempo de CPU", (
        ("cpu_orders", "CPU de orders"),
        ("cpu_user", "CPU de user"),
        ("cpu_user_db", "CPU de user-db"),
        ("cpu_pair", "CPU de orders + user"),
        ("cpu_namespace", "CPU del namespace"),
    )),
    ("Energía RAPL", (
        ("rapl_package", "RAPL package"),
        ("rapl_dram", "RAPL dram"),
    )),
    ("Latencia de POST /orders", (
        ("order_latency_p50_s", "Latencia p50 de pedido"),
        ("order_latency_p95_s", "Latencia p95 de pedido"),
    )),
)
EFFECTS = tuple(item for _, items in GROUPS for item in items)
SECOND_LEVEL = "#6fb59b"
TICK_STEP = 5
CPU_METRICS = ("cpu_orders", "cpu_user", "cpu_user_db", "cpu_pair", "cpu_namespace")
PRIMARY = "cpu_pair"


def _medians(blocks):
    return statistics.median(b["a"] for b in blocks) * 1000, statistics.median(b["b"] for b in blocks) * 1000


def reference_gap(rows):
    """Largest relative gap between the two campaigns' reference medians."""
    return max(abs(row["reference_c2"] - row["reference"]) / row["reference"] for row in rows)


def decomposition_rows(windows3, levels3, windows2, levels2):
    rows = []
    for metric, label in DECOMPOSITION:
        blocks3 = a3.block_differences(windows3, metric)[LEVEL]
        blocks2 = a2.block_differences(windows2, metric)[LEVEL]
        reference, native = _medians(blocks3)
        reference_c2, proxy = _medians(blocks2)
        rows.append({
            "metric": metric,
            "label": label,
            "reference": reference,
            "reference_c2": reference_c2,
            "proxy": proxy,
            "native": native,
            "proxy_summary": levels2[metric],
            "native_summary": levels3[metric],
            "blocks": (len(blocks2), len(blocks3)),
        })
    return rows


def decomposition_svg(rows):
    """Bars from zero: per-order CPU (ms) of the reference, R2 with proxy and native R2."""
    gap = reference_gap(rows)
    if gap > REFERENCE_TOLERANCE:
        raise ValueError(f"the two references differ by {gap:.2%}; draw each campaign's reference beside its treatment")
    x0, x1 = 170, 560
    top = max(max(r["reference"], r["proxy"], r["native"]) for r in rows)
    scale = (x1 - x0) / top
    bar, inner, group = 24, 4, 30
    y = 86
    blocks2, blocks3 = rows[0]["blocks"]
    body = [
        svg_text(20, 28, f"Tiempo de CPU por pedido (ms) · mediana de los bloques · {LEVEL} usuarios", "muted"),
        svg_text(910, 28, "Cambio frente a su referencia", "muted", "end"),
        svg_text(910, 52, "IC 95 % de Hodges–Lehmann", "muted", "end"),
    ]
    for index, row in enumerate(rows):
        last = index == len(rows) - 1
        if last:
            body.append(f'  <line x1="{x0}" y1="{y - group / 2:.1f}" x2="910" y2="{y - group / 2:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        body.append(svg_text(x0 - 14, y + 1.5 * bar + inner + 6, row["label"], "bold" if last else None, "end"))
        arms = (
            (row["reference"], REFERENCE, "Referencia", None),
            (row["proxy"], PROXY, "R2 con proxy (campaña 2)", row["proxy_summary"]),
            (row["native"], TREATMENT, "R2 nativo (campaña 3)", row["native_summary"]),
        )
        for offset, (value, colour, series, summary) in enumerate(arms):
            top_y = y + offset * (bar + inner)
            length = value * scale
            body.append(f'  <rect x="{x0}" y="{top_y:.1f}" width="{length:.1f}" height="{bar}" rx="4" fill="{colour}"/>')
            tag = f"{number(value, 2)} ms" + (f" · {series}" if index == 0 else "")
            body.append(svg_text(x0 + length + 8, top_y + bar - 6, tag))
            if summary is not None:
                native = offset == 2
                body.append(svg_text(910, top_y + bar - 6, percent_with_ci(summary), "bold" if native else "muted", "end"))
        y += 3 * bar + 2 * inner + group
    axis_bottom = y - group + 6
    body.append(f'  <line x1="{x0}" y1="74" x2="{x0}" y2="{axis_bottom:.1f}" stroke="{INK}" stroke-width="1.5"/>')
    body.append(svg_text(x0, axis_bottom + 22, "0", "muted", "middle"))
    bound = number(math.ceil(gap * 1000) / 10, 1)
    note = (
        f"Referencia: la de la campaña 3; la de la campaña 2 difiere a lo sumo un {bound} %"
        f" · bloques: {blocks2} con proxy, {blocks3} nativo"
    )
    body.append(svg_text(20, axis_bottom + 52, note, "muted"))
    return svg_document(int(axis_bottom + 64), body, "CPU por pedido de orders, user y el par: referencia, R2 con proxy y R2 nativo")


def effects_svg(windows3, levels3, levels2):
    """Relative change of native R2 per metric and level: a bar from zero and its interval.

    Bars encode the Hodges-Lehmann estimate as a length from zero, a thin whisker its 95 %
    interval. The axis spans every interval with numeric ticks every TICK_STEP points.
    The Campaign 2 proxy estimate of the pair goes in a note rather than on the axis:
    at +16 % it would stretch the scale and crowd the native effects together.
    `windows3` is kept for the signature of build(); block values are not drawn.
    """
    label_x, tag_x, x_left, x_right = 208, 220, 272, 690
    values = [0.0]
    for metric, _ in EFFECTS:
        for level in LEVELS:
            values += [v * 100 for v in levels3[str(level)][metric]["relative_ci95"]]
    low = TICK_STEP * math.floor((min(values) - 0.5) / TICK_STEP)
    high = TICK_STEP * math.ceil((max(values) + 0.5) / TICK_STEP)
    scale = (x_right - x_left) / (high - low)

    def px(value):
        return x_left + (value - low) * scale

    zero = px(0)
    sub, bar_h, group_gap, metric_gap = 20, 11, 30, 8
    colours = {LEVELS[0]: DECREASE, LEVELS[1]: SECOND_LEVEL}
    body = [
        svg_text(20, 28, "Cambio por pedido, R2 nativo − referencia (%) · campaña 3", "muted"),
        svg_text(910, 28, "Estimación e IC 95 %", "muted", "end"),
        f'  <rect x="20" y="42" width="14" height="11" rx="2" fill="{colours[LEVELS[0]]}"/>',
        svg_text(40, 52, f"{LEVELS[0]} usuarios", "muted"),
        f'  <rect x="150" y="42" width="14" height="11" rx="2" fill="{colours[LEVELS[1]]}"/>',
        svg_text(170, 52, f"{LEVELS[1]} usuarios", "muted"),
        svg_text(290, 52, "barra: estimación de Hodges–Lehmann · línea: IC 95 %", "muted"),
    ]
    marks = []
    y = 84
    top = y
    for group, items in GROUPS:
        body.append(svg_text(20, y + 4, group, "bold"))
        y += 22
        for metric, label in items:
            primary = metric == PRIMARY
            body.append(svg_text(label_x, y + sub * (len(LEVELS) - 1) / 2 + 2, label, "bold" if primary else None, "end"))
            for level in LEVELS:
                row = levels3[str(level)][metric]
                series = f'data-series="{metric} {level}"'
                estimate = px(row["relative"] * 100)
                ci_low, ci_high = (px(v * 100) for v in row["relative_ci95"])
                left, width = min(estimate, zero), abs(zero - estimate)
                body.append(svg_text(tag_x, y + 2, f"{level} u", "muted"))
                marks.append(f'  <rect {series} x="{left:.1f}" y="{y - bar_h / 2 - 2:.1f}" width="{width:.1f}" height="{bar_h}" rx="2" fill="{colours[level]}"/>')
                mid = y - 2
                marks.append(f'  <line {series} x1="{ci_low:.1f}" y1="{mid:.1f}" x2="{ci_high:.1f}" y2="{mid:.1f}" stroke="{INK}" stroke-width="1.5"/>')
                for end in (ci_low, ci_high):
                    marks.append(f'  <line x1="{end:.1f}" y1="{mid - 4:.1f}" x2="{end:.1f}" y2="{mid + 4:.1f}" stroke="{INK}" stroke-width="1.5"/>')
                body.append(svg_text(910, y + 2, percent_with_ci(row), "bold" if primary and level == LEVEL else None, "end"))
                y += sub
            y += metric_gap
        y += group_gap - metric_gap
    bottom = y - group_gap + 6
    axis = [f'  <line x1="{x_left}" y1="{bottom:.1f}" x2="{x_right}" y2="{bottom:.1f}" stroke="{AXIS}" stroke-width="1"/>']
    for tick in range(int(low), int(high) + 1, TICK_STEP):
        x = px(tick)
        axis.append(f'  <line x1="{x:.1f}" y1="{bottom:.1f}" x2="{x:.1f}" y2="{bottom + 6:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        axis.append(svg_text(x, bottom + 26, f"{number(tick, decimals=0, sign=tick > 0)} %", "muted", "middle"))
    body.insert(7, f'  <line id="zero" x1="{zero:.1f}" y1="{top - 10}" x2="{zero:.1f}" y2="{bottom:.1f}" stroke="{INK}" stroke-width="1.5"/>')
    body[8:8] = axis
    body.extend(marks)
    body.append(svg_text(zero - 10, bottom + 52, "← reducción", "muted", "end"))
    note = f"Con R2 con proxy (campaña 2, {LEVEL} usuarios), la CPU de orders + user aumentaba un {percent_with_ci(levels2[PRIMARY])}"
    body.append(svg_text(20, bottom + 82, note, "muted"))
    return svg_document(int(bottom + 96), body, "Cambio relativo de R2 nativo por métrica y nivel")


def build(raw3, record3, raw2, record2):
    windows3, windows2 = a2.windows_of(raw3), a2.windows_of(raw2)
    levels3, levels2 = record3["analisis"]["levels"], record2["analisis"]["levels"][str(LEVEL)]
    rows = decomposition_rows(windows3, levels3[str(LEVEL)], windows2, levels2)
    return {
        "cpu_por_pedido_r2.svg": decomposition_svg(rows),
        "efectos_r2_bloques.svg": effects_svg(windows3, levels3, levels2),
    }


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    defaults = (RAW, RECORD, RAW2, RECORD2, OUT)
    paths = [Path(args[i]) if len(args) > i else default for i, default in enumerate(defaults)]
    raw3, record3, raw2, record2 = (json.loads(path.read_text()) for path in paths[:4])
    figures = build(raw3, record3, raw2, record2)
    for name, svg in figures.items():
        (paths[4] / name).write_text(svg)
        print(paths[4] / name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
