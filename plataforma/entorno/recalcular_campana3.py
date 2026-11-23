"""Recompute the Campaign 3 analysis from the raw capture, without the cluster.

    python plataforma/entorno/recalcular_campana3.py [--check] [campana3.json [campana3Resultados.json]]
    python plataforma/entorno/recalcular_campana3.py --escribir [campana3.json [campana3Resultados.json]]

The record keeps the inscribed parameters (bootstrap replicas and seed) and
the output of analisis_campana3.analyze. This script runs the same analysis
on the raw windows and calibration points and compares every value. It
exits 1 if any value differs beyond a relative tolerance of 1e-9 and 2 on a
usage or input error (an unknown option, a missing file). --check is the
default mode; with --escribir it (re)writes the record from the raw capture.
"""

import argparse
import json
import math
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from .analisis_campana2 import calibration_points, windows_of
    from .analisis_campana3 import analyze
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno.analisis_campana2 import calibration_points, windows_of
    from entorno.analisis_campana3 import analyze

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "documentacion" / "solucion" / "campana3.json"
RECORD = ROOT / "documentacion" / "solucion" / "campana3Resultados.json"
REPLICAS = 10000
SEED = 20261112
TOLERANCE = 1e-9


def recompute(raw, replicas, seed):
    """The inscribed analysis, normalized through JSON like the stored record."""
    result = analyze(windows_of(raw), calibration_points(raw), replicas, seed)
    return json.loads(json.dumps(result, default=str))


def comparar(record, recomputed, path=""):
    """Differences between a stored value and its recomputation, as readable paths."""
    where = path or "<root>"
    if isinstance(record, dict) and isinstance(recomputed, dict):
        diffs = []
        for key in sorted(set(record) | set(recomputed), key=str):
            sub = f"{path}.{key}" if path else str(key)
            if key not in recomputed:
                diffs.append(f"{sub}: missing in the recomputation")
            elif key not in record:
                diffs.append(f"{sub}: not in the record")
            else:
                diffs += comparar(record[key], recomputed[key], sub)
        return diffs
    if isinstance(record, list) and isinstance(recomputed, list):
        if len(record) != len(recomputed):
            return [f"{where}: length {len(record)} != {len(recomputed)}"]
        diffs = []
        for index, (a, b) in enumerate(zip(record, recomputed)):
            diffs += comparar(a, b, f"{path}[{index}]")
        return diffs
    numbers = (int, float)
    if isinstance(record, numbers) and isinstance(recomputed, numbers) and not isinstance(record, bool):
        if math.isclose(record, recomputed, rel_tol=TOLERANCE, abs_tol=1e-15):
            return []
    elif record == recomputed:
        return []
    return [f"{where}: {record} != {recomputed}"]


def escribir(raw_path, record_path, replicas=REPLICAS, seed=SEED):
    raw = json.loads(Path(raw_path).read_text())
    record = {"parametros": {"replicas": replicas, "seed": seed}, "analisis": recompute(raw, replicas, seed)}
    Path(record_path).write_text(json.dumps(record, indent=1) + "\n")
    return record


def _resumen(analisis):
    for level, row in sorted(analisis.get("primary", {}).items(), key=lambda item: int(item[0])):
        ci = row.get("relative_ci95")
        ci_text = f"[{ci[0]:+.1%}, {ci[1]:+.1%}]" if ci else "n/a"
        print(f"level {level}: n={row['n']} p={row['p']:.4g} p_holm={row['p_holm']:.4g} "
              f"orders+user B-A {row['relative']:+.1%} IC95 {ci_text}")


def main(argv=None):
    """0 if the record matches its recomputation, 1 if it differs, 2 for a usage or input error."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--check", action="store_true", help="recompute and compare with the record (the default)")
    modo.add_argument("--escribir", action="store_true", help="(re)write the record from the raw capture")
    parser.add_argument("raw", nargs="?", type=Path, default=RAW)
    parser.add_argument("record", nargs="?", type=Path, default=RECORD)
    args = parser.parse_args(argv)
    try:
        if args.escribir:
            _resumen(escribir(args.raw, args.record)["analisis"])
            return 0
        record = json.loads(args.record.read_text())
        params = record["parametros"]
        raw = json.loads(args.raw.read_text())
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    recomputed = recompute(raw, params["replicas"], params["seed"])
    diffs = comparar(record["analisis"], recomputed)
    _resumen(recomputed)
    for line in diffs[:20]:
        print("DIFF", line)
    print(json.dumps({"iguales": not diffs, "diferencias": len(diffs)}))
    return 0 if not diffs else 1

if __name__ == "__main__":
    raise SystemExit(main())
