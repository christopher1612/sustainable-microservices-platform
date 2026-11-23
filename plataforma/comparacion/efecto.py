"""Efecto en recursos, energía y carbono por unidad funcional (04 §4.3, §4.5 y §4.6).

Jerarquía de métricas (04-evaluacion-experimental §4.6): CPU del espacio de nombres, energía del paquete,
CPU del par y de los servicios afectados ``A(ρ) = {u, v} ∪ Alm(v)``; instrucciones y ciclos si hay
contadores; memoria y latencia como compromisos. La métrica principal decide el veredicto; las demás
se informan con su propia prueba, sin ajuste (descriptivas).

Dos fuentes:

- **registro** de campaña con bloques pareados: análisis inscrito (``registro.Registro``), con Holm entre
  niveles para la métrica principal;
- **observaciones** (una sola pareja): medianas por lado de las ventanas de meseta con métricas (las de
  trazado apagado si las hay) y la diferencia relativa, con la marca ``sin_replicas``: descriptivo,
  nunca un veredicto (04 §4.5).

**R1 en reposo** (04 §4.6, enmienda E19): el ahorro estático de retirar el despliegue del proveedor, CPU
por segundo y ``memory.current`` del espacio de nombres en las mismas ventanas sin carga que R3. Se
informa junto al efecto bajo carga, sin balance y sin decidir el veredicto.

**R3 en reposo** (02 §2.3, enmienda E17): el efecto de R3 está en las ventanas sin carga (tramos
``reposo`` o ``silencio`` de las observaciones; niveles ``sin_carga`` de un registro). Se mide el CPU
por segundo de ``u``, de ``v``, del par, de los afectados, del resto y del espacio de nombres, con su
balance por servicio; la métrica principal es el CPU del espacio de nombres en reposo. La energía en
reposo es ``α · CPU`` del espacio de nombres, de clase **modelada** (el efecto esperado está por debajo
de lo que RAPL resuelve), con el ``α`` declarado en las dos observaciones, igual en las dos y calibrado
fuera de las ventanas usadas; si no, se abstiene. Bajo carga, el CPU por unidad funcional pasa a ser un
compromiso (punto de cruce) y no decide.

El balance clasifica el cambio por servicio de todo el espacio de nombres, no solo del par (04 §4.5):
optimización neta si baja el espacio de nombres; desplazamiento si unos servicios bajan y otros suben sin
que baje el total (el par baja y terceros suben, o el consumidor baja y el proveedor sube); empeoramiento
neto si sube sin que nada baje; sin efecto si nada se mueve más allá de la tolerancia. La tolerancia por
defecto es la del balance heredado (``motor/balance.py``, 1 %).
"""

import statistics
from collections import defaultdict

if __package__ and "." in __package__:
    from ..motor.balance import DEFAULT_TOLERANCE
    from ..operaciones import carbono as carbono_operacional
    from ..operaciones.prioridad import CONTENEDORES_PAUSA
    from ..modelo.observacion import no_registrado
else:
    from motor.balance import DEFAULT_TOLERANCE
    from operaciones import carbono as carbono_operacional
    from operaciones.prioridad import CONTENEDORES_PAUSA
    from modelo.observacion import no_registrado

from .registro import ALFA

METRICAS_VALIDAS = ("cpu_namespace", "rapl_package", "cpu_par", "cpu_afectados")
# Métrica principal de R3: la equivalente en reposo (E17). La energía en reposo solo se modela: no decide.
METRICAS_REPOSO = {"cpu_namespace": "cpu_reposo_namespace", "cpu_par": "cpu_reposo_par", "cpu_afectados": "cpu_reposo_afectados"}
TRAMOS_REPOSO = ("reposo", "silencio")
UNIDAD_REPOSO = "núcleos (s·núcleo/s)"
NIVEL_REPOSO = "reposo"  # nivel de las métricas en reposo de una sola pareja de observaciones


def clasificar(servicios, namespace, afectados, terceros, u, v, tolerancia):
    """(clasificación, detalle) del balance del espacio de nombres (04 §4.5)."""
    if namespace is None:
        return "indeterminado", "sin el total del espacio de nombres"
    bajan = sorted(s for s, r in servicios.items() if r is not None and r < -tolerancia)
    suben = sorted(s for s, r in servicios.items() if r is not None and r > tolerancia)
    if namespace < -tolerancia:
        return "optimizacion_neta", (f"baja el espacio de nombres; suben {suben}" if suben else "baja el espacio de nombres")
    if bajan and suben:
        if u in bajan and v in suben:
            hacia = "hacia el proveedor"
        elif afectados is not None and afectados < -tolerancia and terceros is not None and terceros > tolerancia:
            hacia = "hacia terceros"
        else:
            hacia = "entre servicios"
        return "desplazamiento", f"desplazamiento {hacia}: bajan {bajan}, suben {suben}, espacio de nombres {namespace:+.1%}"
    if namespace > tolerancia:
        return "empeoramiento_neto", f"sube el espacio de nombres {namespace:+.1%} sin que baje ningún servicio"
    return "sin_efecto", "ningún servicio ni el total se mueven más allá de la tolerancia"


def _relativo(antes, despues):
    if antes in (None, 0) or despues is None:
        return None
    return despues / antes - 1


# ---------------------------------------------------------------- desde un registro de campaña


def desde_registro(registro, afectados, u, v, metrica_principal, estimador, margen, tolerancia, factor):
    """Bloque ``efecto`` desde un registro con bloques pareados."""
    definiciones = [
        ("cpu_namespace", "CPU del espacio de nombres por UF", "medida", "efecto", "s·núcleo/UF", registro.de_campana("cpu_namespace")),
        ("rapl_package", "energía del paquete (RAPL, anfitrión) por UF", "medida", "efecto", "J/UF", registro.de_campana("rapl_package")),
        ("cpu_par", f"CPU del par {u} + {v} por UF", "medida", "efecto", "s·núcleo/UF", registro.cpu([u, v])),
        ("cpu_afectados", f"CPU de los servicios afectados {'+'.join(afectados)} por UF", "medida", "efecto", "s·núcleo/UF", registro.cpu(afectados)),
        ("cpu_terceros", "CPU del resto del espacio de nombres por UF", "medida", "efecto", "s·núcleo/UF", registro.terceros(afectados)),
        ("rapl_dram", "energía de la DRAM (RAPL) por UF", "medida", "efecto", "J/UF", registro.de_campana("rapl_dram")),
        ("rapl_paquete_dram", "energía del paquete y la DRAM (RAPL) por UF", "medida", "efecto", "J/UF", _suma(registro.de_campana("rapl_package"), registro.de_campana("rapl_dram"))),
        ("order_latency_p50_s", "latencia del pedido, p50", "medida", "compromiso", "s", registro.de_campana("order_latency_p50_s")),
        ("order_latency_p95_s", "latencia del pedido, p95", "medida", "compromiso", "s", registro.de_campana("order_latency_p95_s")),
        ("throughput_per_s", "productividad", "medida", "compromiso", "UF/s", registro.de_campana("throughput_per_s")),
    ]
    motivos = []
    metricas, por_metrica = _metricas_registro(registro, definiciones, estimador, motivos)
    _sentidos(metricas, metrica_principal, registro, margen)
    servicios = registro.servicios()
    balance = []
    for nivel in registro.niveles(sin_carga=False):
        por_servicio = {}
        for s in servicios:
            filas = registro.diferencias(registro.cpu([s])).get(nivel)
            r = registro.resumen_pareado(filas, "diferencia") if filas else None
            por_servicio[s] = None if r is None else r["relativo"]
        ns = por_metrica.get("cpu_namespace", {}).get(nivel, {}).get("relativo")
        afe = por_metrica.get("cpu_afectados", {}).get(nivel, {}).get("relativo")
        ter = por_metrica.get("cpu_terceros", {}).get(nivel, {}).get("relativo")
        clase, detalle = clasificar(por_servicio, ns, afe, ter, u, v, tolerancia)
        balance.append(
            {
                "nivel": str(nivel),
                "tolerancia": tolerancia,
                "afectados": list(afectados),
                "servicios": por_servicio,
                "afectados_relativo": afe,
                "terceros_relativo": ter,
                "namespace_relativo": ns,
                "clasificacion": clase,
                "detalle": detalle + " (efecto relativo de Hodges–Lehmann por servicio, diferencias por bloque)",
            }
        )
    if registro.con_dram():
        energia = por_metrica.get("rapl_paquete_dram", {})
    else:
        motivos.append("sin_dram: la energía del carbono es solo la del paquete (cota inferior)")
        energia = por_metrica.get("rapl_package", {})
    carbono = _carbono_registro(energia, factor, "package+dram" if registro.con_dram() else "package")
    return {
        "fuente": "registro",
        "estimador": estimador,
        "marcas": [] if estimador == "razon_logaritmica" else ["estimador_inscrito_de_la_campana"],
        "metrica_principal": metrica_principal,
        "metricas": metricas,
        "balance": balance,
        "carbono": carbono,
        "motivos": motivos,
    }


def _metricas_registro(registro, definiciones, estimador, motivos):
    """(métricas, {id: {nivel: resumen}}) con el análisis inscrito de cada definición por nivel."""
    metricas, por_metrica = [], {}
    for id_, descripcion, clase, rol, unidad, valor in definiciones:
        diferencias = registro.diferencias(valor)
        if not diferencias:
            motivos.append(f"{id_}: no registrada en el registro")
            continue
        for nivel, filas in sorted(diferencias.items()):
            resumen = registro.resumen_pareado(filas, estimador)
            if resumen is None:
                motivos.append(f"{id_} ({nivel}): valores no positivos, sin razón logarítmica")
                continue
            por_metrica.setdefault(id_, {})[nivel] = resumen
            metricas.append({"id": id_, "descripcion": descripcion, "clase": clase, "rol": rol, "nivel": str(nivel), "unidad": unidad, **resumen})
    return metricas, por_metrica


def _sentidos(metricas, metrica_principal, registro, margen):
    """Holm entre niveles para la métrica principal; sentido con p < ALFA e intervalo sin el cero (E14)."""
    principales = [m for m in metricas if m["id"] == metrica_principal]
    for m, ajustado in zip(principales, registro.holm([m["p"] for m in principales])):
        m["p_holm"] = ajustado
    for m in metricas:
        m.setdefault("p_holm", None)
        p = m["p_holm"] if m["id"] == metrica_principal else m["p"]
        ic = m["ic95_relativo"]
        excluye_cero = ic is None or ic[0] > 0 or ic[1] < 0
        if p is not None and p < ALFA and excluye_cero and m["relativo"] is not None:
            m["sentido"] = "baja" if m["relativo"] < 0 else "sube"
        else:
            m["sentido"] = "sin_cambio_detectado"
        if margen is not None:
            m["equivalencia"] = "no_evaluable" if ic is None else ("equivalente" if -margen < ic[0] and ic[1] < margen else "no_equivalente")
        m["detalle"] = _json(m.pop("detalle"))


def _suma(a, b):
    def valor(fila):
        x, y = a(fila), b(fila)
        return None if x is None or y is None else x + y

    return valor


def _carbono_registro(energia, factor, dominios):
    if not energia:
        return {"estado": "abstenido", "motivos": ["sin energía del paquete en el registro"]}
    niveles = {}
    for nivel, r in sorted(energia.items()):
        fila = {
            "energia_j_uf_antes": r["antes"],
            "energia_j_uf_despues": r["despues"],
            "delta_energia_j_uf": r["diferencia"],
            "clase_energia": f"medida (RAPL {dominios}, anfitrión)",
        }
        if factor is not None:
            i = factor["valor_g_kwh"]
            fila.update(
                {
                    "operacional_ug_uf_antes": carbono_operacional.ug_por_uf(r["antes"], i),
                    "operacional_ug_uf_despues": carbono_operacional.ug_por_uf(r["despues"], i),
                    "delta_operacional_ug_uf": carbono_operacional.ug_por_uf(r["diferencia"], i),
                    "sensibilidad_delta_ug_uf": [
                        {"tipo": f["tipo"], "valor_g_kwh": f["valor_g_kwh"], "delta_operacional_ug_uf": carbono_operacional.ug_por_uf(r["diferencia"], f["valor_g_kwh"])}
                        for f in carbono_operacional.FACTORES_SENSIBILIDAD
                    ],
                }
            )
        niveles[str(nivel)] = fila
    return _carbono_comun(niveles, factor)


def _carbono_comun(niveles, factor):
    motivos = [carbono_operacional.INCORPORADO_AUSENTE]
    if factor is None:
        motivos.insert(0, "carbono_abstenido (sin factor de emisión con fuente y año)")
    return {
        "estado": "calculado" if factor is not None else "abstenido",
        "factor": factor,
        "clase_carbono": "modelada",
        "niveles": niveles,
        "incorporado_ug_uf": None,
        "frontera": carbono_operacional.FRONTERA,
        "nota": "con el factor constante, el cambio de carbono es ΔE · I / R: no añade evidencia sobre el diseño más allá de ΔE (04 §4.4)",
        "motivos": motivos,
    }


def incorporado_comun(doc_antes, doc_despues):
    """(declaración de M común a los dos lados o None, motivo si no se usa).

    ``M`` se usa solo si los dos lados declaran el mismo ``carbono_incorporado``; si solo uno lo declara o
    difieren, queda ausente con su motivo.
    """
    a, d = carbono_operacional.incorporado_declarado(doc_antes), carbono_operacional.incorporado_declarado(doc_despues)
    if a is None and d is None:
        return None, carbono_operacional.INCORPORADO_AUSENTE
    if a != d:
        lado = "antes" if d is None else ("después" if a is None else None)
        detalle = f"solo se declara {lado}" if lado else "las declaraciones de los dos lados difieren"
        return None, f"carbono_incorporado_no_comparable ({detalle}; M queda ausente y el SCI se informa solo con O)"
    return a, None


def agregar_incorporado(efecto, declaracion, motivo):
    """Añade ``M/R`` por nivel y lado al bloque de carbono del efecto (E15 en ``comparar``).

    Con la declaración ``carbono_incorporado`` de los dos lados, ``M/R = TE · 1000 / (VU · 365,25 · 86 400) · RS / X``
    µgCO₂e por unidad funcional con ``X`` la productividad del lado (UF/s; la mediana de las ventanas o de los
    bloques del nivel): es la misma fórmula que el informe usa por ventana (``t / U = 1 / X``). Con el mismo
    equipo y la misma fracción reservada, el cambio de ``M/R`` solo refleja el de la productividad. Con el
    factor, el SCI de cada lado es ``O/R + M/R``. Sin declaración común, ``M`` queda ausente con ``motivo``.
    """
    carbono = efecto.get("carbono")
    if not carbono or "niveles" not in carbono:
        return
    motivos = [m for m in carbono["motivos"] if m != carbono_operacional.INCORPORADO_AUSENTE]
    if declaracion is None:
        carbono["motivos"] = motivos + [motivo]
        return
    productividad = {}
    for m in efecto.get("metricas", []):
        if m["id"] in ("throughput_per_s", "productividad"):
            productividad[m["nivel"] if m["nivel"] is not None else "-"] = (m["antes"], m["despues"])
    sin_x = []
    for nivel, fila in carbono["niveles"].items():
        xa, xd = productividad.get(nivel, (None, None))
        if not xa or not xd:
            sin_x.append(nivel)
            continue
        ma = carbono_operacional.incorporado_ug_por_uf(declaracion, 1, xa)
        md = carbono_operacional.incorporado_ug_por_uf(declaracion, 1, xd)
        fila.update({"incorporado_ug_uf_antes": ma, "incorporado_ug_uf_despues": md, "delta_incorporado_ug_uf": md - ma})
        if "operacional_ug_uf_antes" in fila:
            sa, sd = fila["operacional_ug_uf_antes"] + ma, fila["operacional_ug_uf_despues"] + md
            fila.update({"sci_ug_uf_antes": sa, "sci_ug_uf_despues": sd, "delta_sci_ug_uf": sd - sa})
    motivos.append(
        f"carbono_incorporado_declarado ({declaracion['te_kgco2e']} kgCO2e, {declaracion['vida_util_anios']} años, fracción "
        f"{declaracion['fraccion_reservada']}; {declaracion['fuente']}): M/R = TE · t / VU · RS / U con t / U = 1 / X, la productividad "
        "de cada lado; con el mismo equipo, su cambio solo refleja el de la productividad; se informa aparte de O"
    )
    if sin_x:
        motivos.append(f"carbono_incorporado sin productividad en los niveles {', '.join(sin_x)}: M/R no se calcula ahí")
    carbono["incorporado"] = dict(declaracion)
    carbono["motivos"] = motivos


# ---------------------------------------------------------------- desde una sola pareja de observaciones


def ventanas_efecto(leida):
    """Ventanas de meseta con métricas; las de trazado apagado si las hay (como la prioridad, 03 §3.1)."""
    con_metricas = {m.ventana for m in leida.metricas}
    meseta = [v for v in leida.documento.ventanas if v.tramo == "meseta" and v.id in con_metricas]
    apagado = [v.id for v in meseta if not v.trazado]
    return sorted(apagado) if apagado else sorted(v.id for v in meseta)


def _por_ventana(leida, medidas, ventanas):
    """{ventana: {servicio: s·núcleo/UF, '_ns': total, '_energia': J/UF, '_x': UF/s, '_ins': instr/UF}}."""
    clases = leida.documento.clasificacion_servicios.clases
    bordes = {v.id: v for v in leida.documento.ventanas}
    salida = {}
    for ventana in ventanas:
        u = medidas.unidades_por_ventana(ventana)
        if not u:
            continue
        cpu, ins, faltan_ins = defaultdict(int), defaultdict(int), False
        for r in leida.metricas:
            if r.ventana != ventana or r.contenedor in CONTENEDORES_PAUSA or clases.get(r.servicio) == "telemetria":
                continue
            if r.reiniciado or no_registrado(r, "cpu.usage_usec"):
                cpu[r.servicio] = None
                continue
            if cpu[r.servicio] is not None:
                cpu[r.servicio] += r.cpu.usage_usec.fin - r.cpu.usage_usec.inicio
            if r.perf is None or no_registrado(r, "perf.instrucciones"):
                faltan_ins = True
            else:
                ins[r.servicio] += r.perf.instrucciones.fin - r.perf.instrucciones.inicio
        fila = {s: (None if c is None else c / 1e6 / u) for s, c in cpu.items()}
        conocidos = [c for c in fila.values()]
        fila["_ns"] = None if any(c is None for c in conocidos) else sum(conocidos)
        julios, _ = carbono_operacional.energia_de_ventana(leida.energia, ventana)
        fila["_energia"] = None if julios is None else julios / u
        segundos = (bordes[ventana].fin_us - bordes[ventana].inicio_us) / 1e6
        fila["_x"] = u / segundos
        fila["_ins"] = None if faltan_ins or not ins else sum(ins.values()) / u
        salida[ventana] = fila
    return salida


def desde_observaciones(antes, despues, afectados, u, v, metrica_principal, tolerancia, factor):
    """Bloque ``efecto`` descriptivo de una sola pareja de observaciones (marca ``sin_replicas``)."""
    va, vd = ventanas_efecto(antes.leida), ventanas_efecto(despues.leida)
    fa, fd = _por_ventana(antes.leida, antes.medidas, va), _por_ventana(despues.leida, despues.medidas, vd)
    if not fa or not fd:
        motivo = "sin métricas por ventana con unidades funcionales " + ("antes" if not fa else "después")
        return {"fuente": "ninguna", "estimador": None, "marcas": [], "metrica_principal": metrica_principal, "metricas": [], "balance": [], "carbono": None, "motivos": [motivo]}

    def mediana(filas, clave):
        valores = [f.get(clave) for f in filas.values()]
        if not valores or any(x is None for x in valores):
            return None
        return statistics.median(valores)

    def suma(servicios):
        def valor(fila):
            partes = [fila.get(s) for s in servicios]
            return None if any(p is None for p in partes) else sum(partes)

        return valor

    def mediana_de(filas, funcion):
        valores = [funcion(f) for f in filas.values()]
        return None if not valores or any(x is None for x in valores) else statistics.median(valores)

    def terceros(fila):
        if fila.get("_ns") is None or any(fila.get(s) is None for s in afectados):
            return None
        return fila["_ns"] - sum(fila[s] for s in afectados)

    definiciones = [
        ("cpu_namespace", "CPU del espacio de nombres por UF", "medida", "efecto", "s·núcleo/UF", lambda f: f.get("_ns")),
        ("rapl_package", "energía del paquete (RAPL, anfitrión) por UF", "medida", "efecto", "J/UF", lambda f: f.get("_energia")),
        ("cpu_par", f"CPU del par {u} + {v} por UF", "medida", "efecto", "s·núcleo/UF", suma([u, v])),
        ("cpu_afectados", f"CPU de los servicios afectados {'+'.join(afectados)} por UF", "medida", "efecto", "s·núcleo/UF", suma(afectados)),
        ("cpu_terceros", "CPU del resto del espacio de nombres por UF", "medida", "efecto", "s·núcleo/UF", terceros),
        ("instrucciones_ns", "instrucciones del espacio de nombres por UF", "medida", "efecto", "instrucciones/UF", lambda f: f.get("_ins")),
        ("productividad", "productividad", "medida", "compromiso", "UF/s", lambda f: f.get("_x")),
    ]
    metricas, motivos = [], []
    for id_, descripcion, clase, rol, unidad, funcion in definiciones:
        a, d = mediana_de(fa, funcion), mediana_de(fd, funcion)
        if a is None or d is None:
            motivos.append(f"{id_}: no calculable en algún lado")
            continue
        metricas.append(
            {
                "id": id_,
                "descripcion": descripcion,
                "clase": clase,
                "rol": rol,
                "nivel": None,
                "unidad": unidad,
                "n": min(len(fa), len(fd)),
                "antes": a,
                "despues": d,
                "diferencia": d - a,
                "relativo": _relativo(a, d),
                "ic95_relativo": None,
                "p": None,
                "p_holm": None,
                "sentido": "descriptivo",
                "detalle": {"ventanas_antes": sorted(fa), "ventanas_despues": sorted(fd), "resumen": "mediana por lado de las ventanas"},
            }
        )
    servicios = sorted({s for f in list(fa.values()) + list(fd.values()) for s in f if not s.startswith("_")})
    por_servicio = {s: _relativo(mediana(fa, s), mediana(fd, s)) for s in servicios}
    valores = {m["id"]: m["relativo"] for m in metricas}
    clase, detalle = clasificar(por_servicio, valores.get("cpu_namespace"), valores.get("cpu_afectados"), valores.get("cpu_terceros"), u, v, tolerancia)
    balance = [
        {
            "nivel": None,
            "tolerancia": tolerancia,
            "afectados": list(afectados),
            "servicios": por_servicio,
            "afectados_relativo": valores.get("cpu_afectados"),
            "terceros_relativo": valores.get("cpu_terceros"),
            "namespace_relativo": valores.get("cpu_namespace"),
            "clasificacion": clase,
            "detalle": detalle + " (descriptivo: una sola pareja de observaciones)",
        }
    ]
    ea, ed = mediana(fa, "_energia"), mediana(fd, "_energia")
    carbono = None
    if ea is not None and ed is not None:
        fila = {"energia_j_uf_antes": ea, "energia_j_uf_despues": ed, "delta_energia_j_uf": ed - ea, "clase_energia": "medida (RAPL del paquete, anfitrión)"}
        if factor is not None:
            i = factor["valor_g_kwh"]
            fila.update(
                {
                    "operacional_ug_uf_antes": carbono_operacional.ug_por_uf(ea, i),
                    "operacional_ug_uf_despues": carbono_operacional.ug_por_uf(ed, i),
                    "delta_operacional_ug_uf": carbono_operacional.ug_por_uf(ed - ea, i),
                    "sensibilidad_delta_ug_uf": [
                        {"tipo": f["tipo"], "valor_g_kwh": f["valor_g_kwh"], "delta_operacional_ug_uf": carbono_operacional.ug_por_uf(ed - ea, f["valor_g_kwh"])}
                        for f in carbono_operacional.FACTORES_SENSIBILIDAD
                    ],
                }
            )
        carbono = _carbono_comun({"-": fila}, factor)
    return {
        "fuente": "observaciones",
        "estimador": "descriptivo",
        "marcas": ["sin_replicas"],
        "metrica_principal": metrica_principal,
        "metricas": metricas,
        "balance": balance,
        "carbono": carbono,
        "motivos": motivos + ["una sola pareja de observaciones: diferencias descriptivas frente a la tolerancia, sin prueba ni veredicto de efecto (04 §4.5)"],
    }


# ---------------------------------------------------------------- R3: efecto en reposo (E17)


def principal_reposo(metrica_principal):
    """La métrica principal en reposo que corresponde a la pedida, o None (la energía no decide en reposo)."""
    return METRICAS_REPOSO.get(metrica_principal)


def alpha_reposo(doc_antes, doc_despues, ventanas):
    """(α, motivo): el α declarado en las dos observaciones, igual y calibrado fuera de las ventanas usadas."""
    alphas = [doc.declaraciones.alpha if doc.declaraciones else None for doc in (doc_antes, doc_despues)]
    if any(a is None for a in alphas):
        return None, "energia_reposo_abstenida (sin α declarado en " + ("antes" if alphas[0] is None else "después") + ")"
    a, d = alphas
    if (a.w_por_nucleo, list(a.intervalo)) != (d.w_por_nucleo, list(d.intervalo)):
        return None, f"energia_reposo_abstenida (α distinto antes y después: {a.w_por_nucleo} y {d.w_por_nucleo} W/núcleo; SCI exige el mismo modelo en los dos lados)"
    reutilizadas = sorted((set(a.ventanas_calibracion) | set(d.ventanas_calibracion)) & set(ventanas))
    if reutilizadas:
        return None, f"energia_reposo_abstenida (calibracion_en_muestra: {', '.join(reutilizadas)})"
    return a, None


def _definiciones_reposo(u, v, afectados, cpu, terceros):
    """(id, descripción, clase, rol, unidad, valor) de las métricas de CPU en reposo."""
    return [
        ("cpu_reposo_namespace", "CPU del espacio de nombres en reposo", "medida", "efecto", UNIDAD_REPOSO, cpu(None)),
        ("cpu_reposo_u", f"CPU en reposo del consumidor {u}", "medida", "efecto", UNIDAD_REPOSO, cpu([u])),
        ("cpu_reposo_v", f"CPU en reposo del proveedor {v}", "medida", "efecto", UNIDAD_REPOSO, cpu([v])),
        ("cpu_reposo_par", f"CPU en reposo del par {u} + {v}", "medida", "efecto", UNIDAD_REPOSO, cpu([u, v])),
        ("cpu_reposo_afectados", f"CPU en reposo de los servicios afectados {'+'.join(afectados)}", "medida", "efecto", UNIDAD_REPOSO, cpu(afectados)),
        ("cpu_reposo_terceros", "CPU en reposo del resto del espacio de nombres", "medida", "efecto", UNIDAD_REPOSO, terceros(afectados)),
    ]


def _energia_modelada(cpu_ns, alpha):
    def valor(fila):
        x = cpu_ns(fila)
        return None if x is None else alpha.w_por_nucleo * x

    return valor


DESCRIPCION_ENERGIA_REPOSO = "energía en reposo del espacio de nombres, α · CPU (modelada; no es evidencia energética independiente del CPU)"


def _detalle_alpha(alpha):
    return {"w_por_nucleo": alpha.w_por_nucleo, "intervalo": list(alpha.intervalo), "r2": alpha.r2, "ventanas_calibracion": list(alpha.ventanas_calibracion)}


def reposo_registro(registro, doc_antes, doc_despues, afectados, u, v, principal, estimador, margen, tolerancia):
    """(métricas, balance, motivos) del efecto en reposo desde los niveles sin carga del registro."""
    niveles = registro.niveles(sin_carga=True)
    if not niveles:
        return [], [], ["R3: el registro no tiene niveles sin carga con bloques completos («sin_carga» en el plan): sin efecto en reposo"]
    definiciones = _definiciones_reposo(u, v, afectados, registro.cpu_por_segundo, registro.terceros_por_segundo)
    usadas = [paso for paso, fila in registro.usadas() if fila["level"] in registro.sin_carga]
    alpha, motivo = alpha_reposo(doc_antes, doc_despues, usadas)
    motivos = [] if motivo is None else [motivo]
    if alpha is not None:
        definiciones.append(("energia_reposo_modelada", DESCRIPCION_ENERGIA_REPOSO, "modelada", "efecto", "W", _energia_modelada(registro.cpu_por_segundo(None), alpha)))
    metricas, por_metrica = _metricas_registro(registro, definiciones, estimador, motivos)
    for m in metricas:
        if m["id"] == "energia_reposo_modelada":
            m["detalle"] = {**m["detalle"], "alpha": _detalle_alpha(alpha)}
    _sentidos(metricas, principal, registro, margen)
    balance = []
    for nivel in niveles:
        por_servicio = {}
        for s in registro.servicios():
            filas = registro.diferencias(registro.cpu_por_segundo([s])).get(nivel)
            r = registro.resumen_pareado(filas, "diferencia") if filas else None
            por_servicio[s] = None if r is None else r["relativo"]
        ns = por_metrica.get("cpu_reposo_namespace", {}).get(nivel, {}).get("relativo")
        afe = por_metrica.get("cpu_reposo_afectados", {}).get(nivel, {}).get("relativo")
        ter = por_metrica.get("cpu_reposo_terceros", {}).get(nivel, {}).get("relativo")
        clase, detalle = clasificar(por_servicio, ns, afe, ter, u, v, tolerancia)
        balance.append(
            {
                "nivel": str(nivel),
                "tolerancia": tolerancia,
                "afectados": list(afectados),
                "servicios": por_servicio,
                "afectados_relativo": afe,
                "terceros_relativo": ter,
                "namespace_relativo": ns,
                "clasificacion": clase,
                "detalle": detalle + " (en reposo: CPU por segundo; efecto relativo de Hodges–Lehmann por servicio, diferencias por bloque)",
            }
        )
    return metricas, balance, motivos


def ventanas_reposo(leida):
    """Ventanas sin carga (tramos reposo o silencio) con métricas; las de trazado apagado si las hay."""
    con_metricas = {m.ventana for m in leida.metricas}
    sin_carga = [v for v in leida.documento.ventanas if v.tramo in TRAMOS_REPOSO and v.id in con_metricas]
    apagado = [v.id for v in sin_carga if not v.trazado]
    return sorted(apagado) if apagado else sorted(v.id for v in sin_carga)


def _cpu_por_segundo(leida, ventanas):
    """{ventana: {servicio: núcleos o None}} en ventanas sin carga (sin la pausa ni la telemetría)."""
    clases = leida.documento.clasificacion_servicios.clases
    bordes = {v.id: v for v in leida.documento.ventanas}
    salida = {}
    for ventana in ventanas:
        segundos = (bordes[ventana].fin_us - bordes[ventana].inicio_us) / 1e6
        cpu = defaultdict(int)
        for r in leida.metricas:
            if r.ventana != ventana or r.contenedor in CONTENEDORES_PAUSA or clases.get(r.servicio) == "telemetria":
                continue
            if r.reiniciado or no_registrado(r, "cpu.usage_usec"):
                cpu[r.servicio] = None
            elif cpu[r.servicio] is not None:
                cpu[r.servicio] += r.cpu.usage_usec.fin - r.cpu.usage_usec.inicio
        salida[ventana] = {s: (None if c is None else c / 1e6 / segundos) for s, c in cpu.items()}
    return salida


def _fila_cpu(servicios):
    def valor(fila):
        nombres = list(fila) if servicios is None else servicios
        partes = [fila.get(s) for s in nombres]
        return None if not partes or any(p is None for p in partes) else sum(partes)

    return valor


def _fila_terceros(afectados):
    def valor(fila):
        total, propios = _fila_cpu(None)(fila), _fila_cpu(afectados)(fila)
        return None if total is None or propios is None else total - propios

    return valor


def reposo_observaciones(antes, despues, afectados, u, v, tolerancia):
    """(métricas, balance, motivos) descriptivos del efecto en reposo de una sola pareja de observaciones."""
    va, vd = ventanas_reposo(antes.leida), ventanas_reposo(despues.leida)
    if not va or not vd:
        lado = "antes" if not va else "después"
        return [], [], [f"R3: sin ventanas de reposo o de silencio con métricas {lado}: sin efecto en reposo"]
    fa, fd = _cpu_por_segundo(antes.leida, va), _cpu_por_segundo(despues.leida, vd)
    definiciones = _definiciones_reposo(u, v, afectados, _fila_cpu, _fila_terceros)
    alpha, motivo = alpha_reposo(antes.leida.documento, despues.leida.documento, va + vd)
    motivos = [] if motivo is None else [motivo]
    if alpha is not None:
        definiciones.append(("energia_reposo_modelada", DESCRIPCION_ENERGIA_REPOSO, "modelada", "efecto", "W", _energia_modelada(_fila_cpu(None), alpha)))

    def mediana_de(filas, funcion):
        valores = [funcion(f) for f in filas.values()]
        return None if not valores or any(x is None for x in valores) else statistics.median(valores)

    metricas = []
    for id_, descripcion, clase, rol, unidad, funcion in definiciones:
        a, d = mediana_de(fa, funcion), mediana_de(fd, funcion)
        if a is None or d is None:
            motivos.append(f"{id_}: no calculable en algún lado")
            continue
        detalle = {"ventanas_antes": sorted(fa), "ventanas_despues": sorted(fd), "resumen": "mediana por lado de las ventanas sin carga"}
        if id_ == "energia_reposo_modelada":
            detalle["alpha"] = _detalle_alpha(alpha)
        metricas.append(
            {
                "id": id_,
                "descripcion": descripcion,
                "clase": clase,
                "rol": rol,
                "nivel": NIVEL_REPOSO,
                "unidad": unidad,
                "n": min(len(fa), len(fd)),
                "antes": a,
                "despues": d,
                "diferencia": d - a,
                "relativo": _relativo(a, d),
                "ic95_relativo": None,
                "p": None,
                "p_holm": None,
                "sentido": "descriptivo",
                "detalle": detalle,
            }
        )
    servicios = sorted({s for f in list(fa.values()) + list(fd.values()) for s in f})
    por_servicio = {s: _relativo(mediana_de(fa, _fila_cpu([s])), mediana_de(fd, _fila_cpu([s]))) for s in servicios}
    valores = {m["id"]: m["relativo"] for m in metricas}
    clase, detalle = clasificar(por_servicio, valores.get("cpu_reposo_namespace"), valores.get("cpu_reposo_afectados"), valores.get("cpu_reposo_terceros"), u, v, tolerancia)
    balance = [
        {
            "nivel": NIVEL_REPOSO,
            "tolerancia": tolerancia,
            "afectados": list(afectados),
            "servicios": por_servicio,
            "afectados_relativo": valores.get("cpu_reposo_afectados"),
            "terceros_relativo": valores.get("cpu_reposo_terceros"),
            "namespace_relativo": valores.get("cpu_reposo_namespace"),
            "clasificacion": clase,
            "detalle": detalle + " (en reposo: CPU por segundo; descriptivo, una sola pareja de observaciones)",
        }
    ]
    return metricas, balance, motivos


# ---------------------------------------------------------------- R1: ahorro estático en reposo (E19)

UNIDAD_MEMORIA = "B"


def _memoria_reposo(leida, ventanas):
    """{ventana: bytes} de ``memory.current`` del espacio de nombres (suma por pod de la media de sus muestras).

    None en una ventana si algún pod no registró las muestras: una muestra ausente no es cero."""
    clases = leida.documento.clasificacion_servicios.clases
    salida = {}
    for ventana in ventanas:
        total = 0
        for r in leida.metricas:
            if r.ventana != ventana or r.contenedor in CONTENEDORES_PAUSA or clases.get(r.servicio) == "telemetria":
                continue
            muestras = r.memoria.current_muestras
            if no_registrado(r, "memoria.current_muestras") or not muestras:
                total = None
                break
            total += statistics.mean(muestras)
        salida[ventana] = total
    return salida


def _metrica_descriptiva(id_, descripcion, unidad, a, d, n, detalle):
    return {
        "id": id_,
        "descripcion": descripcion,
        "clase": "medida",
        "rol": "efecto",
        "nivel": NIVEL_REPOSO,
        "unidad": unidad,
        "n": n,
        "antes": a,
        "despues": d,
        "diferencia": d - a,
        "relativo": _relativo(a, d),
        "ic95_relativo": None,
        "p": None,
        "p_holm": None,
        "sentido": "descriptivo",
        "detalle": detalle,
    }


def reposo_r1_observaciones(antes, despues, v):
    """(métricas, motivos) descriptivos del ahorro estático de R1 en reposo: CPU y memoria del espacio de nombres.

    El servicio retirado no aparece después: el total del espacio de nombres lo deja fuera sin suponer un
    cero. Las métricas no deciden el veredicto (la métrica principal de R1 es bajo carga, 04 §4.5–§4.6)."""
    va, vd = ventanas_reposo(antes.leida), ventanas_reposo(despues.leida)
    if not va or not vd:
        lado = "antes" if not va else "después"
        return [], [f"R1: sin ventanas de reposo o de silencio con métricas {lado}: sin ahorro estático en reposo"]
    detalle = {"ventanas_antes": va, "ventanas_despues": vd, "resumen": "mediana por lado de las ventanas sin carga"}
    metricas, motivos = [], []
    fa, fd = _cpu_por_segundo(antes.leida, va), _cpu_por_segundo(despues.leida, vd)
    cpu_a = [_fila_cpu(None)(f) for f in fa.values()]
    cpu_d = [_fila_cpu(None)(f) for f in fd.values()]
    if None in cpu_a or None in cpu_d:
        motivos.append("cpu_reposo_namespace: no calculable en algún lado")
    else:
        metricas.append(_metrica_descriptiva("cpu_reposo_namespace", f"CPU del espacio de nombres en reposo (ahorro estático de retirar {v})", UNIDAD_REPOSO, statistics.median(cpu_a), statistics.median(cpu_d), min(len(va), len(vd)), dict(detalle)))
    ma, md = _memoria_reposo(antes.leida, va), _memoria_reposo(despues.leida, vd)
    if None in ma.values() or None in md.values():
        motivos.append("memoria_reposo_namespace: no calculable en algún lado (memory.current sin muestras)")
    else:
        metricas.append(_metrica_descriptiva("memoria_reposo_namespace", f"memoria del espacio de nombres en reposo, memory.current (ahorro estático de retirar {v})", UNIDAD_MEMORIA, statistics.median(ma.values()), statistics.median(md.values()), min(len(va), len(vd)), dict(detalle)))
    return metricas, motivos


def reposo_r1_registro(registro, v, estimador, margen):
    """(métricas, motivos) del ahorro estático de R1 desde los niveles sin carga del registro (análisis inscrito, sin Holm)."""
    if not registro.niveles(sin_carga=True):
        return [], ["R1: el registro no tiene niveles sin carga con bloques completos: sin ahorro estático en reposo"]
    definiciones = [("cpu_reposo_namespace", f"CPU del espacio de nombres en reposo (ahorro estático de retirar {v})", "medida", "efecto", UNIDAD_REPOSO, registro.cpu_por_segundo(None))]
    motivos = []
    memoria = registro.memoria_reposo()
    if registro.diferencias(memoria):
        # Registros con la captura completa: muestras de memory.current por pod en cada ventana sin carga.
        definiciones.append(("memoria_reposo_namespace", f"memoria del espacio de nombres en reposo, memory.current (ahorro estático de retirar {v})", "medida", "efecto", UNIDAD_MEMORIA, memoria))
    else:
        motivos.append("memoria_reposo_namespace: el registro no guarda memory.current por ventana")
    metricas, _ = _metricas_registro(registro, definiciones, estimador, motivos)
    _sentidos(metricas, None, registro, margen)
    return metricas, motivos


def agregar_reposo_r1(efecto, metricas, motivos):
    """Añade el ahorro estático de R1 en reposo: se informa junto al efecto bajo carga y no decide."""
    efecto["metricas"] += metricas
    efecto["motivos"] += motivos
    efecto["motivos"].append(
        "R1 (04 §4.6, E19): el ahorro estático del despliegue retirado se mide en reposo (CPU y memoria del espacio "
        "de nombres) y se informa; el veredicto lo decide la métrica principal bajo carga"
    )
    return efecto


def agregar_reposo(efecto, metricas, balance, motivos):
    """Añade el efecto en reposo de R3: bajo carga, las métricas por unidad funcional pasan a compromiso."""
    for m in efecto["metricas"]:
        if m["rol"] == "efecto":
            m["rol"] = "compromiso"
    efecto["metricas"] += metricas
    efecto["balance"] += balance
    if metricas and efecto["fuente"] == "ninguna":
        efecto.update({"fuente": "observaciones", "estimador": "descriptivo", "marcas": ["sin_replicas"]})
        efecto["motivos"].append("una sola pareja de observaciones: diferencias descriptivas frente a la tolerancia, sin prueba ni veredicto de efecto (04 §4.5)")
    efecto["motivos"] += motivos
    efecto["motivos"].append(
        "R3 (02 §2.3, E17): el efecto se mide en reposo; bajo carga, el CPU por unidad funcional es un compromiso "
        "(punto de cruce) y no decide; la energía en reposo solo se modela (α · CPU), nunca se mide"
    )
    return efecto


def _json(valor):
    """Copia apta para JSON (listas en lugar de tuplas, sin NaN)."""
    if isinstance(valor, dict):
        return {str(k): _json(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [_json(v) for v in valor]
    return valor
