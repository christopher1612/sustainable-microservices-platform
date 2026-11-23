"""Recompute the Online Boutique diagnosis from raw client-span rows, without the cluster.

    python plataforma/entorno/recalcular_boutique.py [segundoSistema.json [segundoSistemaSpans.jsonl.gz]]

Each cell is rebuilt with the same reader (edges_from_jaeger) and the same
report and engine (informe_de_fuentes) used during the capture. Plateau and
silence durations and the completeness verdict come from the cell record;
the completeness checks read server spans and deployments, which the raw
client rows do not keep. The script exits 1 if a recomputed cell disagrees
with the record, or if the engine output through the 1.x observation of the
v0 adapter is not the same byte for byte.
"""

import gzip
import json
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from ..dependencias.ventanas import payload_de_filas
    from .recalcular_cobertura import _reglas, tabla
    from ..heredado.adaptador import reproducir
    from ..informe import informe_de_fuentes
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from dependencias.ventanas import payload_de_filas
    from entorno.recalcular_cobertura import _reglas, tabla
    from heredado.adaptador import reproducir
    from informe import informe_de_fuentes

ROOT = Path(__file__).resolve().parents[2]
CELDAS = ROOT / "documentacion" / "solucion" / "segundoSistema.json"
SPANS = ROOT / "documentacion" / "solucion" / "segundoSistemaSpans.jsonl.gz"


def diagnostico_de_filas(filas, duracion_meseta_s, duracion_silencio_s, completo):
    """Return n, total calls, the per-edge table and the engine output for one cell."""
    meseta = payload_de_filas([f for f in filas if f["tramo"] == "meseta"])
    silencio = payload_de_filas([f for f in filas if f["tramo"] == "silencio"])
    report = informe_de_fuentes(
        meseta,
        "",
        None,
        None,
        None,
        completo=completo,
        jaeger_silencio=silencio,
        duracion_meseta_s=duracion_meseta_s,
        duracion_silencio_s=duracion_silencio_s,
    )
    aristas = edges_from_jaeger(meseta)
    return {
        "n": len(aristas),
        "llamadas_totales": sum(row["calls"] for row in aristas),
        "tabla": tabla(aristas, report["silencio_por_arista"] or []),
        "recomendacion": report["recomendacion"],
        "observacion": {
            "aristas": report["aristas"],
            "completo": completo,
            "silencio_por_arista": report["silencio_por_arista"],
        },
    }


def _clave_arista(row):
    return (row["source"], row["target"], row["llamadas"], row["p"], row["llamadas_silencio"])


def comparar(celda, filas, celdas_path=CELDAS, spans_path=SPANS):
    result = diagnostico_de_filas(
        filas,
        celda["duracion_meseta_s"],
        celda["duracion_silencio_s"],
        bool(celda["completitud"]["completo"]),
    )
    return {
        "n_igual": result["n"] == celda["n"] and result["llamadas_totales"] == celda["llamadas_totales"],
        "aristas_iguales": [_clave_arista(r) for r in result["tabla"]] == [_clave_arista(r) for r in celda["aristas"]],
        "reglas_iguales": _reglas(result["recomendacion"]) == _reglas(celda["recomendacion"]),
        "silencio_igual": sorted(item["motivo"] for item in result["recomendacion"]["silencio"])
        == sorted(item["motivo"] for item in celda["recomendacion"]["silencio"]),
        "adaptador_igual": por_el_adaptador(result, filas, celda, celdas_path, spans_path),
    }


def por_el_adaptador(result, filas, celda, celdas_path, spans_path):
    """Si la salida por la observación 1.x del adaptador v0 es la misma, byte a byte."""
    salida = reproducir(
        result["observacion"],
        filas,
        tramos_us=celda["tramos_us"],
        fuente_spans={"archivo": spans_path, "limite": celda["jaeger_limite"], "truncada": bool(celda["jaeger_truncado"])},
        registro={"archivo": celdas_path, "celda": {"nivel": celda["nivel"], "repeticion": celda["repeticion"]}},
        sistema="online-boutique",
        duraciones_silencio=celda,
    )
    return json.dumps(salida, ensure_ascii=False) == json.dumps(result["recomendacion"], ensure_ascii=False)


def _leer_filas(path):
    filas = {}
    with gzip.open(path, "rt") as handle:
        for line in handle:
            if not line.strip():
                continue
            fila = json.loads(line)
            filas.setdefault((fila["nivel"], fila["repeticion"]), []).append(fila)
    return filas


def main():
    celdas_path = Path(sys.argv[1]) if len(sys.argv) > 1 else CELDAS
    spans_path = Path(sys.argv[2]) if len(sys.argv) > 2 else SPANS
    celdas = json.loads(celdas_path.read_text())["celdas"]
    filas = _leer_filas(spans_path)
    ok = bool(celdas)
    for celda in celdas:
        key = (celda["nivel"], celda["repeticion"])
        resultado = comparar(celda, filas.get(key, []), celdas_path, spans_path)
        ok = ok and all(resultado.values())
        print(json.dumps({"celda": key, **resultado}))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
