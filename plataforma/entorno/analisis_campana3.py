"""Inscribed analysis of Campaign 3 (reference against native R2, copies swapped).

    python plataforma/entorno/analisis_campana3.py campana3.json [--replicas N] [--seed S]

The analysis is the Campaign 2 analysis (analisis_campana2.py) with the arm as the
pairing label: a block is the four windows of one level, two of arm A (reference) and
two of arm B (native R2), wherever the copies ran them. It adds:

- the CPU per order of user-db and front-end to the secondary metrics;
- the count of valid windows left out of the paired contrast because their block is
  incomplete, per level;
- the primary metric per phase (before and after the swap) and the copy effect
  implied by the swap: with a treatment effect t and a copy effect c, the first half
  estimates t + c and the second t - c, so c is half the difference of the two medians.

It also reports a sensitivity check that the protocol did not inscribe (key
"sensitivity", flagged "inscribed": false): the windows lost to the validity rules per
arm, with a two-sided Fisher exact test, and the primary contrast over every block with
the final attempt of each window taken as valid. It answers whether the windows the
rules discard bias the paired contrast; it does not replace the inscribed result.
"""

import json
import math
import statistics
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from . import analisis_campana2 as a2
    from .analisis_campana2 import calibrate_alpha, calibration_points, delta_energy, paired_summary, windows_of
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno import analisis_campana2 as a2
    from entorno.analisis_campana2 import calibrate_alpha, calibration_points, delta_energy, paired_summary, windows_of

PRIMARY = a2.PRIMARY
EXTRA = ("cpu_user_db", "cpu_front_end")
METRICS = a2.METRICS + EXTRA


def window_metrics(row):
    out = a2.window_metrics(row)
    orders = row["journeys"]["orders_in_window"]
    cpu = row["counters"]["cpu"][row["namespace"]]
    for key, name in (("cpu_user_db", "user-db"), ("cpu_front_end", "front-end")):
        value = (cpu.get(name) or {}).get("cpu_s")
        out[key] = None if value is None or not orders else value / orders
    return out


def _blocks(windows):
    groups = {}
    for row in windows:
        if row.get("block") is None:
            continue
        groups.setdefault((row["level"], row["block"]), []).append(row)
    return groups


def block_differences(windows, metric):
    """{level: [{block, phase, a, b, diff}]} for complete blocks (two valid A, two valid B)."""
    out = {}
    for (level, block), rows in sorted(_blocks(windows).items()):
        valid = [r for r in rows if r.get("valid")]
        a = [window_metrics(r)[metric] for r in valid if r["copy"] == "A"]
        b = [window_metrics(r)[metric] for r in valid if r["copy"] == "B"]
        if len(a) != 2 or len(b) != 2 or None in a or None in b:
            continue
        mean_a, mean_b = sum(a) / 2, sum(b) / 2
        out.setdefault(level, []).append({"block": block, "phase": valid[0].get("phase"), "a": mean_a, "b": mean_b, "diff": mean_b - mean_a})
    return out


def incomplete_blocks(windows):
    """Per level: complete and incomplete blocks, and valid windows left out of the contrast."""
    out = {}
    for (level, block), rows in sorted(_blocks(windows).items()):
        valid = [r for r in rows if r.get("valid")]
        complete = sum(1 for r in valid if r["copy"] == "A") == 2 and sum(1 for r in valid if r["copy"] == "B") == 2
        entry = out.setdefault(str(level), {"complete": [], "incomplete": [], "valid_windows_left_out": 0})
        if complete:
            entry["complete"].append(block)
        else:
            entry["incomplete"].append(block)
            entry["valid_windows_left_out"] += len(valid)
    return out


def phase_summary(windows, metric=PRIMARY):
    """Primary metric per phase and the copy effect implied by the swap, per level."""
    out = {}
    for level, rows in block_differences(windows, metric).items():
        by_phase = {}
        for row in rows:
            by_phase.setdefault(row["phase"], []).append(row)
        entry = {}
        for phase, prow in sorted(by_phase.items(), key=lambda item: str(item[0])):
            diffs = [r["diff"] for r in prow]
            entry[str(phase)] = {
                "n": len(diffs),
                "median_diff": statistics.median(diffs),
                "relative": statistics.median(diffs) / statistics.median(r["a"] for r in prow),
            }
        if "inicial" in entry and "intercambio" in entry:
            entry["copy_effect"] = (entry["inicial"]["median_diff"] - entry["intercambio"]["median_diff"]) / 2
            entry["copy_effect_relative_to_effect"] = (
                entry["copy_effect"] / statistics.median(r["diff"] for r in rows) if statistics.median(r["diff"] for r in rows) else None
            )
        out[str(level)] = entry
    return out


def fisher_exact(a, b, c, d):
    """Two-sided Fisher exact p for the 2x2 table [[a, b], [c, d]] (rows: arms; columns: lost, kept)."""
    row, col, n = a + b, a + c, a + b + c + d

    def prob(x):
        return math.comb(row, x) * math.comb(n - row, col - x) / math.comb(n, col)

    observed = prob(a)
    return min(1.0, sum(prob(x) for x in range(max(0, col - (n - row)), min(row, col) + 1) if prob(x) <= observed * (1 + 1e-9)))


def sensitivity(windows, metric=PRIMARY):
    """Not inscribed: windows lost per arm, and the contrast over all blocks with every final attempt."""
    measured = [r for r in windows if r.get("block") is not None]
    total = {arm: sum(1 for r in measured if r["copy"] == arm) for arm in "AB"}
    lost = {arm: sum(1 for r in measured if r["copy"] == arm and not r.get("valid")) for arm in "AB"}
    all_blocks = {}
    for level, rows in block_differences([dict(r, valid=True) for r in measured], metric).items():
        all_blocks[str(level)] = paired_summary([r["diff"] for r in rows], [r["a"] for r in rows])
    return {
        "inscribed": False,
        "windows": total,
        "lost_windows": lost,
        "lost_by_arm_fisher_p": fisher_exact(lost["A"], total["A"] - lost["A"], lost["B"], total["B"] - lost["B"]),
        "all_blocks": all_blocks,
    }


def analyze(windows, points, replicas=10000, seed=0):
    levels, primary = {}, {}
    for metric in METRICS:
        for level, rows in block_differences(windows, metric).items():
            summary = paired_summary([r["diff"] for r in rows], [r["a"] for r in rows])
            levels.setdefault(level, {})[metric] = summary
            if metric == PRIMARY:
                primary[level] = dict(summary)
    ordered = sorted(primary)
    for level, adjusted in zip(ordered, a2.holm([primary[level]["p"] for level in ordered])):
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
    return {
        "levels": levels,
        "primary": primary,
        "alpha": alpha,
        "level_host_cores": level_cores,
        "delta_energy": energy,
        "blocks": incomplete_blocks(windows),
        "phases": phase_summary(windows),
        "sensitivity": sensitivity(windows),
    }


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
