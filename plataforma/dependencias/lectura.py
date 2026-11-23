"""One reading of a run, with the origin written on every row.

Jaeger counts and front-end log counts are not added. The same pair of
services can appear twice, once per source. The protocol metadata of each
row is kept as the source reported it.
"""


def lectura_corrida(jaeger_edges, front_edges):
    rows = []
    for edge in jaeger_edges:
        rows.append(_labeled(edge, "jaeger"))
    for edge in front_edges:
        rows.append(_labeled(edge, "registro-front"))
    return sorted(rows, key=lambda row: (row["source"], row["target"], row["origen"]))


# Metadata the source reports and the reading keeps: the protocol and, for
# traces, the request and response bytes and how many spans carried sizes.
METADATA = ("bytes_peticion", "bytes_respuesta", "spans_con_tamano", "protocolos")


def _labeled(edge, origen):
    row = {
        "source": edge["source"],
        "target": edge["target"],
        "calls": edge["calls"],
        "bytes": edge["bytes"],
        "origen": origen,
    }
    row.update({key: edge[key] for key in METADATA if key in edge})
    return row
