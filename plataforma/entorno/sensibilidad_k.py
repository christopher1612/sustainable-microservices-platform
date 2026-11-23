"""Sensitivity of the call-share threshold k on the recorded traces (S10).

    python plataforma/entorno/sensibilidad_k.py [--output PATH]   # write the report
    python plataforma/entorno/sensibilidad_k.py --check [--output PATH]

For every complete window of Sock Shop (census, and the coverage cells of the
reference, R2 and R4 images) and Online Boutique (complete cells), k is swept
over a fine grid. Activation is decided by the engine itself (motor.evaluar):
the grid is handed to it in place of the inscribed k for one call, so R1/R2
fire on p(e) >= k/n and R4 on r(e) >= k/n exactly as in a normal run. The
report records the fired edges per k, the critical k of each edge
(k*(e) = p(e) * n, the largest k at which it still fires), its margin to the
nearest inscribed k, the stability across windows, and the agreement with the
naive rule "always select the edge with most calls". The naive rule never
abstains; the engine abstains when no edge concentrates calls relative to n.

--check recomputes the report and exits 1 if it differs from the stored one.
"""

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from ..dependencias.ventanas import payload_de_filas
    from . import recalcular_boutique, recalcular_cobertura
    from .admision import grafo_java
    from ..informe import informe_de_fuentes
    from ..motor import evaluar as engine
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from dependencias.ventanas import payload_de_filas
    from entorno import recalcular_boutique, recalcular_cobertura
    from entorno.admision import grafo_java
    from informe import informe_de_fuentes
    from motor import evaluar as engine

ROOT = Path(__file__).resolve().parents[2]
SOLUTION = ROOT / "documentacion" / "solucion"
COVERAGE = recalcular_cobertura.CELDAS
COVERAGE_SPANS = recalcular_cobertura.SPANS
CENSUS = SOLUTION / "aristasCenso.json"
BOUTIQUE = recalcular_boutique.CELDAS
BOUTIQUE_SPANS = recalcular_boutique.SPANS
OUTPUT = SOLUTION / "sensibilidadK.json"

INSCRIBED_K = tuple(engine.INSCRIBED_K)
CALL_RULES = ("R1", "R2")
COMPARED_RULES = {"R1", "R2", "R4"}
NAIVE_RULE = "select always the edge with most calls (one edge, never abstains)"


def make_grid(start=1.0, stop=10.0, step=0.25, extra=INSCRIBED_K):
    """Fine k grid from start to stop, plus the inscribed k, sorted and exact."""
    first, last, inc = Fraction(str(start)), Fraction(str(stop)), Fraction(str(step))
    values = {first + inc * i for i in range(int((last - first) / inc) + 1)}
    values |= {Fraction(k) for k in extra}
    return tuple(float(v) for v in sorted(values))


DEFAULT_GRID = make_grid()


def _edge_name(row):
    return f"{row['source']}->{row['target']}"


def engine_firing(aristas, ks=INSCRIBED_K):
    """Run the engine with thresholds ks; return {rule: {edge: [k exceeded]}}, R4 None without bytes."""
    verdict = engine.evaluar({"aristas": aristas, "completo": True}, k=ks)
    fired = {"R1_R2": {}, "R4": {}}
    by_rule = {}
    for item in verdict["recomendaciones"]:
        by_rule.setdefault(item["regla"], {})[_edge_name(item)] = list(item["k_superados"])
    if by_rule.get("R1", {}) != by_rule.get("R2", {}):
        raise ValueError("R1 and R2 fired on different edges")
    fired["R1_R2"] = by_rule.get("R1", {})
    without_bytes = any(item.get("motivo") == "r4_sin_bytes_de_arista" for item in verdict["silencio"])
    fired["R4"] = None if without_bytes else by_rule.get("R4", {})
    return fired


def _nearest_inscribed(k_exact):
    return min(INSCRIBED_K, key=lambda k: (abs(k_exact - k), k))


def _critical(share, n):
    k_exact = share * n
    nearest = _nearest_inscribed(k_exact)
    return round(float(k_exact), 4), nearest, round(float(k_exact - nearest), 4)


def naive_choice(aristas):
    """The naive baseline: the edge(s) with most calls; ties leave no unique choice."""
    live = [row for row in aristas if row.get("calls", 0) > 0]
    if not live:
        return {"candidates": [], "unique": False, "calls": 0}
    top = max(row["calls"] for row in live)
    candidates = sorted(_edge_name(row) for row in live if row["calls"] == top)
    return {"candidates": candidates, "unique": len(candidates) == 1, "calls": top}


def compare_with_naive(engine_edges, naive_candidates):
    """Label how the engine's fired set relates to the naive selection."""
    engine_set, naive_set = set(engine_edges), set(naive_candidates)
    if not engine_set:
        return "engine_abstains"
    if len(naive_set) == 1:
        if engine_set == naive_set:
            return "agree"
        if naive_set < engine_set:
            return "naive_within_engine"
        return "disagree"
    if engine_set == naive_set:
        return "agree_on_tie"
    if engine_set & naive_set:
        return "partial_on_tie"
    return "disagree"


def analyze_window(aristas, grid=DEFAULT_GRID):
    """Sweep k over grid for one window and compare with the naive rule."""
    live = [row for row in aristas if row.get("calls", 0) > 0]
    n = len(live)
    total_calls = sum(row["calls"] for row in live)
    with_bytes = bool(live) and all(row.get("bytes") is not None for row in live)
    total_bytes = sum(row["bytes"] for row in live) if with_bytes else None
    inscribed = engine_firing(live, INSCRIBED_K)
    swept = engine_firing(live, grid)

    edges = []
    for row in sorted(live, key=lambda r: (-r["calls"], _edge_name(r))):
        name = _edge_name(row)
        share = Fraction(row["calls"], total_calls)
        k_crit, nearest, margin = _critical(share, n)
        grid_fired = swept["R1_R2"].get(name, [])
        entry = {
            "edge": name,
            "calls": row["calls"],
            "p": round(float(share), 4),
            "k_critical": k_crit,
            "nearest_inscribed_k": nearest,
            "margin": margin,
            "inscribed_fired": inscribed["R1_R2"].get(name, []),
            "max_grid_k_fired": max(grid_fired) if grid_fired else None,
        }
        if with_bytes:
            byte_share = Fraction(row["bytes"], total_bytes)
            k_crit_b, nearest_b, margin_b = _critical(byte_share, n)
            byte_fired = swept["R4"].get(name, [])
            entry.update(
                {
                    "bytes": row["bytes"],
                    "r": round(float(byte_share), 4),
                    "k_critical_bytes": k_crit_b,
                    "nearest_inscribed_k_bytes": nearest_b,
                    "margin_bytes": margin_b,
                    "inscribed_fired_bytes": inscribed["R4"].get(name, []),
                    "max_grid_k_fired_bytes": max(byte_fired) if byte_fired else None,
                }
            )
        edges.append(entry)

    naive = naive_choice(live)
    sweep = []
    labels = {}
    for k in grid:
        call_fired = sorted(name for name, ks in swept["R1_R2"].items() if k in ks)
        byte_fired = None if swept["R4"] is None else sorted(name for name, ks in swept["R4"].items() if k in ks)
        label = compare_with_naive(call_fired, naive["candidates"])
        labels[label] = labels.get(label, 0) + 1
        sweep.append(
            {
                "k": k,
                "r1_r2": call_fired,
                "r1_r2_count": len(call_fired),
                "r4": byte_fired,
                "r4_count": None if byte_fired is None else len(byte_fired),
                "label": label,
            }
        )
    agreement = []
    for k in INSCRIBED_K:
        fired = sorted(name for name, ks in inscribed["R1_R2"].items() if k in ks)
        agreement.append(
            {
                "k": k,
                "engine": fired,
                "naive": naive["candidates"],
                "naive_unique": naive["unique"],
                "label": compare_with_naive(fired, naive["candidates"]),
            }
        )
    over_grid = {label: labels[label] for label in sorted(labels)}
    over_grid["naive_abstains"] = 0 if naive["candidates"] else len(grid)
    return {
        "n": n,
        "total_calls": total_calls,
        "total_bytes": total_bytes,
        "edges": edges,
        "sweep": sweep,
        "naive": naive,
        "agreement": agreement,
        "agreement_over_grid": over_grid,
    }


def stability(windows):
    """Compare fired sets and critical k across the windows of one group."""
    names = sorted(windows)
    if not names:
        return {"same_fired_set_at_every_k": True, "unstable_k": [], "unstable_k_r4": [], "inscribed": [], "edges": []}
    grid = [step["k"] for step in windows[names[0]]["sweep"]]
    unstable, unstable_r4 = [], []
    for i, k in enumerate(grid):
        call_sets = {tuple(windows[w]["sweep"][i]["r1_r2"]) for w in names}
        byte_sets = {tuple(windows[w]["sweep"][i]["r4"] or ()) for w in names if windows[w]["sweep"][i]["r4"] is not None}
        if len(call_sets) > 1:
            unstable.append(k)
        if len(byte_sets) > 1:
            unstable_r4.append(k)
    inscribed = []
    for j, k in enumerate(INSCRIBED_K):
        sets = sorted({tuple(windows[w]["agreement"][j]["engine"]) for w in names})
        labels = sorted({windows[w]["agreement"][j]["label"] for w in names})
        inscribed.append({"k": k, "same_set": len(sets) == 1, "sets": [list(s) for s in sets], "labels": labels})
    rows = {}
    for w in names:
        for entry in windows[w]["edges"]:
            rows.setdefault(entry["edge"], []).append(entry)
    edges = []
    for name in sorted(rows, key=lambda e: (-max(r["k_critical"] for r in rows[e]), e)):
        entries = rows[name]
        item = {
            "edge": name,
            "windows": len(entries),
            "p_min": min(r["p"] for r in entries),
            "p_max": max(r["p"] for r in entries),
            "k_critical_min": min(r["k_critical"] for r in entries),
            "k_critical_max": max(r["k_critical"] for r in entries),
            "inscribed_fired": sorted({tuple(r["inscribed_fired"]) for r in entries}),
        }
        if all("k_critical_bytes" in r for r in entries):
            item["k_critical_bytes_min"] = min(r["k_critical_bytes"] for r in entries)
            item["k_critical_bytes_max"] = max(r["k_critical_bytes"] for r in entries)
            item["inscribed_fired_bytes"] = sorted({tuple(r["inscribed_fired_bytes"]) for r in entries})
        item["inscribed_fired"] = [list(t) for t in item["inscribed_fired"]]
        if "inscribed_fired_bytes" in item:
            item["inscribed_fired_bytes"] = [list(t) for t in item["inscribed_fired_bytes"]]
        edges.append(item)
    return {
        "same_fired_set_at_every_k": not unstable,
        "unstable_k": unstable,
        "unstable_k_r4": unstable_r4,
        "inscribed": inscribed,
        "edges": edges,
    }


def _rules(recomendacion):
    return [rule for rule in recalcular_cobertura._reglas(recomendacion) if rule[0] in COMPARED_RULES]


def _relative(path):
    path = Path(path).resolve()
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name


def _group(name, source, windows):
    return {"group": name, "source": source, "windows": windows, "stability": stability(windows)}


def sock_shop(coverage=COVERAGE, coverage_spans=COVERAGE_SPANS, census=CENSUS, grid=DEFAULT_GRID):
    """Census points (aggregated record) and coverage cells rebuilt from raw client spans."""
    groups, excluded = [], []
    census_windows = {}
    for point in json.loads(Path(census).read_text())["puntos"]:
        graph = point["grafo"]
        name = str(point["usuarios"])
        if point.get("bloqueado") or not graph.get("completo"):
            excluded.append({"group": "census", "window": name, "reason": "incomplete_or_blocked"})
            continue
        window = analyze_window(graph["aristas"], grid)
        current = engine.evaluar({"aristas": graph["aristas"], "completo": True})
        window["record_check"] = {
            "edges_equal": True,
            "rules_equal": _rules({"recomendaciones": graph["recomendaciones"]}) == _rules(current),
        }
        census_windows[name] = window
    groups.append(_group("census", _relative(census), census_windows))

    rows = recalcular_cobertura._leer_filas(Path(coverage_spans))
    by_condition = {}
    for cell in json.loads(Path(coverage).read_text())["celdas"]:
        name = str(cell["usuarios"])
        if not cell.get("censo"):
            excluded.append({"group": cell["condicion"], "window": name, "reason": "not_a_census"})
            continue
        cell_rows = rows.get((cell["condicion"], cell["usuarios"]), [])
        plateau = edges_from_jaeger(payload_de_filas([r for r in cell_rows if r["tramo"] == "meseta"]))
        aristas = grafo_java(plateau, [])["aristas"]
        window = analyze_window(aristas, grid)
        window["record_check"] = {
            "edges_equal": [(r["target"], r["calls"], r["bytes"]) for r in aristas]
            == [(r["target"], r["calls"], r["bytes"]) for r in cell["aristas"]],
            "rules_equal": _rules(engine.evaluar({"aristas": aristas, "completo": True})) == _rules(cell["recomendacion"]),
        }
        by_condition.setdefault(cell["condicion"], {})[name] = window
    for condition in sorted(by_condition):
        groups.append(_group(condition, _relative(coverage_spans), by_condition[condition]))
    return {"system": "sock_shop", "groups": groups, "excluded": excluded}


def online_boutique(cells=BOUTIQUE, spans=BOUTIQUE_SPANS, grid=DEFAULT_GRID):
    """Complete Online Boutique cells rebuilt from raw client spans with the capture reader."""
    rows = recalcular_boutique._leer_filas(Path(spans))
    windows, excluded = {}, []
    for cell in json.loads(Path(cells).read_text())["celdas"]:
        name = f"{cell['nivel']}/{cell['repeticion']}"
        if not cell["completitud"]["completo"]:
            excluded.append({"group": "complete_cells", "window": name, "reason": cell["completitud"]["motivos"]})
            continue
        cell_rows = rows.get((cell["nivel"], cell["repeticion"]), [])
        plateau = payload_de_filas([r for r in cell_rows if r["tramo"] == "meseta"])
        report = informe_de_fuentes(plateau, "", None, None, None, completo=True)
        window = analyze_window(report["aristas"], grid)
        stored = [(r["source"], r["target"], r["llamadas"]) for r in cell["aristas"]]
        window["record_check"] = {
            "edges_equal": window["n"] == cell["n"]
            and sorted((r["source"], r["target"], r["calls"]) for r in report["aristas"]) == sorted(stored),
            "rules_equal": _rules(report["recomendacion"]) == _rules(cell["recomendacion"]),
        }
        windows[name] = window
    return {
        "system": "online_boutique",
        "groups": [_group("complete_cells", _relative(spans), windows)],
        "excluded": excluded,
    }


def build_report(grid=DEFAULT_GRID):
    return {
        "version": 1,
        "spec": "S10",
        "predicate": {
            "R1_R2": "p(e) >= k/n, p(e) = calls(e) / sum calls",
            "R4": "r(e) >= k/n, r(e) = bytes(e) / sum bytes",
            "n": "|E|, application edges with calls > 0",
            "k_critical": "p(e) * n (r(e) * n for R4): largest k at which the edge still fires",
            "margin": "k_critical - nearest inscribed k (ties go to the smaller k)",
        },
        "inscribed_k": list(INSCRIBED_K),
        "grid": list(grid),
        "naive_rule": NAIVE_RULE,
        "systems": [sock_shop(grid=grid), online_boutique(grid=grid)],
    }


def compare_reports(stored, recomputed, path="$"):
    """Return the JSON paths where two reports differ, in sorted key order."""
    if isinstance(stored, dict) and isinstance(recomputed, dict):
        diffs = []
        for key in sorted(set(stored) | set(recomputed)):
            child = f"{path}.{key}"
            if key not in stored or key not in recomputed:
                diffs.append(child)
            else:
                diffs.extend(compare_reports(stored[key], recomputed[key], child))
        return diffs
    if isinstance(stored, list) and isinstance(recomputed, list):
        if len(stored) != len(recomputed):
            return [path]
        diffs = []
        for i, (a, b) in enumerate(zip(stored, recomputed)):
            diffs.extend(compare_reports(a, b, f"{path}[{i}]"))
        return diffs
    if type(stored) is not type(recomputed) or stored != recomputed:
        return [path]
    return []


def _serialize(report):
    return json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true", help="recompute and compare with --output")
    args = parser.parse_args(argv)
    recomputed = json.loads(_serialize(build_report()))
    if args.check:
        stored = json.loads(args.output.read_text())
        diffs = compare_reports(stored, recomputed)
        for diff in diffs:
            print(f"differs: {diff}")
        print(json.dumps({"report": _relative(args.output), "equal": not diffs, "differences": len(diffs)}))
        return 1 if diffs else 0
    args.output.write_text(_serialize(recomputed))
    print(json.dumps({"report": _relative(args.output), "written": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
