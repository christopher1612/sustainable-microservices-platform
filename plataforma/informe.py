"""One run report. Energy is attached, not used as a trigger.

Edge rows keep their origin and are not summed. Pod network bytes stay on
the pod. Kepler zones stay separate.

Operator declarations (G1, G3, G4) enter the observation as declared fields.
Pod resource records do not: the pair balance is computed after the rules,
as context or as a closed-loop check, and cannot change which rule fires.
"""

if __package__:
    from .dependencias.aristas import edges_from_jaeger, tasas_silencio
    from .dependencias.lectura import lectura_corrida
    from .dependencias.registro_front import edges_from_front_log
    from .metricas.kepler import pod_energy_rows
    from .metricas.pod import pod_rows
    from .motor.balance import DEFAULT_TOLERANCE, comparar, peso_del_par
    from .motor.recomendacion import informar
else:
    # Top-level module, with plataforma/ on sys.path (unittest discovery, entorno scripts).
    from dependencias.aristas import edges_from_jaeger, tasas_silencio
    from dependencias.lectura import lectura_corrida
    from dependencias.registro_front import edges_from_front_log
    from metricas.kepler import pod_energy_rows
    from metricas.pod import pod_rows
    from motor.balance import DEFAULT_TOLERANCE, comparar, peso_del_par
    from motor.recomendacion import informar

DECLARED_FIELDS = ("senal_principal", "joules", "factor_red_cambio", "cambio_de_diseno", "operacional")


class DatosInvalidos(ValueError):
    """A source or a record that cannot be read as what it claims to be.

    fuente names the input: jaeger, jaeger-silencio, registro-front, cpu, red,
    kepler, observacion or balance.
    """

    def __init__(self, fuente, mensaje):
        super().__init__(f"{fuente}: {mensaje}")
        self.fuente = fuente
        self.mensaje = mensaje


def _leer(fuente, funcion, *args, **kwargs):
    try:
        return funcion(*args, **kwargs)
    except DatosInvalidos:
        raise
    except ValueError as exc:
        raise DatosInvalidos(fuente, str(exc)) from exc


def informe_de_fuentes(
    jaeger_payload,
    front_log,
    cpu_query,
    network_query,
    kepler_query,
    completo=False,
    jaeger_silencio=None,
    duracion_meseta_s=60,
    duracion_silencio_s=60,
    declaraciones=None,
    metricas_pods=None,
    antes=None,
    despues=None,
    arista=None,
    tolerancia=DEFAULT_TOLERANCE,
):
    jaeger_edges = _leer("jaeger", edges_from_jaeger, jaeger_payload)
    # front_log None: the front-end log was not supplied. An empty string is a log with no lines.
    front_edges = [] if front_log is None else _leer("registro-front", edges_from_front_log, front_log)
    aristas = lectura_corrida(jaeger_edges, front_edges)
    observacion = {"aristas": aristas, "completo": completo}
    declared = {key: value for key, value in (declaraciones or {}).items() if key in DECLARED_FIELDS}
    observacion.update(declared)
    if jaeger_silencio is not None:
        observacion["silencio_por_arista"] = tasas_silencio(
            jaeger_edges,
            _leer("jaeger-silencio", edges_from_jaeger, jaeger_silencio),
            duracion_meseta_s=duracion_meseta_s,
            duracion_silencio_s=duracion_silencio_s,
        )
    pods = None
    if cpu_query is not None or network_query is not None:
        _leer("cpu", pod_rows, cpu_query, None)
        _leer("red", pod_rows, None, network_query)
        pods = _leer("pods", pod_rows, cpu_query, network_query)
    energia = None if kepler_query is None else _leer("kepler", pod_energy_rows, kepler_query)
    recomendacion = _leer("observacion", informar, observacion)
    report = {
        "aristas": aristas,
        "pods": pods,
        "energia": energia,
        "silencio_por_arista": observacion.get("silencio_por_arista"),
        "recomendacion": recomendacion,
    }
    if declared:
        report["declaraciones"] = declared
    if front_log is None:
        report["fuentes_omitidas"] = ["registro-front"]
    balance = _leer("balance", _balance, recomendacion, metricas_pods, antes, despues, arista, tolerancia)
    if balance is not None:
        report["balance"] = balance
    return report


def _balance(recomendacion, metricas_pods, antes, despues, arista, tolerancia):
    """Pair balance from pod records, or None when no record was supplied."""
    if antes is not None or despues is not None:
        if antes is None or despues is None:
            raise ValueError("el modo antes/después necesita los dos registros")
        if metricas_pods is not None:
            raise ValueError("una ventana sola no se mezcla con antes/después")
        if arista is None:
            raise ValueError("el modo antes/después necesita la arista intervenida u -> v")
        return {"modo": "antes_despues", **comparar(antes, despues, arista[0], arista[1], tolerancia)}
    if metricas_pods is None:
        return None
    services = metricas_pods.get("servicios") or {}
    edges = [] if arista is None else [tuple(arista)]
    for item in recomendacion["recomendaciones"]:
        edge = (item["source"], item["target"])
        if edge not in edges:
            edges.append(edge)
    pares = []
    sin_datos = []
    for source, target in edges:
        declared_edge = arista is not None and (source, target) == tuple(arista)
        if declared_edge or (source in services and target in services):
            pares.append(peso_del_par(metricas_pods, source, target))
        else:
            sin_datos.append({"source": source, "target": target})
    return {"modo": "ventana", "pares": pares, "pares_sin_datos": sin_datos}
