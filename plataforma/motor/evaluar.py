"""Rule engine. Its first job is to stay silent.

A firing guard (G1, G3, G4) precedes the rules: it is recorded and no rule
is emitted. Call shares are computed only on one complete source. Pod CPU, pod
network bytes and Kepler joules do not fire a refactoring. k is reported,
never chosen.
"""

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..infraestructura import es_infraestructura
else:
    # Subpackage loaded top-level, with plataforma/ on sys.path.
    from catalogo import cargar_catalogo
    from infraestructura import es_infraestructura


def _inscribed(symbol):
    """Inscribed set of a baseline parameter, read from the catalog: whole numbers as int, the rest as float."""
    values = cargar_catalogo().parametros_efectivos()[symbol]
    return tuple(int(v) if v.denominator == 1 else float(v) for v in values)


# k for the k/n baseline and q for the per-edge silence ratio (catalog, 02 §2.9). The engine keeps
# its float arithmetic, so these are the values it always compared against: (2, 4, 8) and (0.25, 0.5, 1.0).
INSCRIBED_K = _inscribed("k")
INSCRIBED_Q = tuple(float(q) for q in _inscribed("q"))


SENALES_PRINCIPALES = ("cpu_millicores", "joules")
BOOLEAN_FIELDS = ("completo", "factor_red_cambio", "cambio_de_diseno")


def evaluar(observacion, k=None, q=None):
    """Engine verdict. k and q default to the inscribed sets; a sensitivity analysis passes its own."""
    k = INSCRIBED_K if k is None else tuple(k)
    q = INSCRIBED_Q if q is None else tuple(q)
    _check(observacion)
    silencio = []
    if observacion.get("senal_principal") in SENALES_PRINCIPALES or observacion.get("joules"):
        silencio.append({"guarda": "G1", "motivo": "cpu_o_energia_no_parten_ni_unen"})
    if observacion.get("operacional"):
        silencio.append({"guarda": "G4", "motivo": "operacional", "etiqueta": observacion["operacional"]})
    if observacion.get("factor_red_cambio") and not observacion.get("cambio_de_diseno"):
        silencio.append({"guarda": "G3", "motivo": "cambio_de_factor_de_red"})

    recomendaciones = []
    aristas = _edge_set(observacion.get("aristas") or [])
    origenes = {row.get("origen", "jaeger") for row in aristas}
    incompleto = observacion.get("completo") is not True
    fuentes_distintas = len(origenes) > 1
    if incompleto:
        silencio.append({"motivo": "grafo_incompleto"})
    if fuentes_distintas:
        silencio.append({"motivo": "fuentes_distintas"})
    if not aristas:
        silencio.append({"motivo": "sin_aristas"})
    guarded = any("guarda" in item for item in silencio)
    if aristas and not incompleto and not fuentes_distintas and not guarded:
        recomendaciones.extend(_call_rules(aristas, k))
        if not _edge_bytes(aristas):
            silencio.append({"motivo": "r4_sin_bytes_de_arista"})
        elif sum(row["bytes"] for row in aristas) <= 0:
            silencio.append({"motivo": "r4_bytes_suman_cero"})
        else:
            recomendaciones.extend(_byte_rules(aristas, k))
        if "silencio_por_arista" not in observacion:
            silencio.append({"motivo": "r3_sin_ventana_de_silencio"})
        else:
            pairs = {(row["source"], row["target"]) for row in aristas}
            recomendaciones.extend(_polling_rules(observacion.get("silencio_por_arista") or [], pairs, q))

    return {"recomendaciones": recomendaciones, "silencio": silencio}


def _edge_set(rows):
    """E: inter-service edges with calls, one row per (source, target, origin).

    A service calling itself is not an edge. Two rows of the same pair and
    origin are one edge: their calls add, and their bytes add only when every
    row has them. Row order is kept, so the output order does not change.
    """
    merged = {}
    for row in rows:
        if row["calls"] <= 0 or row["source"] == row["target"]:
            continue
        key = (row["source"], row["target"], row.get("origen", "jaeger"))
        if key not in merged:
            merged[key] = row
            continue
        first = merged[key]
        both_sized = first.get("bytes") is not None and row.get("bytes") is not None
        merged[key] = {
            **first,
            "calls": first["calls"] + row["calls"],
            "bytes": first["bytes"] + row["bytes"] if both_sized else None,
        }
    return list(merged.values())


def _check(observacion):
    """Reject a malformed observation instead of reading it loosely."""
    if not isinstance(observacion, dict):
        raise ValueError("la observación debe ser un objeto")
    for field in BOOLEAN_FIELDS:
        value = observacion.get(field)
        if value is not None and not isinstance(value, bool):
            raise ValueError(f"{field} debe ser verdadero o falso, no {value!r}")
    # joules declares energy readings: True or the readings themselves. A string is ambiguous.
    if isinstance(observacion.get("joules"), str):
        raise ValueError(f"joules debe ser verdadero o las lecturas, no el texto {observacion['joules']!r}")
    signal = observacion.get("senal_principal")
    if signal is not None and signal not in SENALES_PRINCIPALES:
        raise ValueError(f"senal_principal debe ser una de {', '.join(SENALES_PRINCIPALES)}, no {signal!r}")
    label = observacion.get("operacional")
    if label is not None and not isinstance(label, str):
        raise ValueError(f"operacional debe ser una etiqueta de texto, no {label!r}")
    rows = observacion.get("aristas") or []
    if not isinstance(rows, list):
        raise ValueError("aristas debe ser una lista")
    for row in rows:
        if not isinstance(row, dict) or not _name(row.get("source")) or not _name(row.get("target")):
            raise ValueError(f"cada arista necesita source y target: {row!r}")
        where = f"arista {row['source']} -> {row['target']}"
        _count(row.get("calls"), f"{where}: calls")
        if row.get("bytes") is not None:
            _count(row["bytes"], f"{where}: bytes")
    silence = observacion.get("silencio_por_arista") or []
    if not isinstance(silence, list):
        raise ValueError("silencio_por_arista debe ser una lista")
    for row in silence:
        if not isinstance(row, dict):
            raise ValueError(f"cada fila de silencio_por_arista debe ser un objeto: {row!r}")
        where = f"silencio de {row.get('source')} -> {row.get('target')}"
        for field in ("llamadas_meseta", "llamadas_silencio"):
            if row.get(field) is not None:
                _count(row[field], f"{where}: {field}")
        for field in ("duracion_meseta_s", "duracion_silencio_s"):
            value = row.get(field)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not value > 0:
                raise ValueError(f"{where}: {field} debe ser un número de segundos mayor que cero, no {value!r}")


def _count(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} debe ser un entero no negativo, no {value!r}")


def _name(value):
    return isinstance(value, str) and bool(value)


def _call_rules(aristas, ks):
    n = len(aristas)
    total = sum(row["calls"] for row in aristas)
    if n < 2 or total <= 0:
        return []
    fired = []
    for row in aristas:
        share = row["calls"] / total
        exceeded = [k for k in ks if share >= (k / n)]
        if not exceeded:
            continue
        for regla in ("R1", "R2"):
            fired.append(
                {
                    "regla": regla,
                    "source": row["source"],
                    "target": row["target"],
                    "alternativa_de": "R1-R2",
                    "k_informados": list(ks),
                    "k_superados": exceeded,
                    "k_elegido": None,
                    "efecto": "no_medido",
                }
            )
    return fired


def _byte_rules(aristas, ks):
    n = len(aristas)
    total = sum(row["bytes"] for row in aristas)
    fired = []
    for row in aristas:
        share = row["bytes"] / total
        exceeded = [k for k in ks if share >= (k / n)]
        if not exceeded:
            continue
        fired.append(
            {
                "regla": "R4",
                "source": row["source"],
                "target": row["target"],
                "k_informados": list(ks),
                "k_superados": exceeded,
                "k_elegido": None,
                "efecto": "no_medido",
            }
        )
    return fired


def _edge_bytes(aristas):
    return bool(aristas) and all(row.get("bytes") is not None for row in aristas)


def _polling_rules(rows, pairs, qs):
    fired = []
    for row in rows:
        if (row.get("source"), row.get("target")) not in pairs:
            continue
        if es_infraestructura(row.get("source")) or es_infraestructura(row.get("target")):
            continue
        silence_calls = row.get("llamadas_silencio") or 0
        plateau_calls = row.get("llamadas_meseta") or 0
        if silence_calls < 2 or plateau_calls <= 0:
            continue
        silence_s = row.get("duracion_silencio_s") or 0
        plateau_s = row.get("duracion_meseta_s") or 0
        if silence_s <= 0 or plateau_s <= 0:
            continue
        ratio = (silence_calls / silence_s) / (plateau_calls / plateau_s)
        exceeded = [q for q in qs if ratio >= q]
        if not exceeded:
            continue
        fired.append(
            {
                "regla": "R3",
                "source": row["source"],
                "target": row["target"],
                "q_informados": list(qs),
                "q_superados": exceeded,
                "q_elegido": None,
                "efecto": "no_medido",
            }
        )
    return fired
