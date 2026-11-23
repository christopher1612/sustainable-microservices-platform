"""Inscribed paired analysis for Campaign 2 (D8, D9, D10).

Per block, the difference B - A between the means of the two windows of each
condition, at every reporting level. Exact two-sided Wilcoxon signed-rank and
Hodges-Lehmann with its 95 % interval; Holm across load levels for the primary
metric (orders + user CPU per order). Energy is modelled as alpha * CPU, with
alpha calibrated on package power against total host CPU, and its interval
comes from a joint bootstrap (blocks for the CPU difference, calibration
points for alpha). The direct RAPL difference is reported beside it.

    analisis_campana2.py RESULT.json [--replicas N] [--seed S]
"""

import json
import math
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from ..metricas.estadistica import (
        bootstrap_joint,
        hodges_lehmann,
        holm,
        linear_fit,
        normal_quantile,
        quadratic_fit,
        resumen,
        wilcoxon_signed_rank,
    )
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from metricas.estadistica import (
        bootstrap_joint,
        hodges_lehmann,
        holm,
        linear_fit,
        normal_quantile,
        quadratic_fit,
        resumen,
        wilcoxon_signed_rank,
    )

PRIMARY = "cpu_pair"
METRICS = (
    "cpu_orders",
    "cpu_user",
    "cpu_pair",
    "cpu_namespace",
    "cpu_carts",
    "cpu_rabbitmq",
    "cpu_standby",
    "throttled_s_namespace",
    "rapl_package",
    "rapl_dram",
    "kepler_orders",
    "kepler_user",
    "kepler_pair",
    "kepler_namespace",
    "order_latency_p50_s",
    "order_latency_p95_s",
    "journey_latency_p50_s",
    "throughput_per_s",
)
NONLINEAR_SLOPE_CHANGE = 0.10
WILCOXON_ARE = 3 / math.pi


def window_metrics(row):
    """Per-order values of one window (seconds of CPU, joules, latency)."""
    orders = row["journeys"]["orders_in_window"]
    counters = row["counters"]
    ns = row["namespace"]
    cpu = counters["cpu"][ns]
    other = [key for key in counters["cpu"] if key not in (ns, "_missing")]
    duration = counters["duration_s"]

    def per(value):
        return None if value is None or not orders else value / orders

    def service(name):
        return (cpu.get(name) or {}).get("cpu_s")

    kepler = ((row.get("kepler_j") or {}).get(ns)) or {}

    def kepler_of(names):
        values = [(kepler.get(name) or {}).get("package") for name in names]
        return None if any(v is None for v in values) else sum(values)

    orders_cpu = service("orders")
    user_cpu = service("user")
    out = {
        "cpu_orders": per(orders_cpu),
        "cpu_user": per(user_cpu),
        "cpu_pair": per(None if orders_cpu is None or user_cpu is None else orders_cpu + user_cpu),
        "cpu_namespace": per(cpu["_total"]["cpu_s"]),
        "cpu_carts": per(service("carts")),
        "cpu_rabbitmq": per(service("rabbitmq")),
        "cpu_standby": per(sum(counters["cpu"][key]["_total"]["cpu_s"] for key in other)) if other else None,
        "throttled_s_namespace": per(cpu["_total"].get("throttled_s")),
        "rapl_package": per(counters["rapl_j"].get("package")),
        "rapl_dram": per(counters["rapl_j"].get("dram")),
        "kepler_orders": per(kepler_of(["orders"])),
        "kepler_user": per(kepler_of(["user"])),
        "kepler_pair": per(kepler_of(["orders", "user"])),
        "kepler_namespace": per(sum((v or {}).get("package", 0.0) for v in kepler.values())) if kepler else None,
        "host_cores": counters["host_cpu_s"] / duration,
        "package_w": counters["rapl_j"]["package"] / duration,
    }
    for key in ("order_latency_p50_s", "order_latency_p95_s", "journey_latency_p50_s", "throughput_per_s"):
        out[key] = row["journeys"].get(key)
    return out


def block_differences(windows, metric):
    """{level: [{block, a, b, diff}]} for complete blocks (two valid A, two valid B)."""
    groups = {}
    for row in windows:
        if row.get("block") is None or not row.get("valid"):
            continue
        groups.setdefault((row["level"], row["block"]), []).append(row)
    out = {}
    for (level, block), rows in sorted(groups.items()):
        a = [window_metrics(r)[metric] for r in rows if r["copy"] == "A"]
        b = [window_metrics(r)[metric] for r in rows if r["copy"] == "B"]
        if len(a) != 2 or len(b) != 2 or None in a or None in b:
            continue
        mean_a = sum(a) / 2
        mean_b = sum(b) / 2
        out.setdefault(level, []).append({"block": block, "a": mean_a, "b": mean_b, "diff": mean_b - mean_a})
    return out


def paired_summary(diffs, a_values):
    test = wilcoxon_signed_rank(diffs)
    hl = hodges_lehmann(diffs)
    median_a = resumen(a_values)["mediana"]
    relative = hl["estimate"] / median_a if median_a else None
    ci_rel = [v / median_a for v in hl["ci"]] if hl["ci"] and median_a else None
    return {
        "n": len(diffs),
        "w_plus": test["w_plus"],
        "p": test["p"],
        "hl": hl["estimate"],
        "hl_ci95": hl["ci"],
        "hl_confidence": hl["confidence"],
        "median_a": median_a,
        "relative": relative,
        "relative_ci95": ci_rel,
    }


def calibrate_alpha(points, levels_cores=None, replicas=10000, seed=0):
    """P = P0 + alpha * cores; nonlinearity by the quadratic term and slopes.

    Nonlinear (inscribed): the bootstrap 95 % interval of the quadratic
    coefficient excludes 0 and the local slope across the operating range
    changes by more than 10 %. Then each level uses its local slope.
    """
    xs = [p["host_cores"] for p in points]
    ys = [p["package_w"] for p in points]
    line = linear_fit(xs, ys)
    curve = quadratic_fit(xs, ys) if len(points) >= 3 else None
    out = {
        "n": len(points),
        "p0_w": line["intercept"],
        "alpha_w_per_core": line["slope"],
        "r2": line["r2"],
        "residuals": line["residuals"],
        "quadratic": curve,
        "nonlinear": False,
        "local_alpha": {},
    }
    if curve is None:
        return out
    boot = bootstrap_joint([list(zip(xs, ys))], lambda rows: _quad_c(rows), replicas=replicas, seed=seed)
    out["quadratic_c_ci95"] = boot["ci"]
    levels_cores = levels_cores or {}
    if levels_cores:
        low, high = min(levels_cores.values()), max(levels_cores.values())
    else:
        low, high = min(xs), max(xs)
    slope_low = curve["b"] + 2 * curve["c"] * low
    slope_high = curve["b"] + 2 * curve["c"] * high
    change = abs(slope_high - slope_low) / abs(slope_low) if slope_low else float("inf")
    excludes_zero = boot["ci"][0] > 0 or boot["ci"][1] < 0
    out["slope_change"] = change
    out["nonlinear"] = bool(excludes_zero and change > NONLINEAR_SLOPE_CHANGE)
    for level, cores in sorted(levels_cores.items()):
        out["local_alpha"][level] = curve["b"] + 2 * curve["c"] * cores if out["nonlinear"] else line["slope"]
    return out


def _quad_c(rows):
    xs = [r[0] for r in rows]
    if len(set(xs)) < 3:
        return None
    try:
        return quadratic_fit(xs, [r[1] for r in rows])["c"]
    except ValueError:
        return None


def _alpha_from(rows, local_at):
    xs = [r[0] for r in rows]
    ys = [r[1] for r in rows]
    if len(set(xs)) < 2:
        return None
    if local_at is None or len(set(xs)) < 3:
        return linear_fit(xs, ys)["slope"]
    curve = quadratic_fit(xs, ys)
    return curve["b"] + 2 * curve["c"] * local_at


def delta_energy(cpu_diffs, points, local_at=None, replicas=10000, seed=0):
    """Delta E per order = alpha * Delta CPU per order, joint percentile bootstrap."""
    pairs = [(p["host_cores"], p["package_w"]) for p in points]

    def statistic(diffs, rows):
        alpha = _alpha_from(rows, local_at)
        if alpha is None:
            alpha = _alpha_from(pairs, local_at)
        return alpha * hodges_lehmann(diffs)["estimate"]

    boot = bootstrap_joint([list(cpu_diffs), pairs], statistic, replicas=replicas, seed=seed)
    return {"estimate_j_per_order": boot["estimate"], "ci": boot["ci"], "replicas": replicas, "seed": seed, "local_at_cores": local_at}


def sample_size(relative_sd, effect=0.05, alpha=0.05, power=0.80):
    """Blocks for a relative change `effect` with the signed-rank test.

    Normal approximation divided by the Wilcoxon ARE (3/pi), floored at the
    smallest n whose exact two-sided p can reach `alpha` (2 / 2^n <= alpha).
    """
    z = normal_quantile(1 - alpha / 2) + normal_quantile(power)
    normal = (z * relative_sd / effect) ** 2 / WILCOXON_ARE
    floor = math.ceil(math.log2(2 / alpha))
    return max(math.ceil(normal - 1e-9), floor)


def analyze(windows, points, replicas=10000, seed=0):
    levels = {}
    primary = {}
    for metric in METRICS:
        for level, rows in block_differences(windows, metric).items():
            summary = paired_summary([r["diff"] for r in rows], [r["a"] for r in rows])
            levels.setdefault(level, {})[metric] = summary
            if metric == PRIMARY:
                primary[level] = dict(summary)
    ordered = sorted(primary)
    for level, adjusted in zip(ordered, holm([primary[level]["p"] for level in ordered])):
        primary[level]["p_holm"] = adjusted
    level_cores = {}
    for row in windows:
        if row.get("block") is not None and row.get("valid"):
            level_cores.setdefault(row["level"], []).append(window_metrics(row)["host_cores"])
    level_cores = {level: sum(v) / len(v) for level, v in level_cores.items()}
    alpha = calibrate_alpha(points, level_cores, replicas=min(replicas, 2000), seed=seed) if len(points) >= 2 else None
    energy = {}
    for scope, metric in (("pair", "cpu_pair"), ("namespace", "cpu_namespace")):
        for level, rows in block_differences(windows, metric).items():
            if alpha is None:
                continue
            local = level_cores.get(level) if alpha["nonlinear"] else None
            energy.setdefault(level, {})[scope] = delta_energy([r["diff"] for r in rows], points, local, replicas, seed)
    return {"levels": levels, "primary": primary, "alpha": alpha, "level_host_cores": level_cores, "delta_energy": energy}


def windows_of(result):
    """Final attempts of measured block windows from a harness JSON."""
    out = []
    for step in result.get("steps", {}).values():
        if step.get("type") != "window" or not step.get("attempts"):
            continue
        row = step["attempts"][-1]
        if row.get("block") is not None:
            out.append(row)
    return out


def calibration_points(result, include_windows=True):
    points = []
    for step in result.get("steps", {}).values():
        if step.get("type") == "calibration":
            points += [{"host_cores": p["host_cores"], "package_w": p["package_w"], "source": f"synthetic-{p['synthetic_cores']}"} for p in step["points"]]
        elif include_windows and step.get("type") == "window":
            for row in step["attempts"]:
                if row.get("valid") and not row.get("simultaneous"):
                    m = window_metrics(row)
                    points.append({"host_cores": m["host_cores"], "package_w": m["package_w"], "source": "window"})
    return points


def main(argv=None):
    import argparse

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("result")
    parser.add_argument("--replicas", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)
    result = json.loads(Path(args.result).read_text())
    print(json.dumps(analyze(windows_of(result), calibration_points(result), args.replicas, args.seed), indent=1, default=str))


if __name__ == "__main__":
    main()
