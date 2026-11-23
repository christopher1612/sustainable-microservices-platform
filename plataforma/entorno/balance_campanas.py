"""Closed-loop resource balance of orders -> user on the Campaign 2 and 3 records.

    python plataforma/entorno/balance_campanas.py              # print the summary
    python plataforma/entorno/balance_campanas.py --escribir   # write the record and the CLI inputs
    python plataforma/entorno/balance_campanas.py --check      # recompute and compare

The platform's balance check (motor.balance.comparar) is applied, unchanged, to
the raw captures of Campaign 2 (R2 through a proxy in the user pod) and
Campaign 3 (native R2 in the user binary). For each campaign and load level,
one record per arm is built by pooling the final attempt of every valid window
of the complete blocks (two valid A, two valid B), exactly the windows of the
inscribed paired contrast: per service, the CPU seconds of cpu.stat in the
namespace that ran the window; the namespace total; and the completed orders.
Arm A is the before record (reference) and arm B the after record (R2).

The pooled ratio (total CPU over total orders) is a different estimator from
the inscribed Hodges-Lehmann median of the block differences; the inscribed
relative effect of the pair is stored beside it, for context only.

--escribir also writes the 10-user records as inputs for the platform CLI
(plataforma/ejemplos/balance/campana2 and campana3, antes.json and
despues.json). --check recomputes everything and exits 1 if the record or any
CLI input differs from the recomputation, 0 otherwise.
"""

import argparse
import json
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from .analisis_campana2 import windows_of
    from .analisis_campana3 import incomplete_blocks
    from .recalcular_campana3 import comparar as differences
    from ..motor.balance import comparar
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno.analisis_campana2 import windows_of
    from entorno.analisis_campana3 import incomplete_blocks
    from entorno.recalcular_campana3 import comparar as differences
    from motor.balance import comparar

ROOT = Path(__file__).resolve().parents[2]
SOLUTION = ROOT / "documentacion" / "solucion"
OUTPUT = SOLUTION / "balanceCampanas.json"
EXAMPLES = ROOT / "plataforma" / "ejemplos" / "balance"
SOURCE, TARGET = "orders", "user"
MAGNITUDE = "cpu_s"
FUNCTIONAL_UNIT = "pedido completado"
EXAMPLE_LEVEL = "10"
ARMS = (("A", "antes"), ("B", "despues"))
CAMPAIGNS = {
    "campana2": {
        "raw": SOLUTION / "campana2.json",
        "results": SOLUTION / "campana2Resultados.json",
        "brazos": {"A": "referencia", "B": "R2 con proxy en el pod user"},
    },
    "campana3": {
        "raw": SOLUTION / "campana3.json",
        "results": SOLUTION / "campana3Resultados.json",
        "brazos": {"A": "referencia", "B": "R2 nativo en el binario user"},
    },
}


def window_cpu(row):
    """cpu.stat counters of the namespace that ran the window (the standby copy is skipped)."""
    return row["counters"]["cpu"][row["namespace"]]


def pooled_windows(windows):
    """{level: {bloques, A, B}}: valid windows of the complete blocks, per arm."""
    complete = {level: set(entry["complete"]) for level, entry in incomplete_blocks(windows).items()}
    out = {}
    for row in windows:
        if not row.get("valid") or row.get("block") is None:
            continue
        if row["block"] not in complete.get(str(row["level"]), ()):
            continue
        entry = out.setdefault(row["level"], {"bloques": sorted(complete[str(row["level"])]), "A": [], "B": []})
        entry[row["copy"]].append(row)
    return out


def arm_record(rows, arm):
    """One balance record (motor.balance format) pooling the windows of one arm."""
    services = {}
    total = 0.0
    units = 0
    namespaces = set()
    for row in rows:
        cpu = window_cpu(row)
        for name, value in cpu.items():
            if not name.startswith("_"):
                services[name] = services.get(name, 0.0) + value["cpu_s"]
        total += cpu["_total"]["cpu_s"]
        units += row["journeys"]["orders_in_window"]
        namespaces.add(row["namespace"])
    return {
        "namespace": f"brazo {arm}: {', '.join(sorted(namespaces))}",
        "magnitud": MAGNITUDE,
        "unidad_funcional": FUNCTIONAL_UNIT,
        "unidades": units,
        "total": total,
        "servicios": dict(sorted(services.items())),
    }


def campaign_balance(windows):
    """{level: comparar output + pooled blocks, windows and records} for one campaign."""
    out = {}
    for level, entry in sorted(pooled_windows(windows).items()):
        records = {role: arm_record(entry[arm], arm) for arm, role in ARMS}
        result = comparar(records["antes"], records["despues"], SOURCE, TARGET)
        out[str(level)] = {
            "bloques": len(entry["bloques"]),
            "bloques_completos": entry["bloques"],
            "ventanas": {arm: len(entry[arm]) for arm, _ in ARMS},
            **result,
            "registros": records,
        }
    return out


def inscribed_effect(results, level):
    """Inscribed Hodges-Lehmann relative effect of cpu_pair at one level, or None."""
    row = ((results or {}).get("analisis", {}).get("primary") or {}).get(level)
    return None if row is None else row.get("relative")


def build_report(campaigns=CAMPAIGNS):
    report = {
        "descripcion": (
            "motor.balance.comparar sobre orders -> user con los segundos de CPU (cpu.stat) y los pedidos "
            "completados sumados en las ventanas válidas de los bloques completos de cada brazo; "
            "A = antes (referencia), B = después (R2). Tolerancia por defecto."
        ),
    }
    for name, source in campaigns.items():
        raw = json.loads(Path(source["raw"]).read_text())
        results = json.loads(Path(source["results"]).read_text()) if Path(source["results"]).exists() else None
        levels = campaign_balance(windows_of(raw))
        for level, entry in levels.items():
            entry["efecto_inscrito_par"] = {
                "relative": inscribed_effect(results, level),
                "estimador": "Hodges-Lehmann de las diferencias por bloque sobre la mediana de A (cpu_pair)",
                "fuente": Path(source["results"]).name,
            }
        report[name] = {"registro": Path(source["raw"]).name, "brazos": source["brazos"], **levels}
    return json.loads(json.dumps(report))


def example_records(report, campaigns=CAMPAIGNS):
    """{campaign: {antes, despues}}: the 10-user records as CLI inputs, with their provenance."""
    out = {}
    for name in campaigns:
        entry = report[name][EXAMPLE_LEVEL]
        arms = report[name]["brazos"]
        out[name] = {}
        for arm, role in ARMS:
            note = (
                f"Generado por plataforma/entorno/balance_campanas.py --escribir desde documentacion/solucion/"
                f"{report[name]['registro']}: suma de los segundos de CPU (cpu.stat) por servicio, del total del "
                f"namespace y de los pedidos completados en las {entry['ventanas'][arm]} ventanas válidas de los "
                f"{entry['bloques']} bloques completos del brazo {arm} ({arms[arm]}) a {EXAMPLE_LEVEL} usuarios. "
                "No se edita a mano; --check lo verifica."
            )
            out[name][role] = {"nota": note, **entry["registros"][role]}
    return out


def _serialize(value):
    return json.dumps(value, indent=1, ensure_ascii=False) + "\n"


def _write(report, output, examples):
    output.write_text(_serialize(report))
    for name, records in example_records(report).items():
        folder = examples / name
        folder.mkdir(parents=True, exist_ok=True)
        for role, record in records.items():
            (folder / f"{role}.json").write_text(_serialize(record))


def _check(report, output, examples):
    expected = {output: report}
    for name, records in example_records(report).items():
        for role, record in records.items():
            expected[examples / name / f"{role}.json"] = record
    diffs = []
    for path, value in expected.items():
        if not path.exists():
            diffs.append(f"{path.name}: missing")
            continue
        diffs += [f"{path.parent.name}/{path.name}: {line}" for line in differences(json.loads(path.read_text()), value)]
    return diffs


def _summary(report):
    for name in CAMPAIGNS:
        for level, entry in sorted(((k, v) for k, v in report[name].items() if k.isdigit()), key=lambda item: int(item[0])):
            change = entry["cambio_relativo"]
            inscribed = entry["efecto_inscrito_par"]["relative"]
            inscribed_text = "n/a" if inscribed is None else f"{inscribed:+.1%}"
            print(
                f"{name} {level} u ({entry['bloques']} bloques, A {entry['ventanas']['A']} y B {entry['ventanas']['B']} ventanas): "
                f"{SOURCE} {change['consumidor']:+.1%}, {TARGET} {change['proveedor']:+.1%}, par {change['par']:+.1%} "
                f"-> {entry['veredicto']} (efecto inscrito del par {inscribed_text})"
            )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--escribir", action="store_true", help="write the record and the CLI inputs")
    mode.add_argument("--check", action="store_true", help="recompute and compare with the stored files")
    parser.add_argument("--salida", type=Path, default=OUTPUT, help="balance record (JSON)")
    parser.add_argument("--ejemplos", type=Path, default=EXAMPLES, help="folder of the CLI inputs")
    args = parser.parse_args(argv)
    report = build_report()
    _summary(report)
    if args.escribir:
        _write(report, args.salida, args.ejemplos)
        print(json.dumps({"escrito": True}))
        return 0
    if args.check:
        diffs = _check(report, args.salida, args.ejemplos)
        for line in diffs[:20]:
            print("DIFF", line)
        print(json.dumps({"iguales": not diffs, "diferencias": len(diffs)}))
        return 1 if diffs else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
