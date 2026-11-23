"""Diagnóstico de una observación 1.0.0: del span al informe ``plataforma/informe`` 1.0.0 (05 §5.4).

``diagnosticar(leida, catalogo, sustituciones)`` admite los datos, calcula las magnitudes, evalúa
R1–R5 con sus requisitos, guardas y relaciones, añade la prioridad (03) y las líneas base
(``k/n`` y regla ingenua, 01 §1.7) y devuelve el ``Informe`` validado por ``plataforma.modelo``.
Una observación no evaluable (fuente truncada, 01 §1.2.1) produce un informe con
``evaluable: false`` y sin resultados.
"""

from collections import Counter

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo import archivos
    from ..modelo.informe import Informe
    from ..modelo.observacion import evaluabilidad
    from ..modelo.procedencia import VERSION, commit_actual
    from ..modelo.tipos import a_json, desde_json
else:
    from catalogo import cargar_catalogo
    from modelo import archivos
    from modelo.informe import Informe
    from modelo.observacion import evaluabilidad
    from modelo.procedencia import VERSION, commit_actual
    from modelo.tipos import a_json, desde_json

from . import carbono as carbono_operacional
from .aritmetica import exacto
from .evaluacion import Evaluador
from .magnitudes import Medidas, presentacion
from .prioridad import indice_de_preferencia, priorizar
from .trazas import admitir

def diagnosticar(leida, catalogo=None, sustituciones=None, commit="actual", base=None):
    """Informe 1.0.0 de una observación leída (``modelo.leer_observacion``).

    sustituciones: parámetros efectivos distintos de los inscritos (quedan marcados como desviados).
    commit: «actual» lee el del repositorio; None lo deja sin registrar (instantáneas reproducibles).
    base: directorio de la observación, para leer las muestras de cuerpos de R4.
    """
    catalogo = catalogo or cargar_catalogo()
    parametros = catalogo.parametros_efectivos(sustituciones)
    documento = leida.documento
    entradas = {
        "observacion_sha256": leida.sha256 or archivos.sha256_de_bytes(archivos.texto_json(a_json(documento)).encode("utf-8")),
        "catalogo": a_json(catalogo.huella()),
        "plataforma": {"version": VERSION, "commit": commit_actual() if commit == "actual" else commit},
        "parametros": {k: a_json(v) for k, v in parametros.para_informe().items()},
        "enmiendas_aplicadas": catalogo.enmiendas_aplicadas(),
    }
    estado = evaluabilidad(leida)
    advertencias = list(leida.avisos)
    if parametros.desviados():
        advertencias.append(f"parámetros desviados del valor inscrito: {', '.join(parametros.desviados())}")
    if not estado.valor:
        datos = {
            "esquema": "plataforma/informe",
            "version": "1.0.0",
            "entradas": entradas,
            "evaluable": {"valor": False, "motivos": list(estado.motivos)},
            "guardas": [a_json(catalogo.guarda_g1a())],
            "advertencias": advertencias,
        }
        return desde_json(Informe, datos)
    admision = admitir(leida)
    advertencias += admision.advertencias
    medidas = Medidas(documento, admision, presentacion(catalogo), leida.metricas)
    evaluador = Evaluador(catalogo, parametros, medidas, documento, admision, base)
    candidatos = _evaluar(evaluador, documento, parametros, advertencias)
    _alternativas(candidatos, indice_de_preferencia(catalogo, documento))
    prioridad, hotspots = priorizar(catalogo, parametros, medidas, documento, candidatos, leida.metricas)
    carbono = _carbono(documento, leida.energia, prioridad, medidas)
    datos = {
        "esquema": "plataforma/informe",
        "version": "1.0.0",
        "entradas": entradas,
        "evaluable": {"valor": True, "motivos": []},
        "calidad": _calidad(leida, admision, medidas),
        "operaciones": _operaciones(medidas),
        "aristas": _aristas(medidas, parametros),
        "linea_base": _linea_base(medidas, parametros),
        "guardas": [a_json(catalogo.guarda_g1a()), *evaluador.guardas.resumen()],
        "resultados": [c.para_informe() for c in candidatos],
        "prioridad": prioridad,
        "hotspots": hotspots,
        "advertencias": advertencias + _sin_candidatos(candidatos, admision, medidas),
    }
    if carbono is not None:
        # Informe 1.1.0 solo cuando lleva el bloque de carbono; sin energía sigue siendo 1.0.0.
        datos["version"] = "1.1.0"
        datos["carbono"] = carbono
    informe = desde_json(Informe, datos)
    informe.validar("")
    return informe


def _carbono(documento, energia, prioridad, medidas):
    """Energía medida del paquete y carbono operacional por unidad funcional en las ventanas de diagnóstico (04 §4.4)."""
    ventanas = prioridad["ventanas_diagnostico"]
    if not energia or not ventanas:
        return None
    unidades = {v: medidas.unidades_por_ventana(v) for v in ventanas}
    return carbono_operacional.resumen(documento, energia, ventanas, unidades)


def _evaluar(evaluador, documento, parametros, advertencias):
    """Todos los candidatos de R1–R5, en orden de regla y alcance."""
    muestreo = documento.trazado.muestreo if documento.trazado else None
    abstencion_comun = None
    if muestreo is None:
        abstencion_comun = "muestreo_no_declarado"
    elif muestreo.politica not in ("completo", "cabecera_uniforme"):
        abstencion_comun = "muestreo_no_admisible"
    r3, satisfechos = evaluador.r3()
    candidatos = [*evaluador.r1(), *evaluador.r2(), *r3, *evaluador.r4(), *evaluador.r5(satisfechos)]
    if abstencion_comun is not None:
        advertencias.append(f"{abstencion_comun}: todo predicado por operación se abstiene (01 §1.2.2)")
        for candidato in candidatos:
            if candidato.regla in ("R1", "R2"):
                _abstener(candidato, abstencion_comun)
    return candidatos


def _alternativas(candidatos, preferencia):
    """R1 y R2 sobre la misma arista son alternativas (02 §2.7): cada una nombra las otras, por preferencia."""
    por_arista = {}
    for candidato in candidatos:
        if candidato.regla in ("R1", "R2"):
            por_arista.setdefault((candidato.alcance["u"], candidato.alcance["v"]), []).append(candidato)
    for grupo in por_arista.values():
        orden = sorted(grupo, key=lambda c: (preferencia.get(c.regla, len(preferencia)), c.id))
        for candidato in grupo:
            otras = [c.id for c in orden if c.regla != candidato.regla]
            if otras:
                candidato.calificadores = {**candidato.calificadores, "alternativas": otras}


def _abstener(candidato, motivo):
    candidato.estado = "abstenida"
    candidato.requisitos_faltantes = [motivo, *[r for r in candidato.requisitos_faltantes if r != motivo]]
    candidato.guarda = None
    candidato.postcondicion = None


def _calidad(leida, admision, medidas):
    trazas = admision.trazas.values()
    leidas = len({s.traza for s in leida.spans})
    descartes = Counter()
    for fuente in leida.documento.fuentes:
        descartes.update(fuente.descartes)
    descartes.update(admision.descartes)
    con_raiz = [t for t in trazas if t.estado in ("funcional", "propia")]
    orf = []
    for (u, v), n in sorted(medidas.huerfanas_por_arista.items()):
        if n:
            orf.append({"u": u, "v": v, "valor": exacto(medidas.orf(u, v))})
    return {
        "trazas": {
            "leidas": leidas,
            "admitidas": len(admision.trazas),
            "ambiguas": sum(1 for t in trazas if t.estado == "ambigua"),
            "huerfanas": sum(1 for t in trazas if t.estado == "huerfana"),
            "incompletas": sum(1 for t in con_raiz if not t.completa),
            "no_nominales": sum(1 for t in con_raiz if not t.nominal),
        },
        "spans_leidos": admision.spans_leidos,
        "raices_extra_hoja": sum(t.raices_extra_hoja for t in trazas),
        "descartes": dict(sorted(descartes.items())),
        "inc_W": exacto(medidas.inc_W_max()),
        "orf": orf,
        "resolucion_us": {s: valor for s, (valor, _) in admision.resolucion.items()},
    }


def _operaciones(medidas):
    return [
        {"id": op.id, "N_o": op.N, "inc_o": exacto(op.inc), "w": exacto(medidas.peso(op.id)), "nu": exacto(medidas.frecuencia(op.id))}
        for op in medidas.operaciones.values()
    ]


def _aristas(medidas, parametros):
    filas, _ = medidas.linea_base(parametros["k"])
    kn = {(u, v): (k, sup) for magnitud, u, v, _, k, sup in filas if magnitud == "llamadas"}
    salida = []
    for (u, v), n in sorted(medidas.conteo_aristas.items()):
        ex = medidas.exclusividad(u, v, parametros["eps_cob"])
        k, superados = kn[(u, v)]
        salida.append(
            {
                "u": u,
                "v": v,
                "llamadas": n,
                "cob_v": exacto(medidas.cobertura(v)),
                "ex": exacto(ex.valor) if not ex.faltan else None,
                "consumidores_v": medidas.consumidores(v),
                "k_estrella": exacto(k),
                "k_superados": [exacto(x) for x in superados],
            }
        )
    return salida


def _linea_base(medidas, parametros):
    filas, elegidas = medidas.linea_base(parametros["k"])
    return {
        "k_n": [
            {"u": u, "v": v, "magnitud": magnitud, "p": exacto(p), "k_superados": [exacto(x) for x in sup]}
            for magnitud, u, v, p, _, sup in filas
        ],
        "ingenua": {"elige": [{"u": u, "v": v} for u, v in elegidas], "eleccion_unica": len(elegidas) == 1},
    }


def _sin_candidatos(candidatos, admision, medidas):
    """Una observación evaluable sin candidatos lo declara con los conteos que lo prueban (P9)."""
    if candidatos:
        return []
    return [
        "sin candidatos: "
        f"{admision.spans_leidos} spans leídos, {len(admision.trazas)} trazas admitidas, "
        f"{len(admision.llamadas)} llamadas ({len(medidas.llamadas_meseta)} en meseta); "
        f"descartes {dict(sorted(admision.descartes.items()))}"
    ]


def con_sensibilidad(informe, resultado):
    """El informe 1.2.0 con la rejilla de sensibilidad del catálogo (``sensibilidad.recorrer``) de la misma observación."""
    datos = a_json(informe)
    datos["version"] = "1.2.0"
    datos["sensibilidad"] = resultado
    informe = desde_json(Informe, datos)
    informe.validar("")
    return informe
