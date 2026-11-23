"""Métricas por contenedor desde Prometheus (cAdvisor y kube-state-metrics) en los bordes de cada ventana.

Una captura es el conjunto de consultas instantáneas (``/api/v1/query``) hechas en el inicio y el fin de
cada ventana, con su respuesta cruda:
``{"esquema": "plataforma/captura-prometheus", "base", "consultas": [{"consulta", "tiempo", "respuesta"}]}``.
La escribe el modo en vivo antes de leerla, y se puede volver a leer sin el clúster.

De cada ``(ventana, pod, contenedor)`` sale un registro de métricas con lecturas en los dos bordes
(``lectura: {nivel: pod, bordes: lecturas}``): ``container_cpu_usage_seconds_total``,
``container_cpu_cfs_periods_total``, ``container_cpu_cfs_throttled_periods_total`` y
``container_cpu_cfs_throttled_seconds_total`` (``cpu.stat``), ``container_memory_working_set_bytes``
como muestras de memoria, el límite de CPU de ``kube_pod_container_resource_limits`` y los reinicios de
``kube_pod_container_status_restarts_total``. Lo que cAdvisor no expone (fallos de página, presión, swap)
queda en ``no_registrados``. Un contador que retrocede entre los bordes marca el registro como reiniciado.
"""

import re

CPU = {
    "usage_usec": "container_cpu_usage_seconds_total",
    "nr_periods": "container_cpu_cfs_periods_total",
    "nr_throttled": "container_cpu_cfs_throttled_periods_total",
    "throttled_usec": "container_cpu_cfs_throttled_seconds_total",
}
ESCALA = {"usage_usec": 1_000_000, "nr_periods": 1, "nr_throttled": 1, "throttled_usec": 1_000_000}
MEMORIA = "container_memory_working_set_bytes"
LIMITE = "kube_pod_container_resource_limits"
REINICIOS = "kube_pod_container_status_restarts_total"
NO_REGISTRADOS = [
    "cgroup",
    "memoria.pgfault",
    "memoria.pgmajfault",
    "memoria.psi_full_total_us",
    "memoria.psi_some_total_us",
    "memoria.pswpin",
    "memoria.pswpout",
    "memoria.workingset_refault_anon",
    "memoria.workingset_refault_file",
]
SUFIJO_POD = re.compile(r"-[a-z0-9]{5,10}-[a-z0-9]{5}$")


def selector(ns):
    return f'namespace="{ns}",container!="",container!="POD"'


def consultas(ns):
    """Las consultas que se hacen en cada borde de ventana."""
    filtro = selector(ns)
    salida = [f"{metrica}{{{filtro}}}" for metrica in (*CPU.values(), MEMORIA)]
    salida.append(f'{LIMITE}{{namespace="{ns}",resource="cpu"}}')
    salida.append(f'{REINICIOS}{{namespace="{ns}"}}')
    return salida


def servicio_de_pod(pod, asignaciones=None):
    """Servicio de un pod: el de los manifiestos si se conoce; si no, el nombre sin los sufijos del ReplicaSet."""
    for fila in asignaciones or []:
        if fila["pod"] == pod:
            return fila["servicio"]
    return SUFIJO_POD.sub("", pod)


def _valores(respuesta):
    """{(pod, contenedor): valor} de una respuesta de /api/v1/query de tipo vector."""
    salida = {}
    datos = (respuesta or {}).get("data") or {}
    for fila in datos.get("result") or []:
        etiquetas = fila.get("metric") or {}
        try:
            valor = float((fila.get("value") or [None, None])[1])
        except (TypeError, ValueError):
            continue
        clave = (etiquetas.get("pod"), etiquetas.get("container"))
        if clave[0]:
            salida[clave] = salida.get(clave, 0.0) + valor
    return salida


def metricas(captura, ventanas, asignaciones=None):
    """Registros ``MetricaServicio`` (forma JSON) de una captura, para las ventanas ``{id: (inicio_s, fin_s)}``."""
    indice = {}
    for consulta in captura.get("consultas") or []:
        metrica = consulta["consulta"].split("{", 1)[0]
        indice[(metrica, round(float(consulta["tiempo"]), 3))] = _valores(consulta.get("respuesta"))
    salida = []
    for ventana in sorted(ventanas):
        inicio, fin = (round(float(x), 3) for x in ventanas[ventana])
        lecturas = {campo: (indice.get((m, inicio)), indice.get((m, fin))) for campo, m in CPU.items()}
        if lecturas["usage_usec"][0] is None or lecturas["usage_usec"][1] is None:
            continue
        memoria = (indice.get((MEMORIA, inicio)) or {}, indice.get((MEMORIA, fin)) or {})
        limites = indice.get((LIMITE, fin)) or indice.get((LIMITE, inicio)) or {}
        reinicios = (indice.get((REINICIOS, inicio)) or {}, indice.get((REINICIOS, fin)) or {})
        for pod, contenedor in sorted(set(lecturas["usage_usec"][0]) & set(lecturas["usage_usec"][1])):
            no_registrados = list(NO_REGISTRADOS)
            cpu, reiniciado = {}, False
            for campo, (a, b) in lecturas.items():
                if a is None or b is None or (pod, contenedor) not in a or (pod, contenedor) not in b:
                    cpu[campo] = {"inicio": 0, "fin": 0}
                    no_registrados.append(f"cpu.{campo}")
                    continue
                x, y = (int(round(v[(pod, contenedor)] * ESCALA[campo])) for v in (a, b))
                reiniciado = reiniciado or y < x
                cpu[campo] = {"inicio": max(x, 0), "fin": max(y, 0)}
            muestras = [int(m[(pod, contenedor)]) for m in memoria if (pod, contenedor) in m]
            if not muestras:
                no_registrados.append("memoria.current_muestras")
            reinicio_a, reinicio_b = reinicios[0].get((pod, contenedor)), reinicios[1].get((pod, contenedor))
            if reinicio_a is not None and reinicio_b is not None and reinicio_b > reinicio_a:
                reiniciado = True
            limite = limites.get((pod, contenedor))
            if not limites:
                no_registrados.append("limite_cpu_milinucleos")
            cero = {"inicio": 0, "fin": 0}
            salida.append(
                {
                    "ventana": ventana,
                    "servicio": servicio_de_pod(pod, asignaciones),
                    "pod": pod,
                    "contenedor": contenedor,
                    "cgroup": "no_registrado",
                    "cpu": cpu,
                    "memoria": {
                        "current_muestras": muestras,
                        **{c: cero for c in ("pgfault", "pgmajfault", "workingset_refault_anon", "workingset_refault_file", "pswpin", "pswpout", "psi_some_total_us", "psi_full_total_us")},
                    },
                    "perf": None,
                    "red": None,
                    "limite_cpu_milinucleos": None if limite is None else int(round(limite * 1000)),
                    "reiniciado": reiniciado,
                    "lectura": {"nivel": "pod", "bordes": "lecturas", "no_registrados": sorted(set(no_registrados))},
                }
            )
    return salida
