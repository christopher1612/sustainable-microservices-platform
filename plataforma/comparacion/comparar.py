"""``comparar``: antes y después de una refactorización, en lazo cerrado (02 §2.0, §2.8; 03 §3.6; 04 §4.5).

Entradas: la observación de antes (con su informe, o se diagnostica), la observación de después y,
opcionalmente, un registro de campaña con bloques pareados del que sale el efecto. Salida: el documento
``plataforma/comparacion`` 1.1.0 validado por ``plataforma.modelo``.

1. **Comparabilidad**: mismo sistema, mismo archivo de declaraciones (huella), mismo catálogo (huella) y
   mismos parámetros efectivos, misma unidad funcional y misma carga declarada, ventanas de antes y de
   después disjuntas, y ventanas del efecto disjuntas de las usadas para priorizar (03 §3.6). Si algo falla, ``comparable`` es falso con cada
   motivo y su categoría, y la línea de comandos sale con 2 (05 §5.5, E4).
2. **Postcondición estructural** de cada recomendación tratada sobre la observación de después y **lazo
   cerrado**: rediagnóstico de la observación de después con el mismo catálogo y los mismos parámetros.
3. **Efecto** por unidad funcional con su balance por servicio y su carbono (``efecto``); para R3, el
   efecto en reposo (02 §2.3, enmienda E17), con el CPU por unidad funcional como compromiso; para R1,
   además, el ahorro estático en reposo del despliegue retirado (04 §4.6, enmienda E19), que no decide.
4. **Guardas** G3, G4 y control del anfitrión (``controles``).
5. **Veredicto** por recomendación: transformación verificada o no; efecto corroborado, no detectado,
   contrario, no atribuible (con lo que lo impide), descriptivo (una sola pareja) o sin datos.
"""

from dataclasses import dataclass

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo import archivos
    from ..modelo.comparacion import Comparacion
    from ..modelo.observacion import evaluabilidad
    from ..modelo.procedencia import VERSION, commit_actual
    from ..modelo.tipos import ErrorDeValidacion, a_json, desde_json
    from ..motor.balance import DEFAULT_TOLERANCE
    from ..operaciones import carbono as carbono_operacional
    from ..operaciones.diagnostico import diagnosticar
    from ..operaciones.magnitudes import Medidas, presentacion
    from ..operaciones.trazas import admitir
else:
    from catalogo import cargar_catalogo
    from modelo import archivos
    from modelo.comparacion import Comparacion
    from modelo.observacion import evaluabilidad
    from modelo.procedencia import VERSION, commit_actual
    from modelo.tipos import ErrorDeValidacion, a_json, desde_json
    from motor.balance import DEFAULT_TOLERANCE
    from operaciones import carbono as carbono_operacional
    from operaciones.diagnostico import diagnosticar
    from operaciones.magnitudes import Medidas, presentacion
    from operaciones.trazas import admitir

from . import controles as guardas
from . import efecto as efectos
from . import postcondiciones
from .registro import UNIDAD_FUNCIONAL as UF_REGISTRO

METRICA_PRINCIPAL = "cpu_namespace"
ESTIMADORES = ("razon_logaritmica", "diferencia")


@dataclass
class LadoPreparado:
    leida: object
    sha256: str
    informe: object
    informe_sha256: str
    admision: object = None
    medidas: object = None


def _sha_documento(documento):
    return archivos.sha256_de_bytes(archivos.texto_json(a_json(documento)).encode("utf-8"))


def _sha_leida(leida):
    """La huella del archivo; en memoria, la del documento y sus spans (dos lados con el mismo documento no son la misma observación)."""
    if leida.sha256:
        return leida.sha256
    texto = archivos.texto_json(a_json(leida.documento)) + archivos.texto_json([a_json(s) for s in leida.spans])
    return archivos.sha256_de_bytes(texto.encode("utf-8"))


def _preparar(leida, catalogo, sustituciones, base, informe=None, informe_sha=None):
    sha = _sha_leida(leida)
    if informe is None:
        informe = diagnosticar(leida, catalogo, sustituciones, commit=None, base=base)
        informe_sha = _sha_documento(informe)
    elif informe.entradas.observacion_sha256 != (leida.sha256 or _sha_documento(leida.documento)):
        raise ErrorDeValidacion(
            f"el informe de antes es de la observación {informe.entradas.observacion_sha256[:12]}, no de {sha[:12]}",
            "--informe-antes",
            categoria="identidad",
        )
    lado = LadoPreparado(leida=leida, sha256=sha, informe=informe, informe_sha256=informe_sha or _sha_documento(informe))
    if evaluabilidad(leida).valor:
        lado.admision = admitir(leida)
        lado.medidas = Medidas(leida.documento, lado.admision, presentacion(catalogo), leida.metricas)
    return lado


# ---------------------------------------------------------------- comparabilidad


def _uf(doc):
    uf = doc.unidad_funcional
    return {"nombre": uf.nombre, "operacion": a_json(uf.operacion), "criterio_exito": uf.criterio_exito}


def _carga(doc):
    c = doc.carga
    return {
        "generador": c.generador,
        "modelo": c.modelo,
        "tasa": c.tasa,
        "usuarios": c.usuarios,
        "cardinalidad_claves": dict(c.cardinalidad_claves),
        "nivel_carga": doc.protocolo.nivel_carga,
    }


def _solapadas(intervalos_a, intervalos_b):
    return sorted({(a, b) for a, a0, a1 in intervalos_a for b, b0, b1 in intervalos_b if a0 < b1 and b0 < a1})


def _intervalos(doc, ids=None):
    return [(v.id, v.inicio_us, v.fin_us) for v in doc.ventanas if ids is None or v.id in ids]


def _declaraciones_distintas(da, dd, advertencias):
    """Mismas declaraciones del sistema en los dos lados (05 §5.2, ``archivo_declaraciones``; enmienda E18).

    Regla conservadora: la misma huella del archivo en los dos lados, o la entrada se rechaza. No se admite
    una diferencia «declarada inocua»: casi todo el archivo (clasificación, plantillas, unidad funcional,
    tamaños, forma de la huella, declaraciones de 05 §5.3) interviene en el diagnóstico o en las
    postcondiciones, y la recolección es fuera de línea, así que basta recolectar los dos lados con el mismo
    archivo. Si solo un lado lo registra, tampoco se puede afirmar que sean las mismas y se rechaza. Si
    ninguno lo registra (observaciones 1.0.0 y 1.1.0), no hay con qué comprobarlo y se advierte.
    """
    a, d = da.archivo_declaraciones, dd.archivo_declaraciones
    if a is None and d is None:
        advertencias.append("ninguna observación registra su archivo de declaraciones (archivo_declaraciones, 1.2.0): no se comprueba que sean las mismas")
        return []
    if a is None or d is None:
        falta, consta = ("antes", d) if a is None else ("después", a)
        return [f"declaraciones_sin_huella (la observación de {falta} no registra su archivo de declaraciones; la otra usa {consta.archivo} {consta.sha256[:12]})"]
    if a.sha256 != d.sha256:
        return [f"declaraciones_distintas ({a.archivo} {a.sha256[:12]} {a.version} frente a {d.archivo} {d.sha256[:12]} {d.version})"]
    return []


def comparabilidad(antes, despues, catalogo, parametros, registro, advertencias):
    """Motivos por los que las dos observaciones no son comparables (lista vacía si lo son)."""
    motivos = []
    da, dd = antes.leida.documento, despues.leida.documento
    if antes.sha256 == despues.sha256:
        motivos.append("misma_observacion (antes y después tienen la misma huella)")
    for lado, nombre in ((antes, "antes"), (despues, "después")):
        estado = evaluabilidad(lado.leida)
        if not estado.valor:
            motivos.append(f"no_evaluable ({nombre}: {', '.join(estado.motivos)})")
    if da.sistema.nombre != dd.sistema.nombre:
        motivos.append(f"sistema_distinto ({da.sistema.nombre} frente a {dd.sistema.nombre})")
    motivos += _declaraciones_distintas(da, dd, advertencias)
    huella = catalogo.huella()
    if antes.informe.entradas.catalogo.sha256 != huella.sha256:
        motivos.append(f"catalogo_distinto (informe de antes {antes.informe.entradas.catalogo.sha256[:12]}, catálogo {huella.sha256[:12]})")
    efectivos = {k: a_json(v)["valor"] for k, v in parametros.para_informe().items()}
    previos = {k: a_json(v)["valor"] for k, v in antes.informe.entradas.parametros.items()}
    distintos = sorted(k for k in set(efectivos) | set(previos) if efectivos.get(k) != previos.get(k))
    if distintos:
        motivos.append(f"parametros_distintos ({', '.join(distintos)})")
    if _uf(da) != _uf(dd):
        motivos.append(f"unidad_funcional_distinta ({_uf(da)} frente a {_uf(dd)})")
    if _carga(da) != _carga(dd):
        distintos = [k for k in _carga(da) if _carga(da)[k] != _carga(dd)[k]]
        motivos.append(f"carga_distinta ({', '.join(distintos)})")
    if da.carga.semilla != dd.carga.semilla:
        advertencias.append(f"semilla de la carga distinta ({da.carga.semilla} frente a {dd.carga.semilla})")
    solapes = _solapadas(_intervalos(da), _intervalos(dd))
    if solapes:
        motivos.append(f"ventanas_solapadas ({', '.join(f'{a}/{b}' for a, b in solapes)})")
    prioridad = antes.informe.prioridad
    usadas = set(prioridad.ventanas_diagnostico) if prioridad is not None and prioridad.estado == "calculada" else set()
    if registro is not None:
        if _uf(da)["nombre"] is not None and _uf(da) != UF_REGISTRO:
            motivos.append(f"unidad_funcional_distinta (observación {_uf(da)} frente al registro {UF_REGISTRO})")
        elif _uf(da)["nombre"] is None:
            advertencias.append(f"la observación de antes no declara la unidad funcional; la del registro es {UF_REGISTRO['nombre']} ({UF_REGISTRO['operacion']['metodo']} {UF_REGISTRO['operacion']['ruta_plantilla']}, {UF_REGISTRO['criterio_exito']})")
        reutilizadas = sorted(set(registro.ventanas(registro.antes)) & usadas)
        reutilizadas += [a for a, _ in _solapadas(registro.intervalos(registro.antes), _intervalos(da, usadas))]
    else:
        reutilizadas = sorted(set(efectos.ventanas_efecto(antes.leida)) & usadas)
    if reutilizadas:
        motivos.append(f"ventanas_reutilizadas (usadas para priorizar y para medir el efecto: {', '.join(sorted(set(reutilizadas)))}; 03 §3.6)")
    return motivos


# ---------------------------------------------------------------- comparación


def _afectados(resultado, medidas, advertencias):
    u, v = resultado.alcance.u, resultado.alcance.v
    almacenes = medidas.almacenes(v)
    if almacenes is None:
        advertencias.append(f"Alm({v}) no observable ni declarado en la observación de antes: los servicios afectados son {u} y {v}")
        almacenes = []
    if resultado.regla == "R1" and resultado.calificadores.get("variante") == "biblioteca":
        return sorted(set(medidas.consumidores(v)) | {v} | set(almacenes))
    return sorted({u, v} | set(almacenes))


def _tratadas(informe, tratadas):
    emitidas = [r.id for r in informe.resultados or [] if r.estado == "emitida"]
    if not tratadas:
        if len(emitidas) != 1:
            raise ErrorDeValidacion(
                f"indique la recomendación tratada con --tratada (emitidas antes: {', '.join(emitidas) or 'ninguna'})",
                "--tratada",
                categoria="dato",
            )
        return emitidas
    ids = {r.id for r in informe.resultados or []}
    for t in tratadas:
        if t not in ids:
            raise ErrorDeValidacion(f"{t!r} no es un resultado del informe de antes", "--tratada", categoria="dato")
    return list(tratadas)


def comparar(
    leida_antes,
    leida_despues,
    *,
    catalogo=None,
    sustituciones=None,
    informe_antes=None,
    informe_antes_sha256=None,
    base_antes=None,
    base_despues=None,
    registro=None,
    tratadas=None,
    intervencion=None,
    metrica_principal=METRICA_PRINCIPAL,
    estimador="razon_logaritmica",
    margen_equivalencia=None,
    tolerancia=DEFAULT_TOLERANCE,
    declaraciones=None,
    commit="actual",
):
    """Documento ``Comparacion`` 1.1.0. Unas observaciones no comparables dan ``comparable.valor = False``.

    intervencion: {"m_desp": {id: n}, "laterales": {id: ["u->v"]}, "aviso_no_visible": [id]}.
    declaraciones: {aspecto: evidencia} para los controles (``controles.DECLARABLES``).
    """
    catalogo = catalogo or cargar_catalogo()
    parametros = catalogo.parametros_efectivos(sustituciones)
    intervencion = dict(intervencion or {})
    declaraciones = dict(declaraciones or {})
    for clave in declaraciones:
        if clave not in guardas.DECLARABLES:
            raise ErrorDeValidacion(f"declaración desconocida {clave!r}; se admiten {', '.join(guardas.DECLARABLES)}", "--declarar", categoria="dato")
    if estimador not in ESTIMADORES:
        raise ErrorDeValidacion(f"estimador desconocido {estimador!r}", "--estimador", categoria="dato")
    if metrica_principal not in efectos.METRICAS_VALIDAS:
        raise ErrorDeValidacion(f"métrica principal desconocida {metrica_principal!r}; se admiten {', '.join(efectos.METRICAS_VALIDAS)}", "--metrica-principal", categoria="dato")
    advertencias = []
    antes = _preparar(leida_antes, catalogo, sustituciones, base_antes, informe_antes, informe_antes_sha256)
    despues = _preparar(leida_despues, catalogo, sustituciones, base_despues)
    motivos = comparabilidad(antes, despues, catalogo, parametros, registro, advertencias)
    entradas = {
        "antes": _lado(antes),
        "despues": _lado(despues),
        "catalogo": a_json(catalogo.huella()),
        "plataforma": {"version": VERSION, "commit": commit_actual() if commit == "actual" else commit},
        "parametros": {k: a_json(v) for k, v in parametros.para_informe().items()},
    }
    if registro is not None:
        entradas["registro"] = {
            "archivo": registro.ruta.name,
            "sha256": registro.sha256,
            "brazo_antes": registro.antes,
            "brazo_despues": registro.despues,
            "ventanas_antes": registro.ventanas(registro.antes),
            "ventanas_despues": registro.ventanas(registro.despues),
        }
    datos = {"esquema": "plataforma/comparacion", "version": "1.1.0", "entradas": entradas, "postcondiciones": [], "guardas": [], "advertencias": advertencias}
    if motivos:
        datos["comparable"] = {"valor": False, "motivos": motivos}
        return _validado(datos)
    ids = _tratadas(antes.informe, tratadas)
    resultados = {r.id: r for r in antes.informe.resultados}
    entradas["tratadas"] = ids
    entradas["intervencion"] = {
        **{k: v for k, v in intervencion.items() if v},
        "declaraciones": declaraciones,
        "metrica_principal": metrica_principal,
        "estimador": estimador if registro is not None else "descriptivo",
        "margen_equivalencia": margen_equivalencia,
        "tolerancia": tolerancia,
    }
    datos["comparable"] = {"valor": True, "motivos": []}
    # Con varias tratadas, cada una es efecto lateral declarado de las demás (sin repetirla con --lateral).
    intervencion_post = dict(intervencion, otras_tratadas={i: [resultados[j] for j in ids if j != i] for i in ids})
    if len(ids) > 1:
        advertencias.append("varias recomendaciones tratadas a la vez: las aristas propias de cada una cuentan como efecto lateral de las demás en sus postcondiciones")
    datos["postcondiciones"] = [postcondiciones.comprobar(resultados[i], antes, despues, parametros, intervencion_post, despues.informe) for i in ids]
    datos["lazo"] = postcondiciones.lazo(antes.informe, despues.informe, despues.informe_sha256)
    da, dd = antes.leida.documento, despues.leida.documento
    principal = resultados[ids[0]]
    r3 = principal.regla == "R3"
    principal_efecto = metrica_principal
    if r3:
        principal_efecto = efectos.principal_reposo(metrica_principal)
        if principal_efecto is None:
            raise ErrorDeValidacion(
                f"con R3 la métrica principal es la de reposo y la energía en reposo solo se modela: use {', '.join(efectos.METRICAS_REPOSO)}",
                "--metrica-principal",
                categoria="dato",
            )
        entradas["intervencion"]["metrica_principal"] = principal_efecto
    controles = guardas.g3(da, dd)
    if registro is not None:
        controles += guardas.g4_registro(registro, declaraciones) + guardas.anfitrion_registro(registro, declaraciones)
    else:
        ventanas_a, ventanas_d = efectos.ventanas_efecto(antes.leida), efectos.ventanas_efecto(despues.leida)
        if r3 or principal.regla == "R1":
            # Las ventanas sin carga que usa el efecto en reposo (R3, E17; ahorro estático de R1, E19) entran en
            # G4 como las de carga. En un registro, ``Registro.usadas`` ya incluye los niveles sin carga.
            ventanas_a, ventanas_d = ventanas_a + efectos.ventanas_reposo(antes.leida), ventanas_d + efectos.ventanas_reposo(despues.leida)
        controles += guardas.g4_observaciones(da, dd, ventanas_a, ventanas_d, declaraciones)
        controles += guardas.anfitrion_observaciones(da, dd, declaraciones)
    datos["controles"] = controles
    datos["guardas"] = guardas.resumen_guardas(controles)
    if len(ids) > 1:
        advertencias.append(f"varias recomendaciones tratadas a la vez: el efecto se mide sobre los servicios afectados de {ids[0]} y no se separa entre ellas")
    afectados = _afectados(principal, antes.medidas, advertencias)
    factor = carbono_operacional.factor_declarado(da)
    u, v = principal.alcance.u, principal.alcance.v
    if registro is not None:
        efecto = efectos.desde_registro(registro, afectados, u, v, principal_efecto, estimador, margen_equivalencia, tolerancia, factor)
        if r3:
            efectos.agregar_reposo(efecto, *efectos.reposo_registro(registro, da, dd, afectados, u, v, principal_efecto, estimador, margen_equivalencia, tolerancia))
        elif principal.regla == "R1":
            efectos.agregar_reposo_r1(efecto, *efectos.reposo_r1_registro(registro, v, estimador, margen_equivalencia))
    else:
        efecto = efectos.desde_observaciones(antes, despues, afectados, u, v, principal_efecto, tolerancia, factor)
        if r3:
            efectos.agregar_reposo(efecto, *efectos.reposo_observaciones(antes, despues, afectados, u, v, tolerancia))
        elif principal.regla == "R1":
            efectos.agregar_reposo_r1(efecto, *efectos.reposo_r1_observaciones(antes, despues, v))
    efectos.agregar_incorporado(efecto, *efectos.incorporado_comun(da, dd))
    _carbono_g3(efecto, controles)
    datos["efecto"] = efecto
    datos["veredictos"] = [_veredicto(resultados[i], p, efecto, controles) for i, p in zip(ids, datos["postcondiciones"])]
    return _validado(datos)


def _lado(lado):
    doc = lado.leida.documento
    return {
        "observacion_sha256": lado.sha256,
        "informe_sha256": lado.informe_sha256,
        "ventanas": [v.id for v in doc.ventanas],
        "intervalos": [{"id": v.id, "inicio_us": v.inicio_us, "fin_us": v.fin_us} for v in doc.ventanas],
    }


def _carbono_g3(efecto, controles):
    carbono = efecto.get("carbono")
    if not carbono:
        return
    impide = guardas.impedimentos(controles, "carbono")
    carbono["atribuible_al_diseno"] = not impide and carbono.get("estado") == "calculado"
    if impide:
        carbono["impedido_por"] = impide
        carbono["motivos"].append("el cambio de carbono no se atribuye al diseño: " + ", ".join(impide) + "; se informa como variación (los cambios de energía y CPU se siguen informando)")


def _veredicto(resultado, post, efecto, controles):
    transformacion = {True: "verificada", False: "no_verificada", None: "no_evaluable"}[post["cumplida"]]
    explicacion = [f"postcondición {'cumplida' if post['cumplida'] else ('incumplida' if post['cumplida'] is False else 'no evaluable')}: " + "; ".join(post["detalle"])]
    balance = [f"{b['nivel'] or '-'}: {b['clasificacion']} ({b['detalle']})" for b in efecto["balance"]]
    impedido = []
    principales = [m for m in efecto["metricas"] if m["id"] == efecto["metrica_principal"]]
    balances = efecto["balance"]
    if resultado.regla == "R3":
        # El veredicto de R3 se decide en los niveles sin carga (E17): solo cuentan sus balances.
        niveles = {m["nivel"] for m in principales}
        balances = [b for b in balances if b["nivel"] in niveles]
    for m in principales:
        ic = m["ic95_relativo"]
        ic_txt = f" IC95 [{ic[0]:+.1%}, {ic[1]:+.1%}]" if ic else ""
        p_txt = f", p = {m['p']:.4g}" if m["p"] is not None else ""
        holm = f", p_holm = {m['p_holm']:.4g}" if m["p_holm"] is not None else ""
        relativo = f"{m['relativo']:+.1%}" if m["relativo"] is not None else "sin cambio relativo"
        explicacion.append(f"{m['id']} ({m['nivel'] or '-'}): {relativo}{ic_txt}{p_txt}{holm} -> {m['sentido']}")
    if resultado.regla == "R3" and not principales:
        efecto_v = "sin_datos"
        explicacion.append("R3: el efecto esperado es en reposo (02 §2.3, E17) y no hay ventanas sin carga con métricas en los dos lados: " + "; ".join(m for m in efecto["motivos"] if m.startswith("R3: ")))
    elif efecto["fuente"] == "ninguna" or not principales:
        efecto_v = "sin_datos"
        explicacion.append("sin datos de efecto para la métrica principal: " + "; ".join(efecto["motivos"]))
    else:
        impedido = guardas.impedimentos(controles, "efecto")
        if transformacion != "verificada":
            impedido.insert(0, f"transformacion_{transformacion}")
        if impedido:
            efecto_v = "no_atribuible"
            explicacion.append("no se atribuye el efecto a la transformación: " + ", ".join(impedido))
        elif efecto["fuente"] == "observaciones":
            efecto_v = "descriptivo"
            explicacion.append("una sola pareja de observaciones: diferencia descriptiva, sin prueba (sin_replicas)")
        else:
            sentidos = [m["sentido"] for m in principales]
            clases = [b["clasificacion"] for b in balances]
            if "sube" in sentidos:
                efecto_v = "contrario"
            elif all(s == "baja" for s in sentidos) and all(c == "optimizacion_neta" for c in clases):
                efecto_v = "corroborado"
            else:
                efecto_v = "no_detectado"
                if all(s == "baja" for s in sentidos):
                    explicacion.append("la métrica principal baja, pero el balance del espacio de nombres no es una optimización neta")
    return {
        "resultado_id": resultado.id,
        "regla": resultado.regla,
        "transformacion": transformacion,
        "efecto": efecto_v,
        "impedido_por": impedido if efecto_v == "no_atribuible" else [],
        "balance": balance,
        "explicacion": explicacion,
    }


def _validado(datos):
    comparacion = desde_json(Comparacion, datos)
    return comparacion
