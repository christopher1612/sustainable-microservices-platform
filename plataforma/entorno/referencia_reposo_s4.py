"""Referencia de reposo de S4 (protocoloS4.md §11): fija `reglas_e0.ref_nucleos` de `s4.json`.

    python3 plataforma/entorno/referencia_reposo_s4.py            # calcula, versiona el registro y escribe s4ReferenciaReposo.json
    python3 plataforma/entorno/referencia_reposo_s4.py --aplicar  # además inscribe el valor en s4.json
    python3 plataforma/entorno/referencia_reposo_s4.py --check    # comprueba que el resultado versionado coincide

CPU de la copia en reposo por ventana = CPU-s del espacio de nombres / duración de la lectura. Por brazo, la
mediana de sus dos ventanas; `ref_nucleos` es el máximo entre brazos, redondeado hacia arriba a 0,1 milinúcleos.
Reposo inestable: alguna ventana inválida o una diferencia entre rondas mayor que 0,02 núcleos en algún brazo;
entonces no se aplica nada y se decide antes de inscribir.
"""

import argparse
import gzip
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno.analisis_e1 import anonimizar, leer

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
ORIGEN = RAIZ / "material-local" / "campanas" / "s4" / "s4-referencia-reposo.json"
REGISTRO = "s4ReferenciaReposoRegistro.json.gz"
RESULTADOS = SOLUCION / "s4ReferenciaReposo.json"
PLAN = RAIZ / "plataforma" / "entorno" / "campana" / "s4.json"
BRAZOS = ("aviso", "s1000", "s200", "s50")
INESTABLE = 0.02


def versionar(origen=ORIGEN, destino=SOLUCION):
    datos = gzip.compress(anonimizar(Path(origen).read_text()).encode(), compresslevel=9, mtime=0)
    (Path(destino) / REGISTRO).write_bytes(datos)
    return {REGISTRO: len(datos)}


def calcular(registro):
    por, invalidas = {b: [] for b in BRAZOS}, []
    for pid, paso in registro["steps"].items():
        if not (isinstance(paso, dict) and paso.get("type") == "window"):
            continue
        f = paso["attempts"][-1]
        c = f["counters"]
        nucleos = c["cpu"][f["namespace"]]["_total"]["cpu_s"] / c["duration_s"]
        por[f["arm"]].append({"paso": pid, "nucleos": round(nucleos, 5), "valida": bool(f.get("valid")), "razones": f.get("reasons") or []})
        if not f.get("valid"):
            invalidas.append(pid)
    brazos = {}
    for b, vs in por.items():
        xs = [v["nucleos"] for v in vs if v["valida"]]
        brazos[b] = {"ventanas": vs, "mediana": round(statistics.median(xs), 5) if xs else None,
                     "diferencia_rondas": round(max(xs) - min(xs), 5) if len(xs) == 2 else None}
    completo = not invalidas and all(len(v["ventanas"]) == 2 for v in brazos.values())
    estable = completo and all(v["diferencia_rondas"] <= INESTABLE for v in brazos.values())
    medianas = [v["mediana"] for v in brazos.values() if v["mediana"] is not None]
    ref = math.ceil(max(medianas) * 1e4 - 1e-9) / 1e4 if medianas else None
    return {"esquema": "s4/referencia_reposo", "version": 1, "protocolo": "documentacion/solucion/protocoloS4.md §11",
            "kernel": sorted({(p.get("valores") or {}).get("kernel") for p in registro["meta"].get("precondiciones") or []}),
            "brazos": brazos, "invalidas": invalidas, "estable": estable, "umbral_inestable": INESTABLE,
            "ref_nucleos": ref, "umbral_reposo": round(max(ref + 0.05, 0.13), 4) if ref is not None else None}


def aplicar(ref, plan=PLAN):
    t = Path(plan).read_text()
    cambios = [('"borrador": true,', '"borrador": false,'),
               ('  "drenaje_nucleos": 0.15,\n', ''),
               ('\n "umbral_majfault": 10,\n', f'\n "umbral_majfault": 10,\n "reglas_e0": {{\n  "ref_nucleos": {ref}\n }},\n'),
               ('"reglas": "pendiente: S4 necesita su propia referencia de reposo (el brazo de sondeo consume en reposo); hasta medirla rige la regla anterior"',
                f'"reglas": "reposo y drenaje de E0 (reglas_e0) con la referencia propia de S4, {ref} núcleos (s4ReferenciaReposo.json)"')]
    for a, b in cambios:
        if t.count(a) != 1:
            raise SystemExit(f"s4.json no tiene exactamente una vez: {a.strip()[:60]}")
        t = t.replace(a, b)
    json.loads(t)
    Path(plan).write_text(t)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--aplicar", action="store_true")
    parser.add_argument("--origen", default=str(ORIGEN))
    args = parser.parse_args(argv)
    if not args.check:
        print(json.dumps(versionar(args.origen)))
    texto = json.dumps(calcular(leer(SOLUCION / REGISTRO)), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = RESULTADOS.read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    RESULTADOS.write_text(texto)
    r = json.loads(texto)
    print(json.dumps({b: [v["mediana"], v["diferencia_rondas"]] for b, v in r["brazos"].items()}), "ref_nucleos", r["ref_nucleos"], "estable", r["estable"], "invalidas", r["invalidas"])
    if args.aplicar:
        if not r["estable"]:
            print("reposo inestable o incompleto: no se aplica; se decide antes de inscribir")
            return 2
        aplicar(r["ref_nucleos"])
        print("s4.json: reglas_e0.ref_nucleos =", r["ref_nucleos"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
