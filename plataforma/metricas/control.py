"""Control-run deltas. Zones stay separate. A reset is not a saving.

These rows are Kepler estimates for a pod and a zone. They are not an
edge joule, not a wall meter, and not a refactoring result.
"""


def delta_zonas(inicio, fin):
    """One row per pod and zone. A pod read only at one end (replaced, renamed) is recorded as invalid."""
    later = {_key(row): row for row in fin}
    earlier = {_key(row) for row in inicio}
    deltas = []
    for row in inicio:
        end = later.get(_key(row))
        if end is None:
            deltas.append(_invalid(row, "pod_sin_lectura_final"))
            continue
        if end["joules_total"] < row["joules_total"]:
            deltas.append(_invalid(row, "contador_reiniciado"))
            continue
        deltas.append(
            {
                "namespace": row.get("namespace"),
                "pod": row.get("pod"),
                "servicio": row.get("servicio"),
                "zone": row["zone"],
                "joules": end["joules_total"] - row["joules_total"],
                "valido": True,
                "clase": "estimacion",
            }
        )
    for row in fin:
        if _key(row) not in earlier:
            deltas.append(_invalid(row, "pod_sin_lectura_inicial"))
    return deltas


def lado_a_lado(con, sin):
    left = {_service_key(row): row for row in con if row.get("valido")}
    right = {_service_key(row): row for row in sin if row.get("valido")}
    rows = []
    for key in sorted(set(left) | set(right)):
        on = left.get(key)
        off = right.get(key)
        rows.append(
            {
                "servicio": (on or off).get("servicio"),
                "zone": (on or off)["zone"],
                "joules_con": None if on is None else on["joules"],
                "joules_sin": None if off is None else off["joules"],
                "clase": "estimacion",
            }
        )
    return rows


def _key(row):
    return (row.get("namespace"), row.get("pod"), row.get("zone"))


def _service_key(row):
    return (row.get("servicio"), row.get("zone"))


def _invalid(row, motivo):
    return {
        "namespace": row.get("namespace"),
        "pod": row.get("pod"),
        "servicio": row.get("servicio"),
        "zone": row["zone"],
        "valido": False,
        "motivo": motivo,
        "clase": "estimacion",
    }
