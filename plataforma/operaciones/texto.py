"""Salida de texto del informe 1.0.0: legible, sin perder la distinción entre guarda y requisito.

Orden: una línea de resumen; las recomendaciones emitidas por preferencia y prioridad, con sus
alternativas sobre la misma arista agrupadas; las bloqueadas (guarda); las abstenidas (requisito),
agrupadas por el requisito que falta; el «por qué no» de cada candidato no emitido, con la
distancia al umbral; las líneas base, los *hotspots* y las advertencias.
"""

from collections import defaultdict

ETIQUETA_REGLA = {"R1": "consolidar", "R2": "agregar", "R3": "notificar", "R4": "proyectar", "R5": "cachear"}


def informe_legible(informe):
    lineas = [_resumen(informe)]
    if not informe.evaluable.valor:
        lineas.append(f"Observación no evaluable: {', '.join(informe.evaluable.motivos)}. No hay resultados por regla.")
        lineas += _advertencias(informe)
        return "\n".join(lineas) + "\n"
    resultados = informe.resultados
    lineas += _entradas(informe)
    lineas += _calidad(informe)
    lineas += _emitidas(informe, resultados)
    lineas += _bloqueadas(resultados)
    lineas += _abstenidas(resultados)
    lineas += _por_que_no(resultados)
    lineas += _lineas_base(informe)
    lineas += _hotspots(informe)
    lineas += carbono_legible(getattr(informe, "carbono", None))
    lineas += _sensibilidad(getattr(informe, "sensibilidad", None))
    lineas += _advertencias(informe)
    return "\n".join(lineas) + "\n"


def _sensibilidad(resultado):
    """La tabla de la sensibilidad (la misma de ``plataforma sensibilidad``), si el informe la incluye (1.2.0)."""
    if not resultado:
        return []
    from .sensibilidad import tabla

    return ["", *tabla(resultado).rstrip("\n").split("\n")]


def _resumen(informe):
    if not informe.evaluable.valor:
        return "Diagnóstico: observación no evaluable."
    cuenta = defaultdict(int)
    for resultado in informe.resultados:
        cuenta[resultado.estado] += 1
    prioridad = informe.prioridad.estado if informe.prioridad else "sin calcular"
    return (
        f"Diagnóstico: {cuenta['emitida']} emitidas, {cuenta['bloqueada']} bloqueadas, "
        f"{cuenta['abstenida']} abstenidas, {cuenta['no_emitida']} no emitidas; prioridad {prioridad}."
    )


def _entradas(informe):
    entradas = informe.entradas
    desviados = [k for k, p in entradas.parametros.items() if p.desviado]
    return [
        f"Observación {entradas.observacion_sha256[:12]}; catálogo {entradas.catalogo.version} ({entradas.catalogo.sha256[:12]}); "
        f"plataforma {entradas.plataforma.version}; enmiendas {', '.join(entradas.enmiendas_aplicadas)}; "
        f"parámetros desviados: {', '.join(desviados) if desviados else 'ninguno'}."
    ]


def _calidad(informe):
    calidad = informe.calidad
    t = calidad.trazas
    orf = ", ".join(f"{o.u}->{o.v} {o.valor}" for o in calidad.orf) or "ninguna"
    return [
        f"Calidad: {t.leidas} trazas leídas, {t.admitidas} admitidas, {t.ambiguas} ambiguas, {t.huerfanas} huérfanas, "
        f"{t.incompletas} incompletas, {t.no_nominales} no nominales; inc_W = {calidad.inc_W}; orf: {orf}."
    ]


def _alcance(resultado):
    a = resultado.alcance
    partes = [resultado.regla, f"({ETIQUETA_REGLA.get(resultado.regla, '')})"]
    if a.operacion:
        partes.append(a.operacion)
    partes.append(f"{a.u} -> {a.v}")
    if a.punto_de_acceso:
        partes.append(a.punto_de_acceso)
    if a.direccion:
        partes.append(a.direccion)
    return " ".join(partes)


def _termino(t):
    if t.valor is None:
        return f"{t.nombre}: desconocido"
    margen = f", margen {t.margen}" if t.margen is not None else ""
    return f"{t.nombre}: {t.valor} frente a {t.umbral}{margen}"


def _calificadores(resultado):
    c = resultado.calificadores
    partes = []
    if c.get("variante"):
        partes.append(str(c["variante"]))
    clase = c.get("clase_temporal")
    if isinstance(clase, dict):
        partes.append(clase.get("predominante"))
    if c.get("incluye_escritura"):
        partes.append("incluye escritura")
    if c.get("por_declaracion"):
        partes.append("por declaración")
    if resultado.estadisticos.get("frontera_incierta"):
        partes.append("frontera incierta")
    return f" [{', '.join(p for p in partes if p)}]" if partes else ""


def _emitidas(informe, resultados):
    emitidas = [r for r in resultados if r.estado == "emitida"]
    lineas = ["", f"Recomendaciones emitidas ({len(emitidas)}), por preferencia y prioridad:"]
    if not emitidas:
        return lineas + ["  ninguna."]
    filas = {f.resultado_id: f for f in (informe.prioridad.orden if informe.prioridad else [])}
    emitidas.sort(key=lambda r: (filas[r.id].rango if r.id in filas else 10**9, r.id))
    por_arista = defaultdict(list)
    for r in resultados:
        if r.regla in ("R1", "R2"):
            por_arista[(r.alcance.u, r.alcance.v)].append(r)
    for posicion, resultado in enumerate(emitidas, start=1):
        lineas.append(f"  {posicion}. {_alcance(resultado)}{_calificadores(resultado)}")
        lineas.append("     " + "; ".join(_termino(t) for t in resultado.terminos))
        fila = filas.get(resultado.id)
        if fila is not None and fila.W is not None:
            energia = f", energía {fila.energia_j_uf} J/UF (modelado)" if fila.energia_j_uf is not None else ""
            if fila.carbono_ug_uf is not None:
                energia += f", carbono {fila.carbono_ug_uf} µgCO2e/UF (modelado)"
            lineas.append(f"     prioridad: rango {fila.rango}, grupo {fila.grupo_empate}, W = {fila.W.mediana} [{fila.W.min}, {fila.W.max}]{energia}")
        elif fila is not None:
            lineas.append(f"     prioridad: rango {fila.rango} sin peso ({', '.join(informe.prioridad.motivos) or 'peso no calculable'})")
        if resultado.regla in ("R1", "R2"):
            otras = [r for r in por_arista[(resultado.alcance.u, resultado.alcance.v)] if r.regla != resultado.regla and r.estado != "no_emitida"]
            for otra in otras:
                lineas.append(f"     alternativa: {_alcance(otra)}: {otra.estado}")
    return lineas


def _bloqueadas(resultados):
    bloqueadas = [r for r in resultados if r.estado == "bloqueada"]
    if not bloqueadas:
        return []
    lineas = ["", f"Bloqueadas por una guarda ({len(bloqueadas)}): el predicado se cumple."]
    for r in bloqueadas:
        lineas.append(f"  - {_alcance(r)}: guarda {r.guarda.id} ({r.guarda.origen}); {'; '.join(r.guarda.evidencia)}")
    return lineas


def _abstenidas(resultados):
    abstenidas = [r for r in resultados if r.estado == "abstenida"]
    if not abstenidas:
        return []
    grupos = defaultdict(list)
    for r in abstenidas:
        grupos[tuple(x.split(" ")[0] for x in r.requisitos_faltantes)].append(r)
    lineas = ["", f"Abstenidas por un requisito que falta ({len(abstenidas)}):"]
    for requisitos, grupo in sorted(grupos.items(), key=lambda par: (-len(par[1]), par[0])):
        lineas.append(f"  {', '.join(requisitos)} ({len(grupo)}):")
        for r in grupo:
            detalle = [x for x in r.requisitos_faltantes if " " in x]
            lineas.append(f"    - {_alcance(r)}" + (f": {'; '.join(detalle)}" if detalle else ""))
    return lineas


def _por_que_no(resultados):
    no_emitidas = [r for r in resultados if r.estado == "no_emitida"]
    if not no_emitidas:
        return []
    lineas = ["", f"Por qué no ({len(no_emitidas)} no emitidas): término que falla y distancia al umbral."]
    for r in no_emitidas:
        falsos = [t for t in r.terminos if t.verdad is False]
        lineas.append(f"  - {_alcance(r)}: {'; '.join(_termino(t) for t in falsos)}")
    return lineas


def _lineas_base(informe):
    base = informe.linea_base
    disparos = [f"{f.u}->{f.v} k = {', '.join(f.k_superados)}" for f in base.k_n if f.magnitud == "llamadas" and f.k_superados]
    elige = ", ".join(f"{e.u}->{e.v}" for e in base.ingenua.elige) or "ninguna"
    unica = "" if base.ingenua.eleccion_unica else " (sin_eleccion_unica)"
    return ["", f"Líneas base: k/n dispara en {'; '.join(disparos) if disparos else 'ninguna arista'}; regla ingenua: {elige}{unica}."]


def _hotspots(informe):
    if not informe.hotspots:
        return []
    lineas = ["", "Hotspots (cuota del CPU por unidad funcional, mediana):"]
    for h in informe.hotspots:
        if h.en_H:
            lineas.append(f"  - {h.servicio}: {h.cuota.mediana:.3f} ({h.etiqueta}{': ' + ', '.join(h.recomendaciones) if h.recomendaciones else ''})")
    return lineas


def _advertencias(informe):
    if not informe.advertencias:
        return []
    return ["", "Advertencias:", *[f"  - {a}" for a in informe.advertencias]]


def carbono_legible(carbono, titulo="Carbono operacional por unidad funcional (ventanas de diagnóstico):"):
    """Líneas del bloque de carbono (informe 1.1.0 o comparación): energía medida, carbono modelado, SCI y sensibilidad."""
    if carbono is None:
        return []
    c = carbono if isinstance(carbono, dict) else {k: getattr(carbono, k) for k in carbono.__dataclass_fields__}
    lineas = ["", titulo]

    def intervalo(valor):
        if valor is None:
            return "no calculable"
        v = valor if isinstance(valor, dict) else {"mediana": valor.mediana, "min": valor.min, "max": valor.max}
        return f"{v['mediana']} [{v['min']}, {v['max']}]"

    if c.get("energia_j_uf") is not None:
        lineas.append(
            f"  energía {intervalo(c['energia_j_uf'])} J/UF (medida, RAPL {'+'.join(c['dominios'])}, del anfitrión); "
            f"potencia {intervalo(c['potencia_w'])} W; productividad {intervalo(c['productividad_uf_s'])} UF/s"
        )
    factor = c.get("factor")
    if factor:
        lineas.append(f"  factor {factor['valor_g_kwh']} gCO2e/kWh ({factor['tipo']}, {factor['anio']}): {factor['fuente']}")
    if c.get("operacional_ug_uf") is not None and c.get("incorporado_ug_uf") is None:
        lineas.append(f"  O/R = {intervalo(c['operacional_ug_uf'])} µgCO2e/UF (modelado); SCI con R = unidad funcional, sin M: {intervalo(c['sci_ug_uf'])}")
    elif c.get("incorporado_ug_uf") is not None:
        lineas.append(
            f"  O/R = {intervalo(c.get('operacional_ug_uf'))} µgCO2e/UF (modelado); M/R = {c['incorporado_ug_uf']} µgCO2e/UF (declarado); "
            f"SCI con R = unidad funcional: con M {intervalo(c.get('sci_ug_uf'))}, sin M {intervalo(c.get('operacional_ug_uf'))}"
        )
    if c.get("sensibilidad_factor"):
        lineas.append("  sensibilidad al factor: " + "; ".join(f"{f['tipo']} {f['valor_g_kwh']}: {f['operacional_ug_uf']}" for f in c["sensibilidad_factor"]))
    lineas.append(f"  frontera: {c['frontera']}")
    for motivo in c.get("motivos") or []:
        lineas.append(f"  - {motivo}")
    return lineas
