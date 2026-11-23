"""Recompute the coverage diagnosis from raw client-span rows, without the cluster.

    python plataforma/entorno/recalcular_cobertura.py [coberturaR1R4.json [coberturaSpans.jsonl]]

Each cell is rebuilt with the same reader (edges_from_jaeger), the same Java
graph and the same engine. The plateau and silence durations come from the
cell record. The script exits 1 if a recomputed cell disagrees with the record, or if the
engine output through the 1.x observation of the v0 adapter is not the same
byte for byte.
"""

import json
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger, tasas_silencio
    from ..dependencias.ventanas import payload_de_filas
    from .admision import JAVA, grafo_java
    from ..heredado.adaptador import reproducir
    from ..motor.recomendacion import informar
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger, tasas_silencio
    from dependencias.ventanas import payload_de_filas
    from entorno.admision import JAVA, grafo_java
    from heredado.adaptador import reproducir
    from motor.recomendacion import informar

ROOT = Path(__file__).resolve().parents[2]
CELDAS = ROOT / "documentacion" / "solucion" / "coberturaR1R4.json"
SPANS = ROOT / "documentacion" / "solucion" / "coberturaSpans.jsonl"


def diagnostico_de_filas(filas, duracion_meseta_s, duracion_silencio_s, completo):
    """Return the per-edge table and the engine output for one cell."""
    meseta = edges_from_jaeger(payload_de_filas([f for f in filas if f["tramo"] == "meseta"]))
    silencio = edges_from_jaeger(payload_de_filas([f for f in filas if f["tramo"] == "silencio"]))
    aristas = grafo_java(meseta, [])["aristas"]
    tasas = tasas_silencio(aristas, silencio, duracion_meseta_s, duracion_silencio_s)
    observacion = {"aristas": aristas, "completo": completo, "silencio_por_arista": tasas}
    return {"tabla": tabla(aristas, tasas), "recomendacion": informar(observacion), "observacion": observacion}


def por_el_adaptador(result, filas, celda, celdas_path, spans_path):
    """Si la salida por la observación 1.x del adaptador v0 es la misma, byte a byte."""
    salida = reproducir(
        result["observacion"],
        filas,
        tramos_us=celda["tramos_us"],
        fuente_spans={"archivo": spans_path, "limite": None, "truncada": celda["jaeger_truncado"]},
        registro={"archivo": celdas_path, "celda": {"condicion": celda["condicion"], "usuarios": celda["usuarios"]}},
        sistema="sock-shop",
        servicios_acotados=JAVA,
        duraciones_silencio=celda,
    )
    return json.dumps(salida, ensure_ascii=False) == json.dumps(result["recomendacion"], ensure_ascii=False)


def tabla(aristas, tasas):
    """Calls, bytes, p(e), r(e) and silence calls per edge."""
    total_calls = sum(row["calls"] for row in aristas)
    con_bytes = all(row.get("bytes") is not None for row in aristas)
    total_bytes = sum(row["bytes"] for row in aristas) if con_bytes else None
    silencio = {(row["source"], row["target"]): row["llamadas_silencio"] for row in tasas}
    filas = []
    for row in aristas:
        filas.append(
            {
                "source": row["source"],
                "target": row["target"],
                "llamadas": row["calls"],
                "bytes_peticion": row.get("bytes_peticion"),
                "bytes_respuesta": row.get("bytes_respuesta"),
                "bytes": row.get("bytes"),
                "p": round(row["calls"] / total_calls, 4) if total_calls else None,
                "r": round(row["bytes"] / total_bytes, 4) if total_bytes else None,
                "llamadas_silencio": silencio.get((row["source"], row["target"]), 0),
            }
        )
    return filas


def _leer_filas(path):
    filas = {}
    for line in path.read_text().splitlines():
        if not line:
            continue
        fila = json.loads(line)
        filas.setdefault((fila["condicion"], fila["usuarios"]), []).append(fila)
    return filas


def _reglas(recomendacion):
    out = []
    for item in recomendacion.get("recomendaciones") or []:
        params = item.get("k_superados") or item.get("q_superados")
        out.append((item["regla"], item["source"], item["target"], tuple(params or ())))
    return sorted(out)


def main():
    celdas_path = Path(sys.argv[1]) if len(sys.argv) > 1 else CELDAS
    spans_path = Path(sys.argv[2]) if len(sys.argv) > 2 else SPANS
    celdas = json.loads(celdas_path.read_text())["celdas"]
    filas = _leer_filas(spans_path)
    ok = True
    for celda in celdas:
        key = (celda["condicion"], celda["usuarios"])
        result = diagnostico_de_filas(
            filas.get(key, []),
            celda["duracion_meseta_s"],
            celda["duracion_silencio_s"],
            bool(celda["censo"]),
        )
        same_edges = [(r["target"], r["llamadas"], r["bytes"]) for r in result["tabla"]] == [
            (r["target"], r["calls"], r["bytes"]) for r in celda["aristas"]
        ]
        same_rules = _reglas(result["recomendacion"]) == _reglas(celda["recomendacion"])
        same_adapter = por_el_adaptador(result, filas.get(key, []), celda, celdas_path, spans_path)
        ok = ok and same_edges and same_rules and same_adapter
        print(
            json.dumps(
                {"celda": key, "aristas_iguales": same_edges, "reglas_iguales": same_rules, "adaptador_igual": same_adapter}
            )
        )
        for row in result["tabla"]:
            print("  " + json.dumps(row, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
