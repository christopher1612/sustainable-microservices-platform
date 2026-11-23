"""Prioridad: la energía y el CPU ordenan las recomendaciones emitidas, no las disparan (03).

Se ejecuta después del motor y no cambia el conjunto emitido (P7). Para cada recomendación emitida
ρ calcula el peso por exposición ``W_j(ρ)`` en cada ventana de diagnóstico (03 §3.2), su mediana e
intervalo mínimo–máximo, los grupos de empate por solape de intervalos y el orden lexicográfico
dentro de cada grupo (03 §3.3); la energía y el carbono asignados son columnas que se muestran,
no claves de orden. Localiza los *hotspots* (03 §3.4).

Si faltan métricas (menos de 3 ventanas, sin unidades funcionales o sin ``cpu.stat``), la prioridad
queda ``abstenida`` con su motivo y las recomendaciones se listan sin el criterio de peso (03 §3.7).
Las ventanas usadas se devuelven para que ``comparar`` rechace reutilizarlas como «antes» (03 §3.6).
"""

import statistics
from collections import defaultdict
from fractions import Fraction

from . import carbono as carbono_operacional
from .evaluacion import NIVEL_EVIDENCIA

if __package__ and "." in __package__:
    from ..modelo.observacion import no_registrado
else:
    from modelo.observacion import no_registrado

CONTENEDORES_PAUSA = ("POD", "pause")
J_MINIMO = 3


def priorizar(catalogo, parametros, medidas, documento, candidatos, metricas):
    """(prioridad, hotspots) en la forma de ``modelo.informe``."""
    emitidas = [c for c in candidatos if c.estado == "emitida"]
    ventanas, con_trazado = _ventanas_diagnostico(documento, metricas)
    motivos = []
    if not metricas:
        motivos.append("sin_cpu_stat")
    if len(ventanas) < J_MINIMO:
        motivos.append(f"menos_de_{J_MINIMO}_ventanas_de_diagnostico ({len(ventanas)})")
    cpu = {}
    unidades = {}
    if not motivos:
        for ventana in ventanas:
            unidades[ventana] = medidas.unidades_por_ventana(ventana)
            if not unidades[ventana]:
                motivos.append(f"sin_unidades_funcionales ({ventana})")
        cpu = _cpu_por_unidad(metricas, ventanas, unidades, documento) if not motivos else {}
    preferencia = indice_de_preferencia(catalogo, documento)
    if motivos:
        orden = _sin_peso(emitidas, catalogo, preferencia)
        prioridad = {"estado": "abstenida", "motivos": motivos, "ventanas_diagnostico": ventanas, "orden": orden}
        return prioridad, []
    extra = ["medido_con_trazado"] if con_trazado else []
    energia = _energia(documento, ventanas, extra)
    filas = [_peso(c, medidas, cpu, ventanas, energia, documento, metricas, unidades) for c in emitidas]
    orden = _ordenar(filas, catalogo, preferencia)
    prioridad = {"estado": "calculada", "motivos": extra + energia["motivos"], "ventanas_diagnostico": ventanas, "orden": orden}
    return prioridad, _hotspots(cpu, ventanas, emitidas, medidas, parametros["eps_cob"])


# ---------------------------------------------------------------- datos de entrada (03 §3.1)


def _ventanas_diagnostico(documento, metricas):
    """Ventanas de meseta con métricas; las de trazado apagado si las hay (si no, marca medido_con_trazado)."""
    con_metricas = {m.ventana for m in metricas}
    meseta = [v for v in documento.ventanas if v.tramo == "meseta" and v.id in con_metricas]
    apagado = [v.id for v in meseta if not v.trazado]
    if apagado:
        return sorted(apagado), False
    return sorted(v.id for v in meseta), bool(meseta)


def _cpu_por_unidad(metricas, ventanas, unidades, documento):
    """{(servicio, ventana): C_{s,j}} en µs·núcleo por unidad funcional, sin pausa ni telemetría (03 §3.2)."""
    clases = documento.clasificacion_servicios.clases
    suma = defaultdict(int)
    reiniciados = set()
    for registro in metricas:
        if registro.ventana not in ventanas or registro.contenedor in CONTENEDORES_PAUSA:
            continue
        if clases.get(registro.servicio) == "telemetria":
            continue
        if registro.reiniciado or no_registrado(registro, "cpu.usage_usec"):
            reiniciados.add((registro.servicio, registro.ventana))
            continue
        suma[(registro.servicio, registro.ventana)] += registro.cpu.usage_usec.fin - registro.cpu.usage_usec.inicio
    return {clave: Fraction(valor, unidades[clave[1]]) for clave, valor in suma.items() if clave not in reiniciados}


def _total(cpu, ventana):
    return sum(valor for (servicio, v), valor in cpu.items() if v == ventana)


def _energia(documento, ventanas, extra):
    """α y factor de emisión declarados; energía abstenida si α se calibró en las ventanas de diagnóstico."""
    declaraciones = documento.declaraciones
    alpha = declaraciones.alpha if declaraciones else None
    factor = declaraciones.factor_emision if declaraciones else None
    motivos = []
    if alpha is None:
        motivos.append("energia_abstenida (sin α declarado)")
    elif set(alpha.ventanas_calibracion) & set(ventanas):
        motivos.append("energia_abstenida (calibracion_en_muestra)")
        alpha = None
    if factor is None or not factor.fuente or not factor.anio:
        motivos.append("carbono_abstenido (sin factor de emisión con fuente y año)")
        factor = None
    return {"alpha": alpha, "factor": factor, "motivos": motivos}


# ---------------------------------------------------------------- peso por exposición (03 §3.2)


def servicios_afectados(candidato, medidas):
    """A(ρ) = {u, v} ∪ Alm(v); para R1-biblioteca, Cons(v) ∪ {v} ∪ Alm(v)."""
    u, v = candidato.alcance["u"], candidato.alcance["v"]
    almacenes = medidas.almacenes(v) or []
    if candidato.regla == "R1" and candidato.calificadores.get("variante") == "biblioteca":
        consumidores = medidas.consumidores(v)
        return sorted(set(consumidores) | {v} | set(almacenes)), consumidores
    return sorted({u, v} | set(almacenes)), [u]


def _peso(candidato, medidas, cpu, ventanas, energia, documento, metricas, unidades):
    afectados, consumidores = servicios_afectados(candidato, medidas)
    v = candidato.alcance["v"]
    almacenes = [s for s in afectados if s not in consumidores and s != v]
    entrantes = sum(medidas.entrantes(v)[0].values())
    llamadas = candidato.llamadas_alcance
    gamma_v = Fraction(llamadas, entrantes) if entrantes else None
    gammas_u = {}
    for x in consumidores:
        salientes = sum(1 for ll in medidas.llamadas_meseta if ll.u == x)
        propias = llamadas if x == candidato.alcance["u"] else sum(1 for ll in medidas.llamadas_meseta if ll.u == x and ll.v == v)
        gammas_u[x] = Fraction(propias, salientes) if salientes else None
    if candidato.regla == "R1" and candidato.calificadores.get("variante") == "biblioteca":
        # 03 §3.2, E19: el alcance de R1-biblioteca son todas las llamadas síncronas a v desde Cons(v) (cada
        # consumidor incorpora la biblioteca), así que la fórmula general da γ_v = Σ_x c(x → v) / entrantes(v)
        # y, para cada consumidor, γ_x = c(x → v) / salientes(x), sumados en el término del consumidor.
        hacia_v = sum(1 for ll in medidas.llamadas_meseta if ll.v == v and ll.u in consumidores)
        gamma_v = Fraction(hacia_v, entrantes) if entrantes else None
    faltan = [s for s in afectados for j in ventanas if (s, j) not in cpu]
    fila = {"candidato": candidato, "W": None, "componentes": {}, "energia": None, "carbono": None, "instrucciones": None}
    if faltan or gamma_v is None or any(g is None for g in gammas_u.values()):
        fila["componentes"] = {"peso_no_calculable": sorted(set(faltan)) or ["llamadas"]}
        return fila
    pesos, energias = [], []
    for j in ventanas:
        total = _total(cpu, j)
        numerador = sum(gammas_u[x] * cpu[(x, j)] for x in consumidores)
        numerador += gamma_v * (cpu[(v, j)] + sum(cpu[(a, j)] for a in almacenes))
        pesos.append(numerador / total)
        if energia["alpha"] is not None:
            energias.append(Fraction(str(energia["alpha"].w_por_nucleo)) * numerador / 10**6)
    fila["W"] = pesos
    fila["componentes"] = {
        "C_u": {x: _mediana_ms([cpu[(x, j)] for j in ventanas]) for x in consumidores},
        "C_v": _mediana_ms([cpu[(v, j)] for j in ventanas]),
        "C_Alm_v": _mediana_ms([sum(cpu[(a, j)] for a in almacenes) for j in ventanas]),
        "gamma_u": {x: str(g) for x, g in gammas_u.items()},
        "gamma_v": str(gamma_v),
        "unidad": "ms·núcleo por unidad funcional (modelado: asignación proporcional a las llamadas)",
    }
    if energias:
        fila["energia"] = float(statistics.median(energias))
        fila["componentes"]["clases"] = {
            "energia_j_uf": "modelada (α · CPU asignado; no es evidencia energética independiente del CPU)",
            "carbono_ug_uf": "modelada (energía asignada · factor declarado)",
        }
        if energia["factor"] is not None:
            fila["carbono"] = carbono_operacional.ug_por_uf(fila["energia"], energia["factor"].valor_g_kwh)
            fila["componentes"]["carbono_por_factor_ug_uf"] = carbono_operacional.sensibilidad(fila["energia"])
    fila["instrucciones"] = _instrucciones(candidato, afectados, consumidores, almacenes, gammas_u, gamma_v, metricas, ventanas, unidades, documento)
    return fila


def _mediana_ms(valores):
    return round(float(statistics.median(valores)) / 1000, 4)


def _instrucciones(candidato, afectados, consumidores, almacenes, gammas_u, gamma_v, metricas, ventanas, unidades, documento):
    """Instrucciones asignadas por unidad funcional (mediana), si todos los servicios de A(ρ) tienen contadores."""
    suma = defaultdict(int)
    for registro in metricas:
        if registro.ventana in ventanas and registro.contenedor not in CONTENEDORES_PAUSA and registro.perf is not None and not no_registrado(registro, "perf.instrucciones"):
            suma[(registro.servicio, registro.ventana)] += registro.perf.instrucciones.fin - registro.perf.instrucciones.inicio
    if any((s, j) not in suma for s in afectados for j in ventanas):
        return None
    v = candidato.alcance["v"]
    valores = []
    for j in ventanas:
        asignadas = sum(gammas_u[x] * suma[(x, j)] for x in consumidores)
        asignadas += gamma_v * (suma[(v, j)] + sum(suma[(a, j)] for a in almacenes))
        valores.append(asignadas / unidades[j])
    return float(statistics.median(valores))


# ---------------------------------------------------------------- orden, empates y desempate (03 §3.3)


def indice_de_preferencia(catalogo, documento):
    """{regla: posición}: la preferencia declarada en la observación (05 §5.3) o, si no hay, la del catálogo (02 §2.7)."""
    declaraciones = documento.declaraciones
    if declaraciones is not None and declaraciones.preferencia is not None:
        return {regla: posicion for posicion, regla in enumerate(declaraciones.preferencia.orden)}
    indice = {}
    for posicion, grupo in enumerate(catalogo.documento.preferencia.grupos):
        for regla in grupo:
            indice[regla] = posicion
    return indice


def _clave_desempate(candidato, catalogo, preferencia):
    margen = candidato.margen_relativo
    margen = float("inf") if margen == float("inf") else (float(margen) if margen is not None else 0.0)
    return (
        preferencia.get(candidato.regla, len(preferencia)),
        NIVEL_EVIDENCIA[catalogo.regla(candidato.regla).evidencia.nivel],
        -margen,
        candidato.id,
    )


CRITERIOS = ("preferencia", "nivel_de_evidencia", "margen_relativo", "orden_alfabetico")


def _criterio(clave, siguiente):
    if siguiente is None:
        return None
    for nombre, a, b in zip(CRITERIOS, clave, siguiente):
        if a != b:
            return nombre
    return None


def _ordenar(filas, catalogo, preferencia):
    con_peso = sorted((f for f in filas if f["W"] is not None), key=lambda f: -statistics.median(f["W"]))
    grupos = []
    for fila in con_peso:
        bajo, alto = min(fila["W"]), max(fila["W"])
        if grupos and grupos[-1]["min"] <= alto:
            grupos[-1]["filas"].append(fila)
            grupos[-1]["min"] = min(grupos[-1]["min"], bajo)
        else:
            grupos.append({"min": bajo, "filas": [fila]})
    sin_peso = [f for f in filas if f["W"] is None]
    if sin_peso:
        grupos.append({"min": None, "filas": sin_peso})
    orden, rango = [], 0
    for numero, grupo in enumerate(grupos, start=1):
        filas_grupo = grupo["filas"]
        if len(filas_grupo) > 1:
            filas_grupo = sorted(filas_grupo, key=lambda f: _clave_desempate(f["candidato"], catalogo, preferencia))
        claves = [_clave_desempate(f["candidato"], catalogo, preferencia) for f in filas_grupo]
        for i, fila in enumerate(filas_grupo):
            rango += 1
            orden.append(_fila(fila, rango, numero, _criterio(claves[i], claves[i + 1] if i + 1 < len(claves) else None) if len(filas_grupo) > 1 else None))
    return orden


def _fila(fila, rango, grupo, criterio):
    W = fila["W"]
    return {
        "resultado_id": fila["candidato"].id,
        "rango": rango,
        "grupo_empate": grupo,
        "W": None if W is None else {"mediana": round(float(statistics.median(W)), 6), "min": round(float(min(W)), 6), "max": round(float(max(W)), 6)},
        "componentes": fila["componentes"],
        "energia_j_uf": None if fila["energia"] is None else round(fila["energia"], 6),
        "carbono_ug_uf": None if fila["carbono"] is None else round(fila["carbono"], 6),
        "instrucciones_uf": None if fila["instrucciones"] is None else round(fila["instrucciones"], 1),
        "criterio_desempate": criterio,
    }


def _sin_peso(emitidas, catalogo, preferencia):
    ordenadas = sorted(emitidas, key=lambda c: _clave_desempate(c, catalogo, preferencia))
    claves = [_clave_desempate(c, catalogo, preferencia) for c in ordenadas]
    salida = []
    for i, candidato in enumerate(ordenadas):
        fila = {"candidato": candidato, "W": None, "componentes": {}, "energia": None, "carbono": None, "instrucciones": None}
        salida.append(_fila(fila, i + 1, 1, _criterio(claves[i], claves[i + 1] if i + 1 < len(claves) else None)))
    return salida


# ---------------------------------------------------------------- hotspots (03 §3.4)


def _hotspots(cpu, ventanas, emitidas, medidas, eps_cob):
    servicios = sorted({s for s, _ in cpu})
    cuotas = defaultdict(list)
    en_H_j = defaultdict(int)
    for j in ventanas:
        total = _total(cpu, j)
        presentes = sorted(((cpu.get((s, j), Fraction(0)), s) for s in servicios), key=lambda par: (-par[0], par[1]))
        acumulado = Fraction(0)
        for valor, servicio in presentes:
            cuota = valor / total if total else Fraction(0)
            cuotas[servicio].append(cuota)
            if total and acumulado < Fraction(1, 2):
                en_H_j[servicio] += 1
            acumulado += cuota
    salida = []
    for servicio in servicios:
        tocan = [c.id for c in emitidas if servicio in servicios_afectados(c, medidas)[0]]
        if tocan:
            etiqueta = "tocado"
        elif servicio not in medidas.admision.emisores or medidas.cobertura_verificada(servicio, eps_cob).faltan and medidas.entrantes(servicio)[0]:
            etiqueta = "cobertura_incompleta"
        else:
            etiqueta = "sin_causa_comunicacional"
        valores = cuotas[servicio]
        salida.append(
            {
                "servicio": servicio,
                "cuota": {"mediana": round(float(statistics.median(valores)), 6), "min": round(float(min(valores)), 6), "max": round(float(max(valores)), 6)},
                "en_H": en_H_j[servicio] * 2 > len(ventanas),
                "recomendaciones": tocan,
                "etiqueta": etiqueta,
            }
        )
    return sorted(salida, key=lambda h: (-h["cuota"]["mediana"], h["servicio"]))
