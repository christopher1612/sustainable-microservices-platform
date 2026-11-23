"""Samples of a Prometheus instant-vector answer.

A failed query, a range answer or a value that is not a finite number is
invalid data. It is not an empty result and it is not zero.
"""

import math


def muestras(query):
    """Return [(labels, value)] of an instant vector, or [] when the query was not supplied."""
    if query is None:
        return []
    if isinstance(query, dict) and query.get("status") == "error":
        raise ValueError(f"la consulta de Prometheus falló: {query.get('errorType')}: {query.get('error')}")
    data = query.get("data") if isinstance(query, dict) else None
    if not isinstance(data, dict) or not isinstance(data.get("result"), list):
        raise ValueError(
            "formato no reconocido: se espera la respuesta de la API de Prometheus, "
            "con la lista de series en «data.result»"
        )
    samples = []
    for sample in data["result"]:
        labels = sample.get("metric") if isinstance(sample, dict) else None
        if not isinstance(labels, dict):
            raise ValueError("formato no reconocido: una serie no tiene etiquetas («metric»)")
        value = sample.get("value")
        if not isinstance(value, (list, tuple)) or len(value) != 2:
            raise ValueError(f"la serie {_name(labels)} no trae «value» de un vector instantáneo")
        try:
            number = float(value[1])
        except (TypeError, ValueError):
            raise ValueError(f"la serie {_name(labels)} trae un valor que no es un número: {value[1]!r}") from None
        if not math.isfinite(number):
            raise ValueError(f"la serie {_name(labels)} trae un valor no finito: {value[1]!r}")
        samples.append((labels, number))
    return samples


def _name(labels):
    pod = labels.get("pod") or labels.get("pod_name")
    container = labels.get("container")
    if pod and container:
        return f"{pod}/{container}"
    return pod or str(labels)
