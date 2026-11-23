"""Guardas de ``comparar`` (02 §2.8) y control del anfitrión, aspecto por aspecto.

- **G3** (factor de red): si el factor de emisión, su tipo, su fuente, su año o la región y zona de los
  nodos difieren entre antes y después, el cambio de carbono no se atribuye al diseño (se informa como
  variación operacional). Bloquea solo el veredicto de carbono.
- **G4** (política operacional): objetos de autoescalado que apuntan a un despliegue del espacio de
  nombres, réplicas distintas entre antes y después o variables dentro de una ventana, y asignación de
  pods a nodos distinta. La migración de pods cambia la potencia sin cambiar las réplicas
  (``documentacion/slr/extraccion/3E8M7XQT.md``). Bloquea el veredicto de efecto y el de carbono.
- **Anfitrión**: turbo, gobernador (y EPP si el registro o la observación 1.2.0 lo traen) y cpuset del generador. La frecuencia
  de CPU cambia la energía sin tocar el diseño (``CENJINRU.md``). Bloquea el efecto y el carbono.

Cada aspecto queda ``activa`` (difiere: bloquea), ``inactiva`` (igual, evidenciado o declarado) o
``no_evaluada`` (sin evidencia en algún lado). Como G4 en ``diagnosticar`` (02 §2.8), una declaración
explícita respalda la ausencia de evidencia y una evidencia de cambio prevalece sobre una declaración
(conflicto: se bloquea). Un aspecto ``no_evaluada`` sin declaración también impide atribuir el efecto:
es la lectura conservadora (f4-cierre, §3). El cpuset del generador solo bloquea si consta en los dos
lados y difiere: con carga abierta el trabajo del generador es igual en los dos brazos y se cancela en la
diferencia pareada (04 §4.3).

Declaraciones admitidas (``--declarar ASPECTO=EVIDENCIA``): ``sin_politicas_operacionales`` (respalda
autoescalado y réplicas; también vale la declaración ``operacional`` de las dos observaciones),
``asignacion_fija`` (pods fijados a sus nodos, p. ej. por ``nodeSelector``) y ``anfitrion_fijo``.
"""

DECLARABLES = ("sin_politicas_operacionales", "asignacion_fija", "anfitrion_fijo")
RESPALDO = {
    "autoescalado": "sin_politicas_operacionales",
    "replicas": "sin_politicas_operacionales",
    "asignacion": "asignacion_fija",
    "turbo": "anfitrion_fijo",
    "gobernador": "anfitrion_fijo",
    "epp": "anfitrion_fijo",
}
BLOQUEA = {"G3": ["carbono"], "G4": ["efecto", "carbono"], "anfitrion": ["efecto", "carbono"]}


def control(id_, aspecto, estado, antes, despues, evidencia, declaraciones, origen_evidencia="evidenciada"):
    """Un aspecto con su estado final tras aplicar la declaración que lo respalda, si la hay."""
    declaracion = declaraciones.get(RESPALDO.get(aspecto))
    origen = origen_evidencia if estado != "no_evaluada" else None
    evidencia = list(evidencia)
    if declaracion is not None:
        evidencia.append(f"declarado {RESPALDO[aspecto]}: {declaracion}")
        if estado == "no_evaluada":
            estado, origen = "inactiva", "declarada"
        elif estado == "inactiva":
            origen = "ambas"
        else:
            origen = "ambas"
            evidencia.append("conflicto: la evidencia muestra un cambio que la declaración niega; se bloquea")
    return {"id": id_, "aspecto": aspecto, "estado": estado, "origen": origen, "antes": antes, "despues": despues, "bloquea": BLOQUEA[id_], "evidencia": evidencia}


def _comparar(a, d):
    if a is None or d is None:
        return "no_evaluada"
    return "inactiva" if a == d else "activa"


# ---------------------------------------------------------------- G3


def g3(doc_antes, doc_despues):
    factores = []
    for doc in (doc_antes, doc_despues):
        f = doc.declaraciones.factor_emision if doc.declaraciones else None
        factores.append(None if f is None else {"valor_g_kwh": f.valor_g_kwh, "tipo": f.tipo, "fuente": f.fuente, "anio": f.anio})
    a, d = factores
    estado = _comparar(a, d)
    evidencia = ["factor de emisión declarado en las dos observaciones" if estado != "no_evaluada" else "factor de emisión no declarado en algún lado: el carbono se abstiene"]
    if estado == "activa":
        evidencia.append("el factor, su tipo, su fuente o su año difieren: el cambio de carbono es una variación operacional, no del diseño")
    salida = [control("G3", "factor_emision", estado, a, d, evidencia, {})]
    regiones = [_regiones(doc) for doc in (doc_antes, doc_despues)]
    ra, rd = regiones
    if ra is None and rd is None:
        salida.append(
            {
                "id": "G3",
                "aspecto": "region",
                "estado": "inactiva" if estado == "inactiva" else estado,
                "origen": "declarada" if estado == "inactiva" else None,
                "antes": None,
                "despues": None,
                "bloquea": BLOQUEA["G3"],
                "evidencia": ["sin etiquetas de región en ningún lado: la región es la que nombra el factor declarado (misma fuente en los dos lados)"],
            }
        )
    else:
        estado_r = _comparar(ra, rd)
        salida.append(control("G3", "region", estado_r, ra, rd, [f"región y zona de los nodos: {ra} antes, {rd} después"], {}))
    return salida


def _regiones(doc):
    m = doc.manifiestos
    if m is None or not m.nodos or all(n.region is None and n.zona is None for n in m.nodos):
        return None
    return sorted({f"{n.region}/{n.zona}" for n in m.nodos})


# ---------------------------------------------------------------- G4 y anfitrión desde observaciones


def _declaraciones_observacion(doc_antes, doc_despues, declaraciones):
    """Las del operador (``--declarar``) y ``sin_politicas_operacionales`` si las dos observaciones la declaran."""
    salida = dict(declaraciones)
    marcas = []
    for doc in (doc_antes, doc_despues):
        op = doc.declaraciones.operacional if doc.declaraciones else None
        marcas.append(getattr(op, "sin_politicas_operacionales", False) is True)
    if all(marcas) and "sin_politicas_operacionales" not in salida:
        salida["sin_politicas_operacionales"] = "declaración operacional de las dos observaciones"
    return salida


def g4_observaciones(doc_antes, doc_despues, ventanas_antes, ventanas_despues, declaraciones):
    declaraciones = _declaraciones_observacion(doc_antes, doc_despues, declaraciones)
    m_a, m_d = doc_antes.manifiestos, doc_despues.manifiestos
    salida = []
    if m_a is None or m_d is None:
        falta = "sin volcado de manifiestos " + ("antes" if m_a is None else "después")
        for aspecto in ("autoescalado", "replicas", "asignacion"):
            salida.append(control("G4", aspecto, "no_evaluada", None, None, [falta], declaraciones))
        return salida
    objetos = sorted({f"{o.tipo}/{o.nombre}->{o.objetivo}" for m in (m_a, m_d) for o in m.objetos_autoescalado})
    salida.append(control("G4", "autoescalado", "activa" if objetos else "inactiva", [o for o in objetos], [], [f"objetos de autoescalado: {objetos or 'ninguno encontrado'}"], declaraciones))
    rep_a, var_a = _replicas(m_a, ventanas_antes)
    rep_d, var_d = _replicas(m_d, ventanas_despues)
    if rep_a is None or rep_d is None:
        salida.append(control("G4", "replicas", "no_evaluada", rep_a, rep_d, ["réplicas no registradas por ventana en algún lado"], declaraciones))
    else:
        estado = "activa" if rep_a != rep_d or var_a or var_d else "inactiva"
        evidencia = [f"réplicas por servicio: {rep_a} antes, {rep_d} después"]
        if var_a or var_d:
            evidencia.append(f"réplicas variables dentro de una ventana: {sorted(var_a | var_d)}")
        salida.append(control("G4", "replicas", estado, rep_a, rep_d, evidencia, declaraciones))
    asig_a, asig_d = _asignacion(m_a, ventanas_antes), _asignacion(m_d, ventanas_despues)
    estado = _comparar(asig_a, asig_d)
    evidencia = ["asignación de pods a nodos no registrada en algún lado"] if estado == "no_evaluada" else [f"nodos por servicio: {asig_a} antes, {asig_d} después"]
    salida.append(control("G4", "asignacion", estado, asig_a, asig_d, evidencia, declaraciones))
    return salida


def _replicas(manifiestos, ventanas):
    """({servicio: réplicas}, {servicios con réplicas variables}) en las ventanas dadas; (None, set()) si no constan."""
    salida, variables = {}, set()
    for d in manifiestos.despliegues:
        intervalos = [d.replicas_por_ventana[v] for v in ventanas if v in d.replicas_por_ventana]
        if not intervalos:
            if d.replicas_declaradas is None:
                return None, set()
            salida[d.servicio] = d.replicas_declaradas
            continue
        minimos = {i[0] for i in intervalos}
        maximos = {i[1] for i in intervalos}
        if len(minimos | maximos) > 1:
            variables.add(d.servicio)
        salida[d.servicio] = max(maximos)
    return dict(sorted(salida.items())), variables


def _asignacion(manifiestos, ventanas):
    if not manifiestos.asignaciones:
        return None
    salida = {}
    for a in manifiestos.asignaciones:
        if not ventanas or set(a.ventanas) & set(ventanas):
            salida.setdefault(a.servicio, set()).add(a.nodo)
    return {s: sorted(n) for s, n in sorted(salida.items())} or None


def anfitrion_observaciones(doc_antes, doc_despues, declaraciones):
    a, d = doc_antes.anfitrion, doc_despues.anfitrion
    salida = []
    for aspecto, campo in (("turbo", "no_turbo"), ("gobernador", "gobernador"), ("epp", "epp")):
        va, vd = getattr(a, campo, None), getattr(d, campo, None)
        if aspecto == "epp" and va is None and vd is None:
            continue  # observaciones anteriores a 1.2.0: el EPP no consta en ningún lado y no se inventa un aspecto
        estado = _comparar(va, vd)
        salida.append(control("anfitrion", aspecto, estado, va, vd, [f"{campo}: {va} antes, {vd} después"], declaraciones))
    salida.append(_cpuset(a.cpuset_generador, d.cpuset_generador))
    return salida


def _cpuset(va, vd):
    if va is not None and vd is not None and va != vd:
        return {"id": "anfitrion", "aspecto": "cpuset", "estado": "activa", "origen": "evidenciada", "antes": va, "despues": vd, "bloquea": BLOQUEA["anfitrion"], "evidencia": [f"cpuset del generador {va} antes, {vd} después"]}
    if va is not None and vd is not None:
        return {"id": "anfitrion", "aspecto": "cpuset", "estado": "inactiva", "origen": "evidenciada", "antes": va, "despues": vd, "bloquea": BLOQUEA["anfitrion"], "evidencia": [f"cpuset del generador {va} en los dos lados"]}
    return {
        "id": "anfitrion",
        "aspecto": "cpuset",
        "estado": "no_evaluada",
        "origen": None,
        "antes": va,
        "despues": vd,
        "bloquea": [],
        "evidencia": ["cpuset del generador no registrado en algún lado: no bloquea, porque con carga abierta el trabajo del generador es igual en los dos brazos y se cancela en la diferencia pareada (04 §4.3)"],
    }


# ---------------------------------------------------------------- G4 y anfitrión desde un registro de campaña


def g4_registro(registro, declaraciones):
    ausentes_a, reinicios_a = registro.pods(registro.antes)
    ausentes_d, reinicios_d = registro.pods(registro.despues)
    salida = [control("G4", "autoescalado", "no_evaluada", None, None, ["el registro no guarda volcados de manifiestos"], declaraciones)]
    evidencia = [
        "el registro no guarda el número de réplicas; el arnés solo comprueba que estén los pods esperados",
        f"pods ausentes: {ausentes_a or 'ninguno'} antes, {ausentes_d or 'ninguno'} después; reinicios: {reinicios_a or 'ninguno'} antes, {reinicios_d or 'ninguno'} después",
    ]
    estado = "activa" if ausentes_a or ausentes_d else "no_evaluada"
    salida.append(control("G4", "replicas", estado, ausentes_a or None, ausentes_d or None, evidencia, declaraciones))
    salida.append(control("G4", "asignacion", "no_evaluada", None, None, ["el registro no guarda la asignación de pods a nodos"], declaraciones))
    return salida


def anfitrion_registro(registro, declaraciones):
    a, d = registro.anfitrion(registro.antes), registro.anfitrion(registro.despues)
    salida = []
    for aspecto in ("turbo", "gobernador", "epp"):
        va, vd = a[aspecto], d[aspecto]
        if not va or not vd:
            estado = "no_evaluada"
        elif len(va) == 1 and va == vd:
            estado = "inactiva"
        else:
            estado = "activa"
        salida.append(control("anfitrion", aspecto, estado, va, vd, [f"{aspecto} en las ventanas usadas: {va} antes, {vd} después"], declaraciones))
    salida.append(_cpuset(None, None))
    return salida


# ---------------------------------------------------------------- resumen


def resumen_guardas(controles):
    """GuardaComparacion G3 y G4: activa si algún aspecto lo está; no_evaluada si alguno queda sin evaluar."""
    salida = []
    for id_ in ("G3", "G4"):
        aspectos = [c for c in controles if c["id"] == id_]
        estados = {c["estado"] for c in aspectos}
        estado = "activa" if "activa" in estados else ("no_evaluada" if "no_evaluada" in estados else "inactiva")
        salida.append({"id": id_, "estado": estado, "evidencia": [f"{c['aspecto']}: {c['estado']}" + (f" ({c['origen']})" if c["origen"] else "") for c in aspectos]})
    return salida


def impedimentos(controles, ambito):
    """Aspectos que impiden atribuir el ámbito («efecto» o «carbono»): activos o sin evaluar."""
    return [f"{c['id']}:{c['aspecto']} ({c['estado']})" for c in controles if ambito in c["bloquea"] and c["estado"] in ("activa", "no_evaluada")]
