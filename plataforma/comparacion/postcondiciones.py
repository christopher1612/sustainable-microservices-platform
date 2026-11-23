"""Postcondición estructural de cada recomendación tratada (02 §2.1–§2.5) y lazo cerrado.

La postcondición se evalúa sobre la observación posterior con las mismas magnitudes del motor
(``operaciones.magnitudes.Medidas``): llamadas por activación ``M_t``, llamadas por transacción ``R_t``,
llamadas de una arista en todas las ventanas, sondeos en silencio ``n_s``, ``β`` por punto de acceso y
llamadas por unidad funcional. Cada término lleva su valor, su umbral y su margen exacto (E6), y la
evaluación es trivalente: un término falso decide «incumplida»; si no, uno desconocido deja la
postcondición «no evaluable»; si todos se cumplen, «cumplida».

Lecturas donde la especificación no fija la forma (f4-cierre, §3):

- «``R_t`` por transacción igual al previo» compara, por operación y arista, la mediana superior de
  ``R_t`` sobre las transacciones nominales de antes y de después (las transacciones no se pueden
  emparejar entre dos observaciones). Una arista que aparece o desaparece cuenta como cambio. Las
  aristas que la intervención declara como efecto lateral (``laterales``) quedan fuera; con varias
  recomendaciones tratadas a la vez, también las aristas propias de las demás (``otras_tratadas``): las de
  `v` si la otra es R1, su arista `u -> v` en las demás reglas. No hace falta repetirlas con ``--lateral``;
- el «conjunto de operaciones estable» se exige en todas las reglas (02 lo escribe en R1; en las demás
  una operación que desaparece haría vacía la comprobación de las otras aristas);
- ``M_t ≤ m_desp`` se evalúa con el mismo requisito de detección ``N_o ≥ N_min``: con menos
  transacciones el término queda desconocido.
"""

from fractions import Fraction

if __package__ and "." in __package__:
    from ..operaciones.aritmetica import exacto, margen, med_sup, satisface
else:
    from operaciones.aritmetica import exacto, margen, med_sup, satisface

DESCRIPCIONES = {
    "R1": "c(u -> v) = 0 en todas las ventanas; v retirado (sin spans ni despliegue) en fusión o biblioteca completa; R_t de las aristas ajenas a v igual al previo; operaciones estables",
    "R2": "M_t(u -> v) <= m_desp en toda transacción nominal de o; R_t de las aristas ajenas igual al previo; operaciones estables",
    "R3": "n_s = 0 en el alcance; aparece la arista de aviso v => u o se declara no visible; operaciones estables",
    "R4": "beta después <= beta antes · (1 - u_frac) + delta_post · beta antes; R_t igual en todas las aristas; tamaños de carga útil sin comprimir; operaciones estables",
    "R5": "llamadas por unidad funcional del alcance <= (1 - h_inter + delta_post) veces las previas; R5 no se satisface después; operaciones estables",
}


def termino(nombre, comparador, valor, umbral, detalle=None, faltan=None):
    """Término evaluado: con valor None queda desconocido y ``faltan`` dice por qué."""
    if valor is None:
        return {"nombre": nombre, "comparador": comparador, "valor": None, "umbral": exacto(umbral), "margen": None, "cumple": None, "detalle": faltan or detalle}
    return {
        "nombre": nombre,
        "comparador": comparador,
        "valor": exacto(valor),
        "umbral": exacto(umbral),
        "margen": exacto(margen(valor, comparador, umbral)),
        "cumple": satisface(valor, comparador, umbral),
        "detalle": detalle,
    }


def _limpio(t):
    return {k: v for k, v in t.items() if v is not None or k in ("valor", "umbral", "margen", "cumple")}


def comprobar(resultado, antes, despues, parametros, intervencion, informe_despues):
    """Postcondición comprobada (modelo ``PostcondicionComprobada`` 1.1.0) de un resultado del informe de antes."""
    regla = resultado.regla
    descripcion = DESCRIPCIONES.get(regla, "postcondición de la regla")
    if resultado.postcondicion is None:
        return {
            "resultado_id": resultado.id,
            "regla": regla,
            "descripcion": descripcion,
            "cumplida": None,
            "detalle": [f"sin postcondición en el informe de antes (estado {resultado.estado}): tratamiento fuera del motor, no se verifica"],
            "terminos": [],
        }
    funcion = {"R1": _r1, "R2": _r2, "R3": _r3, "R4": _r4, "R5": _r5}[regla]
    terminos = funcion(resultado, antes, despues, parametros, intervencion, informe_despues)
    terminos.append(_operaciones_estables(antes.medidas, despues.medidas))
    verdades = [t["cumple"] for t in terminos]
    cumplida = False if False in verdades else (None if None in verdades else True)
    detalle = [f"{t['nombre']}: {t['valor'] if t['valor'] is not None else 'desconocido'} frente a {t['umbral']}" for t in terminos]
    return {
        "resultado_id": resultado.id,
        "regla": regla,
        "descripcion": descripcion,
        "cumplida": cumplida,
        "detalle": detalle,
        "terminos": [_limpio(t) for t in terminos],
    }


# ---------------------------------------------------------------- términos comunes


def _operaciones(medidas):
    return {op for op in medidas.operaciones if not op.startswith("propia ")}


def _operaciones_estables(antes, despues):
    a, d = _operaciones(antes), _operaciones(despues)
    cambio = sorted(a ^ d)
    detalle = "sin cambios" if not cambio else f"desaparecen {sorted(a - d) or 'ninguna'}; aparecen {sorted(d - a) or 'ninguna'}"
    return termino("operaciones distintas entre antes y después", "=", len(cambio), 0, detalle)


def r_t_por_operacion(medidas):
    """{(operación, u, v): med⁺(R_t)} sobre las transacciones nominales de cada operación."""
    salida = {}
    for op, operacion in medidas.operaciones.items():
        aristas = {(ll.u, ll.v) for traza in operacion.T for ll in traza.llamadas}
        for u, v in sorted(aristas):
            salida[(op, u, v)] = med_sup(medidas.multiplicidad(op, u, v).R)
    return salida


def _aristas_iguales(antes, despues, excluir, nombre):
    """Término: número de pares (operación, arista) cuya mediana de R_t cambió, fuera de las excluidas."""
    a, d = r_t_por_operacion(antes), r_t_por_operacion(despues)
    comunes = set(antes.operaciones) & set(despues.operaciones)
    cambios = []
    for clave in sorted(set(a) | set(d)):
        op, u, v = clave
        if op not in comunes or excluir(u, v):
            continue
        previo, posterior = a.get(clave, 0), d.get(clave, 0)
        if previo != posterior:
            cambios.append(f"[{op}] {u}->{v} {previo} -> {posterior}")
    detalle = "R_t (mediana por transacción) igual en todas" if not cambios else "; ".join(cambios)
    return termino(nombre, "=", len(cambios), 0, detalle)


def _laterales(intervencion, resultado):
    return set((intervencion.get("laterales") or {}).get(resultado.id, []))


def propia(resultado):
    """Predicado (a, b) -> bool de las aristas que la propia transformación del resultado cambia."""
    u, v = resultado.alcance.u, resultado.alcance.v
    if resultado.regla == "R1":
        return lambda a, b: v in (a, b)
    return lambda a, b: (a, b) == (u, v)


def _excluidas(intervencion, resultado, propio):
    """Aristas fuera de «ajenas»: las propias, las laterales declaradas y las propias de las otras tratadas."""
    laterales = _laterales(intervencion, resultado)
    otras = [propia(r) for r in (intervencion.get("otras_tratadas") or {}).get(resultado.id, [])]
    return lambda a, b: propio(a, b) or f"{a}->{b}" in laterales or any(o(a, b) for o in otras)


def _n_min_cumple(medidas, op, parametros):
    operacion = medidas.operaciones.get(op)
    return operacion is not None and operacion.N >= parametros["N_min"]


# ---------------------------------------------------------------- R2 (02 §2.2)


def _r2(resultado, antes, despues, parametros, intervencion, informe_despues):
    op, u, v = resultado.alcance.operacion, resultado.alcance.u, resultado.alcance.v
    m_desp = Fraction((intervencion.get("m_desp") or {}).get(resultado.id, resultado.postcondicion.valor))
    previo = antes.medidas.multiplicidad(op, u, v) if op in antes.medidas.operaciones else None
    dist_previa = _distribucion(previo.M if previo else None)
    nombre = f"max M_t({u}->{v}) en las transacciones nominales de {op}"
    if op not in despues.medidas.operaciones:
        t = termino(nombre, "<=", None, m_desp, faltan=f"la operación {op} no aparece después")
    elif not _n_min_cumple(despues.medidas, op, parametros):
        n = despues.medidas.operaciones[op].N
        t = termino(nombre, "<=", None, m_desp, faltan=f"pocas_trazas (N_o = {n} < N_min = {exacto(parametros['N_min'])})")
    else:
        posterior = despues.medidas.multiplicidad(op, u, v)
        if posterior.M is None:
            t = termino(nombre, "<=", None, m_desp, faltan="referencia_al_padre (activaciones no observables ni declaradas)")
        else:
            detalle = f"M_t antes {dist_previa}, después {_distribucion(posterior.M)} ({len(posterior.M)} transacciones)"
            t = termino(nombre, "<=", max(posterior.M) if posterior.M else 0, m_desp, detalle)
    ajenas = _aristas_iguales(
        antes.medidas,
        despues.medidas,
        _excluidas(intervencion, resultado, propia(resultado)),
        f"aristas ajenas a {u}->{v} con R_t distinto del previo",
    )
    return [t, ajenas]


def _distribucion(valores):
    if valores is None:
        return "no observable"
    if not valores:
        return "{}"
    cuenta = {}
    for x in valores:
        cuenta[x] = cuenta.get(x, 0) + 1
    return "{" + ", ".join(f"{k}: {n}" for k, n in sorted(cuenta.items())) + "}"


# ---------------------------------------------------------------- R1 (02 §2.1)


def _r1(resultado, antes, despues, parametros, intervencion, informe_despues):
    u, v = resultado.alcance.u, resultado.alcance.v
    llamadas = sum(1 for ll in despues.admision.llamadas if (ll.u, ll.v) == (u, v))
    terminos = [termino(f"c({u}->{v}) en todas las ventanas", "=", llamadas, 0)]
    variante = resultado.calificadores.get("variante")
    if variante in ("fusion", "biblioteca"):
        spans_v = sum(1 for s in despues.leida.spans if s.servicio == v)
        terminos.append(termino(f"spans emitidos por {v}", "=", spans_v, 0))
        manifiestos = despues.leida.documento.manifiestos
        if manifiestos is None:
            terminos.append(termino(f"despliegues de {v} en el volcado de manifiestos", "=", None, 0, faltan="sin volcado de manifiestos después"))
        else:
            n = sum(1 for d in manifiestos.despliegues if d.servicio == v)
            terminos.append(termino(f"despliegues de {v} en el volcado de manifiestos", "=", n, 0))
    terminos.append(
        _aristas_iguales(
            antes.medidas,
            despues.medidas,
            _excluidas(intervencion, resultado, propia(resultado)),
            f"aristas ajenas a {v} con R_t distinto del previo",
        )
    )
    return terminos


# ---------------------------------------------------------------- R3 (02 §2.3)


def _r3(resultado, antes, despues, parametros, intervencion, informe_despues):
    u, v, ep = resultado.alcance.u, resultado.alcance.v, resultado.alcance.punto_de_acceso
    nombre = f"n_s({u}->{v}, {ep})"
    if not despues.medidas.silencio.pares:
        t = termino(nombre, "=", None, 0, faltan="sin_silencio después (ninguna ventana de silencio tras una meseta)")
    else:
        _, silencio = despues.medidas.alcances_sondeo().get((u, v, ep), ([], []))
        t = termino(nombre, "=", len(silencio), 0)
    if resultado.id in (intervencion.get("aviso_no_visible") or []):
        aviso = termino(f"llamadas de aviso {v}->{u}", ">=", 1, 1, "declarado no visible por la intervención (mensajería no trazada)")
    else:
        n = sum(1 for ll in despues.admision.llamadas if (ll.u, ll.v) == (v, u))
        aviso = termino(f"llamadas de aviso {v}->{u}", ">=", n, 1)
    return [t, aviso]


# ---------------------------------------------------------------- R4 (02 §2.4)


def _r4(resultado, antes, despues, parametros, intervencion, informe_despues):
    u, v, ep, direccion = resultado.alcance.u, resultado.alcance.v, resultado.alcance.punto_de_acceso, resultado.alcance.direccion
    cota = Fraction(resultado.postcondicion.valor)
    llamadas = despues.medidas.alcances_punto().get((u, v, ep), [])
    nombre = f"beta({u}->{v}, {ep}, {direccion}) después"
    tamanos = [ll.tamanos[direccion] for ll in llamadas]
    if not llamadas:
        t = termino(nombre, "<=", None, cota, faltan="sin llamadas del alcance en la meseta posterior")
    elif any(x is None for x in tamanos):
        t = termino(nombre, "<=", None, cota, faltan=f"tamanos_incompletos ({sum(1 for x in tamanos if x is None)} de {len(tamanos)})")
    else:
        t = termino(nombre, "<=", med_sup(tamanos), cota, f"antes {resultado.estadisticos.get('beta')} B")
    censo = _aristas_iguales(antes.medidas, despues.medidas, lambda a, b: False, "aristas con R_t distinto del previo (censo invariante)")
    no_admisibles = sum(1 for ll in llamadas if ll.tamanos.get("motivo") == "no_es_carga_util_sin_comprimir")
    sin_tamano = sum(1 for ll in llamadas if ll.tamanos.get("motivo") == "sin_tamano")
    nombre_carga = "llamadas del alcance con tamaño de cable o comprimido"
    if not llamadas or (sin_tamano and not no_admisibles):
        carga = termino(nombre_carga, "=", None, 0, faltan="sin llamadas del alcance" if not llamadas else f"tamanos_incompletos ({sin_tamano} de {len(llamadas)})")
    else:
        carga = termino(nombre_carga, "=", no_admisibles, 0)
    return [t, censo, carga]


# ---------------------------------------------------------------- R5 (02 §2.5)


def _r5(resultado, antes, despues, parametros, intervencion, informe_despues):
    u, v, ep = resultado.alcance.u, resultado.alcance.v, resultado.alcance.punto_de_acceso
    cota = Fraction(resultado.postcondicion.valor)
    nombre = f"llamadas por UF de {u}->{v} {ep}: después / antes"
    previas, u_antes = len(antes.medidas.alcances_punto().get((u, v, ep), [])), antes.medidas.unidades()
    posteriores, u_despues = len(despues.medidas.alcances_punto().get((u, v, ep), [])), despues.medidas.unidades()
    if not u_antes or not u_despues:
        t = termino(nombre, "<=", None, cota, faltan="unidades funcionales no conocidas en algún lado")
    elif previas == 0:
        t = termino(nombre, "<=", None, cota, faltan="sin llamadas del alcance antes")
    else:
        razon = Fraction(posteriores, u_despues) / Fraction(previas, u_antes)
        t = termino(nombre, "<=", razon, cota, f"{previas}/{u_antes} antes, {posteriores}/{u_despues} después")
    estado = None
    for r in informe_despues.resultados or []:
        if r.regla == "R5" and (r.alcance.u, r.alcance.v, r.alcance.punto_de_acceso) == (u, v, ep):
            estado = r.estado
    if estado is None:
        sigue = termino("R5 satisfecha después en el alcance", "=", 0, 0, "sin candidato R5 en el alcance después (sin lecturas)")
    elif estado == "abstenida":
        sigue = termino("R5 satisfecha después en el alcance", "=", None, 0, faltan="R5 abstenida después: el predicado no es evaluable")
    else:
        sigue = termino("R5 satisfecha después en el alcance", "=", int(estado in ("emitida", "bloqueada")), 0, f"estado después: {estado}")
    return [t, sigue]


# ---------------------------------------------------------------- lazo cerrado


def lazo(informe_antes, informe_despues, sha_despues):
    """Qué deja de emitirse, qué sigue y qué aparece al rediagnosticar la observación posterior."""
    antes = {r.id: r.estado for r in informe_antes.resultados or []}
    despues = {r.id: r.estado for r in informe_despues.resultados or []}
    emit_a = {i for i, e in antes.items() if e == "emitida"}
    emit_d = {i for i, e in despues.items() if e == "emitida"}
    transiciones = [
        {"id": i, "antes": antes.get(i), "despues": despues.get(i)}
        for i in sorted(set(antes) | set(despues))
        if antes.get(i) != despues.get(i)
    ]
    return {
        "informe_despues_sha256": sha_despues,
        "deja_de_emitirse": sorted(emit_a - emit_d),
        "sigue": sorted(emit_a & emit_d),
        "aparece": sorted(emit_d - emit_a),
        "transiciones": transiciones,
    }
