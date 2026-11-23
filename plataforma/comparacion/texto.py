"""Salida de texto de la comparación 1.1.0: comparabilidad, postcondición, lazo, guardas, efecto y veredicto."""

if __package__ and "." in __package__:
    from ..operaciones.texto import ETIQUETA_REGLA
else:
    from operaciones.texto import ETIQUETA_REGLA


def _pct(valor):
    return "n/d" if valor is None else f"{valor:+.1%}"


def _num(valor):
    if valor is None:
        return "n/d"
    return f"{valor:.6g}"


def comparacion_legible(c):
    e = c.entradas
    lineas = [
        f"Comparación: antes {e.antes.observacion_sha256[:12]}, después {e.despues.observacion_sha256[:12]}; "
        f"catálogo {e.catalogo.version} ({e.catalogo.sha256[:12]}); plataforma {e.plataforma.version}."
    ]
    if e.registro is not None:
        r = e.registro
        lineas.append(
            f"Registro de campaña {r.archivo} ({r.sha256[:12]}): brazo antes {r.brazo_antes} ({len(r.ventanas_antes)} ventanas), "
            f"brazo después {r.brazo_despues} ({len(r.ventanas_despues)} ventanas)."
        )
    if not c.comparable.valor:
        lineas.append("No comparables (entrada rechazada):")
        lineas += [f"  - {m}" for m in c.comparable.motivos]
        lineas += _advertencias(c)
        return "\n".join(lineas) + "\n"
    lineas.append(f"Comparables. Tratadas: {', '.join(e.tratadas or [])}.")
    lineas += _postcondiciones(c)
    lineas += _lazo(c)
    lineas += _controles(c)
    lineas += _efecto(c)
    lineas += _veredictos(c)
    lineas += _advertencias(c)
    return "\n".join(lineas) + "\n"


def _postcondiciones(c):
    lineas = ["", "Postcondición estructural (observación de después, mismas magnitudes del motor):"]
    for p in c.postcondiciones:
        estado = {True: "cumplida", False: "incumplida", None: "no evaluable"}[p.cumplida]
        lineas.append(f"  {p.resultado_id} ({ETIQUETA_REGLA.get(p.regla, '')}): {estado}")
        for t in p.terminos or []:
            valor = t.valor if t.valor is not None else "desconocido"
            margen = f", margen {t.margen}" if t.margen is not None else ""
            detalle = f" [{t.detalle}]" if t.detalle else ""
            lineas.append(f"    - {t.nombre} {t.comparador} {t.umbral}: {valor}{margen}{detalle}")
        if not p.terminos:
            lineas += [f"    - {d}" for d in p.detalle]
    return lineas


def _lazo(c):
    if c.lazo is None:
        return []
    z = c.lazo
    return [
        "",
        "Lazo cerrado (rediagnóstico de la observación de después):",
        f"  deja de emitirse: {', '.join(z.deja_de_emitirse) or 'ninguna'}",
        f"  sigue emitida: {', '.join(z.sigue) or 'ninguna'}",
        f"  aparece emitida: {', '.join(z.aparece) or 'ninguna'}",
        f"  candidatos que cambian de estado: {len(z.transiciones)}",
    ]


def _controles(c):
    if not c.controles:
        return []
    lineas = ["", "Guardas de comparar y control del anfitrión:"]
    for k in c.controles:
        origen = f", {k.origen}" if k.origen else ""
        bloquea = f"; bloquea {', '.join(k.bloquea)}" if k.bloquea and k.estado != "inactiva" else ""
        lineas.append(f"  - {k.id} {k.aspecto}: {k.estado}{origen}{bloquea}. {' '.join(k.evidencia)}")
    return lineas


def _efecto(c):
    f = c.efecto
    if f is None:
        return []
    marcas = f" [{', '.join(f.marcas)}]" if f.marcas else ""
    lineas = ["", f"Efecto por unidad funcional (fuente {f.fuente}, estimador {f.estimador or 'ninguno'}, métrica principal {f.metrica_principal}){marcas}:"]
    for m in f.metricas:
        ic = f" IC95 [{m.ic95_relativo[0]:+.1%}, {m.ic95_relativo[1]:+.1%}]" if m.ic95_relativo else ""
        p = f" p = {m.p:.4g}" if m.p is not None else ""
        holm = f" p_holm = {m.p_holm:.4g}" if m.p_holm is not None else ""
        eq = f" {m.equivalencia}" if m.equivalencia else ""
        nivel = f" [{m.nivel}]" if m.nivel else ""
        lineas.append(
            f"  - {m.id}{nivel} ({m.clase}, {m.rol}): {_num(m.antes)} -> {_num(m.despues)} {m.unidad}, {_pct(m.relativo)}{ic}{p}{holm}, n = {m.n}: {m.sentido}{eq}"
        )
    for b in f.balance:
        lineas.append(f"  balance{' [' + b.nivel + ']' if b.nivel else ''}: {b.clasificacion}: {b.detalle}")
        movidos = [f"{s} {_pct(r)}" for s, r in b.servicios.items() if r is not None and abs(r) > b.tolerancia]
        if movidos:
            lineas.append(f"    servicios fuera de la tolerancia ({b.tolerancia:.0%}): {', '.join(movidos)}")
    lineas += _carbono(f.carbono)
    for motivo in f.motivos:
        lineas.append(f"  - {motivo}")
    return lineas


def _carbono(carbono):
    if not carbono:
        return []
    lineas = [f"  carbono operacional ({carbono.get('estado')}, {carbono.get('clase_carbono')}):"]
    factor = carbono.get("factor")
    if factor:
        lineas.append(f"    factor {factor['valor_g_kwh']} gCO2e/kWh ({factor['tipo']}, {factor['anio']})")
    for nivel, fila in (carbono.get("niveles") or {}).items():
        texto = f"    [{nivel}] energía {_num(fila['energia_j_uf_antes'])} -> {_num(fila['energia_j_uf_despues'])} J/UF (medida)"
        if "delta_operacional_ug_uf" in fila:
            texto += (
                f"; O/R {_num(fila['operacional_ug_uf_antes'])} -> {_num(fila['operacional_ug_uf_despues'])} µgCO2e/UF, "
                f"cambio {_num(fila['delta_operacional_ug_uf'])} (modelado)"
            )
        lineas.append(texto)
        if "delta_incorporado_ug_uf" in fila:
            texto = f"      M/R {_num(fila['incorporado_ug_uf_antes'])} -> {_num(fila['incorporado_ug_uf_despues'])} µgCO2e/UF (declarado, aparte de O)"
            if "delta_sci_ug_uf" in fila:
                texto += f"; SCI con M {_num(fila['sci_ug_uf_antes'])} -> {_num(fila['sci_ug_uf_despues'])}, cambio {_num(fila['delta_sci_ug_uf'])}"
            lineas.append(texto)
        if fila.get("sensibilidad_delta_ug_uf"):
            lineas.append("      sensibilidad del cambio al factor: " + "; ".join(f"{s['tipo']} {s['valor_g_kwh']}: {_num(s['delta_operacional_ug_uf'])}" for s in fila["sensibilidad_delta_ug_uf"]))
    lineas.append(f"    atribuible al diseño: {'sí' if carbono.get('atribuible_al_diseno') else 'no'}")
    return lineas


def _veredictos(c):
    if not c.veredictos:
        return []
    lineas = ["", "Veredicto por recomendación:"]
    for v in c.veredictos:
        impedido = f" (impedido por {', '.join(v.impedido_por)})" if v.impedido_por else ""
        lineas.append(f"  {v.resultado_id}: transformación {v.transformacion}; efecto {v.efecto}{impedido}")
        lineas += [f"    - {x}" for x in v.explicacion[1:]]
    return lineas


def _advertencias(c):
    if not c.advertencias:
        return []
    return ["", "Advertencias:", *[f"  - {a}" for a in c.advertencias]]
