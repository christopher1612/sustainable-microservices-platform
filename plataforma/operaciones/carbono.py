"""Carbono operacional por unidad funcional (04 §4.3, métrica ``CO2O``, y §4.4).

``O / R = E · I / (3,6·10⁶ · U)`` en gCO₂e por unidad funcional (se informa en µgCO₂e), con
``E = E_pkg + E_dram`` de RAPL por ventana (clase **medida**: un contador del procesador, del
anfitrión entero) e ``I`` el factor de emisión declarado con su fuente y su año. El carbono es
**modelado** (un factor por una energía medida); la energía asignada a un servicio (``α · CPU``, 03 §3.2)
también es modelada y no es evidencia energética independiente del CPU (04 §4.5).

SCI v1.1 con ``R`` = unidad funcional (pedido completado): ``SCI = (O + M) / R``. La frontera es la de
04 §4.4 («SCI_proc»): paquete y DRAM, con el generador confinado y el resto del anfitrión que entra en
el paquete; sin la red, el almacenamiento ni la tarjeta gráfica. ``O`` es una cota inferior del carbono
operacional del anfitrión y el resultado **no es un puntaje SCI conforme**. El término incorporado ``M``
se informa aparte y solo si la observación lo declara (``carbono_incorporado``, observación 1.3.0, enmienda
E15): ``M/R = TE · t / VU · RS / U`` por ventana (huella del equipo, duración de la ventana sobre la vida
útil, fracción reservada, unidades). Con ``M``, ``sci_ug_uf`` es ``(O + M)/R`` y ``operacional_ug_uf`` es el
SCI sin ``M``; el texto da los dos. Sin la declaración, ``M`` queda ausente con su motivo y el SCI se
informa solo con ``O``, dicho así (04 §4.4).

La sensibilidad al factor usa los valores que 04 §4.4 enumera (no son parámetros del catálogo ni se
ajustan): el factor medio, los dos márgenes combinados que el informe del CENACE da en su p. 9, el
margen de operación y el factor de ciclo de vida de Our World in Data.
"""

import statistics

if __package__ and "." in __package__:
    from ..modelo.observacion import no_registrado
else:
    from modelo.observacion import no_registrado

J_POR_KWH = 3.6e6
SEGUNDOS_POR_ANIO = 365.25 * 86400
DOMINIOS = ("package", "dram")
FRONTERA = (
    "SCI_proc (04 §4.4): energía del paquete y de la DRAM por RAPL, con el generador confinado y el resto del "
    "anfitrión que entra en el paquete; sin red, almacenamiento ni tarjeta gráfica. O es una cota inferior del "
    "carbono operacional del anfitrión; no es un puntaje SCI conforme."
)
FACTORES_SENSIBILIDAD = (
    {
        "tipo": "medio",
        "valor_g_kwh": 161.6,
        "fuente": "CENACE, factor de emisión del S.N.I. del Ecuador, informe 2024, factor medio de Ecuador continental, p. 10",
        "anio": 2024,
    },
    {
        "tipo": "margen_combinado",
        "valor_g_kwh": 335.3,
        "fuente": "CENACE, informe 2024, margen combinado «otros proyectos», p. 9: el que el informe indica para ahorros por eficiencia",
        "anio": 2024,
    },
    {
        "tipo": "margen_combinado",
        "valor_g_kwh": 492.2,
        "fuente": "CENACE, informe 2024, el otro margen combinado de la p. 9",
        "anio": 2024,
    },
    {
        "tipo": "margen_operacion",
        "valor_g_kwh": 649.2,
        "fuente": "CENACE, informe 2024, margen de operación (cota superior de corto plazo)",
        "anio": 2024,
    },
    {
        "tipo": "ciclo_de_vida",
        "valor_g_kwh": 203.6,
        "fuente": "Our World in Data con datos de Ember, ciclo de vida, 2024",
        "anio": 2024,
    },
)
INCORPORADO_AUSENTE = "carbono_incorporado_no_declarado (la observación no tiene una declaración de M; 04 §4.4)"


def ug_por_uf(energia_j_uf, factor_g_kwh):
    """µgCO₂e por unidad funcional de una energía por unidad funcional (J) y un factor (gCO₂e/kWh)."""
    if energia_j_uf is None or factor_g_kwh is None:
        return None
    return energia_j_uf * factor_g_kwh / J_POR_KWH * 1e6


def sensibilidad(energia_j_uf):
    """[{tipo, valor_g_kwh, fuente, anio, operacional_ug_uf}] con los factores de 04 §4.4."""
    return [{**f, "operacional_ug_uf": _redondeo(ug_por_uf(energia_j_uf, f["valor_g_kwh"]))} for f in FACTORES_SENSIBILIDAD]


def factor_declarado(documento):
    """El factor de emisión declarado con fuente y año, como dict; None si falta (carbono abstenido)."""
    declaraciones = documento.declaraciones
    factor = declaraciones.factor_emision if declaraciones else None
    if factor is None or not factor.fuente or not factor.anio:
        return None
    return {"valor_g_kwh": factor.valor_g_kwh, "tipo": factor.tipo, "fuente": factor.fuente, "anio": factor.anio, "url": factor.url}


def incorporado_declarado(documento):
    """La declaración ``carbono_incorporado`` como dict, o None si no consta (``M`` ausente)."""
    declaraciones = documento.declaraciones
    m = getattr(declaraciones, "carbono_incorporado", None) if declaraciones else None
    if m is None:
        return None
    return {"te_kgco2e": m.te_kgco2e, "vida_util_anios": m.vida_util_anios, "fraccion_reservada": m.fraccion_reservada, "fuente": m.fuente}


def incorporado_ug_por_uf(declaracion, segundos, unidades):
    """µgCO₂e de ``M`` por unidad funcional en una ventana de ``segundos`` con ``unidades`` (SCI v1.1: TE · TiR/EL · RS / R)."""
    gramos = declaracion["te_kgco2e"] * 1000 * segundos / (declaracion["vida_util_anios"] * SEGUNDOS_POR_ANIO) * declaracion["fraccion_reservada"]
    return gramos / unidades * 1e6


def energia_de_ventana(registros, ventana):
    """(julios, dominios) de RAPL en una ventana: paquete y, si está, DRAM; (None, motivo) si no se puede.

    Corrección de desborde: ``fin − inicio + desbordes · max_energy_range``. Con ``bordes: diferencia`` (el
    registro del arnés) la fuente ya restó y la diferencia se toma tal cual. Nunca se suma ``core``.
    """
    por_dominio = {}
    for registro in registros:
        if registro.ventana != ventana or registro.dominio not in DOMINIOS:
            continue
        valor = _julios(registro)
        if valor is None:
            return None, f"energia_no_registrada ({registro.dominio}, {ventana})"
        por_dominio[registro.dominio] = por_dominio.get(registro.dominio, 0.0) + valor
    if "package" not in por_dominio:
        return None, f"sin_rapl_package ({ventana})"
    return sum(por_dominio.values()), sorted(por_dominio)


def _julios(registro):
    if no_registrado(registro, "energia_uj_fin"):
        return None
    lectura = getattr(registro, "lectura", None)
    if lectura is not None and lectura.bordes == "diferencia":
        return (registro.energia_uj_fin - registro.energia_uj_inicio) / 1e6
    if no_registrado(registro, "energia_uj_inicio"):
        return None
    delta = registro.energia_uj_fin - registro.energia_uj_inicio
    if not no_registrado(registro, "desbordes") and not no_registrado(registro, "max_energy_range_uj"):
        delta += registro.desbordes * registro.max_energy_range_uj
    elif delta < 0:
        return None
    if delta < 0:
        return None
    return delta / 1e6


def resumen(documento, registros_energia, ventanas, unidades):
    """Bloque ``carbono`` del informe 1.1.0 sobre las ventanas de diagnóstico, o None si no hay RAPL.

    unidades: {ventana: U}. Se informan juntas la energía por unidad funcional, la potencia y la
    productividad (04 §4.2: sin la potencia y la productividad al lado, la energía por unidad induce a error).
    """
    if not registros_energia or not ventanas:
        return None
    filas, motivos, dominios = [], [], set()
    bordes = {v.id: v for v in documento.ventanas}
    for ventana in ventanas:
        julios, detalle = energia_de_ventana(registros_energia, ventana)
        if julios is None:
            motivos.append(detalle)
            continue
        dominios.update(detalle)
        u = unidades.get(ventana)
        if not u:
            motivos.append(f"sin_unidades_funcionales ({ventana})")
            continue
        segundos = (bordes[ventana].fin_us - bordes[ventana].inicio_us) / 1e6
        filas.append({"ventana": ventana, "e_uf": julios / u, "p": julios / segundos, "x": u / segundos, "segundos": segundos, "u": u})
    if not filas:
        return None if all(m.startswith("sin_rapl_package") for m in motivos) else _vacio(ventanas, motivos)
    factor = factor_declarado(documento)
    e_uf = [f["e_uf"] for f in filas]
    if "dram" not in dominios:
        motivos.append("sin_dram (E = E_pkg: cota inferior también respecto de la DRAM)")
    if factor is None:
        motivos.append("carbono_abstenido (sin factor de emisión con fuente y año)")
    incorporado = incorporado_declarado(documento)
    operacional = None if factor is None else _intervalo([ug_por_uf(e, factor["valor_g_kwh"]) for e in e_uf])
    m_uf = sci = None
    if incorporado is None:
        motivos.append(INCORPORADO_AUSENTE)
        sci = operacional
    else:
        por_ventana = [incorporado_ug_por_uf(incorporado, f["segundos"], f["u"]) for f in filas]
        m_uf = _redondeo(statistics.median(por_ventana))
        motivos.append(
            f"carbono_incorporado_declarado (M/R = {m_uf} µgCO2e/UF, mediana de las ventanas: {incorporado['te_kgco2e']} kgCO2e, "
            f"{incorporado['vida_util_anios']} años, fracción {incorporado['fraccion_reservada']}; {incorporado['fuente']}; "
            "se informa aparte de O y el SCI sin M es O/R)"
        )
        if factor is not None:
            sci = _intervalo([ug_por_uf(f["e_uf"], factor["valor_g_kwh"]) + m for f, m in zip(filas, por_ventana)])
    return {
        "ventanas": [f["ventana"] for f in filas],
        "dominios": sorted(dominios),
        "clase_energia": "medida",
        "energia_j_uf": _intervalo(e_uf),
        "potencia_w": _intervalo([f["p"] for f in filas]),
        "productividad_uf_s": _intervalo([f["x"] for f in filas]),
        "factor": factor,
        "clase_carbono": "modelada",
        "operacional_ug_uf": operacional,
        "incorporado_ug_uf": m_uf,
        "sci_ug_uf": sci,
        "sensibilidad_factor": sensibilidad(statistics.median(e_uf)),
        "frontera": FRONTERA,
        "motivos": motivos,
    }


def _vacio(ventanas, motivos):
    return {
        "ventanas": [],
        "dominios": [],
        "clase_energia": "medida",
        "energia_j_uf": None,
        "potencia_w": None,
        "productividad_uf_s": None,
        "factor": None,
        "clase_carbono": "modelada",
        "operacional_ug_uf": None,
        "incorporado_ug_uf": None,
        "sci_ug_uf": None,
        "sensibilidad_factor": [],
        "frontera": FRONTERA,
        "motivos": motivos + [INCORPORADO_AUSENTE],
    }


def _intervalo(valores):
    return {"mediana": _redondeo(statistics.median(valores)), "min": _redondeo(min(valores)), "max": _redondeo(max(valores))}


def _redondeo(valor):
    return None if valor is None else round(float(valor), 6)
