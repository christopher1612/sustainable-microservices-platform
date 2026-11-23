"""Traceable recommendation. Silence is a result, not an empty file.

R1 and R2 stay separate alternatives. A joule is not copied in as a saving.
"""

if __package__:
    from .evaluar import evaluar
else:
    from evaluar import evaluar

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
else:
    from catalogo import cargar_catalogo


def informar(observacion):
    verdict = evaluar(observacion)
    return {
        "recomendaciones": [_recommendation(item) for item in verdict["recomendaciones"]],
        "silencio": [_silence(item) for item in verdict["silencio"]],
    }


# Texts and validation state of R1 to R4 in their current form (k/n and per-edge q), read from the
# catalog (motor_heredado). They back published records and are kept verbatim. A firing on a new
# observation is still not a measured effect: efecto stays no_medido for that observation,
# whatever the state of the rule.
_HEREDADO = cargar_catalogo().documento.motor_heredado
CATALOGO = {
    regla: {"cambio": ficha.cambio, "tradeoff": ficha.tradeoff, "limite": ficha.limite, "condicion": ficha.condicion}
    for regla, ficha in _HEREDADO.fichas.items()
}
ESTADO_DE_VALIDACION = {
    regla: {"estado": validacion.estado, "evidencia": validacion.evidencia}
    for regla, validacion in _HEREDADO.estado_de_validacion.items()
}

SILENCIO = {
    "grafo_incompleto": "El grafo no está declarado completo. No se calcula 1/n.",
    "fuentes_distintas": "Jaeger y el registro del front-end no se suman. No hay un solo conjunto E.",
    "sin_aristas": "No hay ninguna arista con llamadas. Ninguna regla se evalúa.",
    "r4_sin_bytes_de_arista": "Alguna arista no trae bytes completos. R4 no dispara.",
    "r4_bytes_suman_cero": "Las aristas traen bytes, pero suman cero. No hay parte de bytes que calcular. R4 no dispara.",
    "r3_sin_ventana_de_silencio": "No hay tasa de silencio por arista. R3 no dispara.",
    "cpu_o_energia_no_parten_ni_unen": "CPU o energía no parten ni unen servicios.",
    "operacional": "El patrón se etiqueta como operacional y no se recomienda.",
    "cambio_de_factor_de_red": "Cambió el factor de red. No hay cambio de diseño.",
}


def _recommendation(item):
    regla = item["regla"]
    ficha = CATALOGO[regla]
    validacion = ESTADO_DE_VALIDACION[regla]
    return {
        "tipo": "alternativa" if item.get("alternativa_de") else "recomendacion",
        "regla": regla,
        "estado": validacion["estado"],
        "evidencia": validacion["evidencia"],
        "cambio": ficha["cambio"],
        "tradeoff": ficha["tradeoff"],
        "limite": ficha["limite"],
        "condicion_de_realizacion": ficha["condicion"],
        "source": item.get("source"),
        "target": item.get("target"),
        "alternativa_de": item.get("alternativa_de"),
        "k_informados": item.get("k_informados"),
        "k_superados": item.get("k_superados"),
        "k_elegido": None,
        "q_informados": item.get("q_informados"),
        "q_superados": item.get("q_superados"),
        "q_elegido": None,
        "efecto": "no_medido",
        "hueco": "efecto_no_medido",
    }


def _silence(item):
    motivo = item.get("motivo")
    return {
        "tipo": "silencio",
        "guarda": item.get("guarda"),
        "motivo": motivo,
        "texto": SILENCIO.get(motivo, motivo),
        "etiqueta": item.get("etiqueta"),
        "k_elegido": None,
        "hueco": "no_se_emite_regla",
    }
