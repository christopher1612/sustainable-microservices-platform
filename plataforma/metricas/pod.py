"""Pod CPU and network from a Prometheus instant vector.

CPU arrives as cores per second and is reported in millicores. The CPU of
a pod is the sum of its containers (the pause container excluded), or its
pod-level series when the query returns one. Network bytes per second stay
on the pod. They are not a share of an edge, and a missing series is not zero.
"""

if __package__:
    from .prometheus import muestras
else:
    from prometheus import muestras

PAUSE_CONTAINERS = {"POD", "pause"}


def pod_rows(cpu_query, network_query):
    rows = {}
    for key, cpu in _cpu_by_pod(muestras(cpu_query)).items():
        _row(rows, key)["cpu_millicores"] = int(round(cpu * 1000))
    for key, network in _network_by_pod(muestras(network_query)).items():
        _row(rows, key)["network_bytes_per_s"] = int(round(network))
    return [rows[key] for key in sorted(rows)]


def _cpu_by_pod(samples):
    """Cores per pod. Containers of one pod add up; a pod-level series (no container) is the total."""
    named, total = {}, {}
    for metric, value in samples:
        if _paused(metric):
            continue
        key = _key(metric)
        container = metric.get("container")
        if not container:
            if key in total:
                raise ValueError(f"CPU: el pod {key[1]} trae más de una serie sin contenedor")
            total[key] = value
            continue
        containers = named.setdefault(key, {})
        if container in containers:
            raise ValueError(f"CPU: el pod {key[1]} trae dos series del contenedor {container}")
        containers[container] = value
    cores = {key: sum(values.values()) for key, values in named.items()}
    cores.update(total)
    return cores


def _network_by_pod(samples):
    """Bytes per second per pod. The pod shares one network namespace: series that disagree are not added."""
    values = {}
    for metric, value in samples:
        if _paused(metric):
            continue
        values.setdefault(_key(metric), set()).add(value)
    for key, seen in values.items():
        if len(seen) > 1:
            raise ValueError(f"red: el pod {key[1]} trae varias series con valores distintos; no se suman ni se elige una")
    return {key: seen.pop() for key, seen in values.items()}


def _paused(metric):
    return metric.get("container") in PAUSE_CONTAINERS


def _key(metric):
    return (metric.get("namespace"), metric.get("pod"))


def _row(rows, key):
    return rows.setdefault(
        key,
        {
            "namespace": key[0],
            "pod": key[1],
            "cpu_millicores": None,
            "network_bytes_per_s": None,
            "origen": "prometheus",
        },
    )
