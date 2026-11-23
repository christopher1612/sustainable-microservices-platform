"""Arnés de campañas de nueva generación: brazos declarativos, carga abierta y métricas por ventana.

    python3 plataforma/entorno/campana.py validar  --plan P.json
    python3 plataforma/entorno/campana.py mostrar  --plan P.json      # orden exacto de ventanas
    python3 plataforma/entorno/campana.py capturar --plan P.json      # reanuda si el registro existe

Generaliza `campana3.py` sin modificarlo (esa campaña respalda cifras publicadas). Lo que cambia:

- Brazos declarados en el plan. Un brazo es una copia (espacio de nombres) y, opcionalmente,
  un juego de banderas que se fijan por HTTP en los pods de un servicio y se comprueban
  leyendo su estado. Dos brazos en la misma copia con banderas distintas son el diseño de una
  sola copia; brazos en copias distintas son el diseño por imagen. La identidad del brazo se
  registra con las imágenes que corre su copia en cada ventana.
- Orden dentro del bloque: ABBA/BAAB sorteado para dos brazos (el mismo sorteo que
  `campana2.plan_blocks`) o secuencias de Williams para tres o más (un cuadrado para k par,
  dos para k impar), asignadas por rondas barajadas con la semilla. El plan de N bloques es
  prefijo del de N' > N bloques.
- Pasos: precondiciones, calentar (alternando brazos), reposo (ventana sin carga), banderas,
  datos (una orden registrada con el hash de su salida), comprobación (orden externa que debe
  terminar con 0, p. ej. la equivalencia funcional), trazado (encender o apagar con
  `frontend_trazas/conmutar.py`), censo, calibración (la de `campana2`) y bloques.
- Carga abierta a tasa constante con `generador_abierto.py`, confinado a sus CPU; los niveles
  son tasas. La latencia se mide desde el instante programado.
- Por ventana, en los bordes exactos: CPU de cgroups por pod y por nodo, RAPL, CPU del
  anfitrión por grupo de CPU del confinamiento, instrucciones, ciclos y ciclos de referencia por
  pod (`contadores_perf`), memoria y presión por pod y nodo (`memoria_cgroup`), y el resumen del
  generador (tasa lograda frente a pedida).
- Lecturas en los dos bordes (`lecturas`, véase `captura.py`): además de las diferencias de
  siempre, cada fila guarda por pod las lecturas de apertura y de cierre de `cpu.stat` completo,
  de la memoria (y muestras de `memory.current` cada `muestreo_memoria_s`) y de los contadores
  con `time_enabled` y `time_running`, con su nodo, uid, cgroup, QoS y límite de CPU; RAPL con
  `energy_uj` en los dos bordes y `max_energy_range_uj`. Volcados de manifiestos al abrir y al
  cerrar (`manifiestos`, archivo y SHA-256), SHA-256 del registro del generador y la
  distribución de claves usada. La cabecera guarda el estado del anfitrión (`meta.anfitrion`) y
  el resultado completo de las precondiciones en un archivo aparte (`meta.precondiciones_archivo`).
- `tracing` de cada fila es el estado real del trazado de la copia (los pasos «trazado» lo
  cambian); antes se escribía siempre falso.
- Niveles sin carga (`"sin_carga": true`, sin tasa): la ventana mide el reposo del brazo con los
  mismos bordes, contadores y reglas, sin generador (para R3, cuyo efecto es en reposo).
- Contadores estructurales declarados en el plan ("contadores": /metrics de un servicio, estado
  JSON de un punto de control, o una orden como el `top` de una base de datos), leídos justo antes
  de abrir y justo después de cerrar cada ventana; su diferencia, por pedido y por segundo, queda
  en `structural` y, si el brazo declara "contadores_esperados", invalida la ventana fuera de
  tolerancia (comprobación de manipulación por ventana).
- Validez: las reglas de la campaña 2 que siguen teniendo sentido (cargador, temperatura,
  frecuencia, reposo de RabbitMQ, drenaje, reinicios, pedidos en orders-db, errores) con la
  regla de memoria v2 en lugar de la de intercambio, más dos nuevas: el generador sostuvo la
  tasa y el confinamiento se cumplió.
- Huella del plan (sha256 del plan canónico): no se reanuda un registro con otro plan.
- Parada inscrita: número fijo de bloques. Un bloque con alguna ventana inválida no se repite
  en el momento: se reencola al final, una vez como máximo por omisión, con un número de
  bloque nuevo y `retry_of` apuntando al original. Nunca se añaden bloques por el resultado.
- Regla del generador (`"regla_generador"` del plan; `documentacion/mejora/entorno/regla-generador.md`):
  `"razon"` (por omisión, la de los registros y planes anteriores: razón lograda/pedida ≥ 0,97 y
  retraso de arranque p99 ≤ 50 ms, `generator.sustained`) o `"emision"` (`generator.regla_emision`:
  todas las llegadas programadas de la ventana emitidas, retraso p99 ≤ 50 ms y el 97 % de ellas
  admitidas). Decide la validez de la ventana, el aborto por dos ventanas seguidas y si una tasa pasa
  en la escalera de capacidad; las dos se registran siempre y la fila guarda cuál decidió
  (`generator.regla_decide`).
- Criterios de aborto: precondiciones que fallan, generador que no cumple su regla en dos
  ventanas seguidas, más del 20 % de ventanas inválidas tras ocho, menos del 70 % de bloques
  completos a mitad del plan, comprobación que falla, y tope de horas (este último detiene sin
  error y se analizan los bloques completos).

- Sistema declarado (`"sistema"`, por omisión `sock-shop`) con su perfil (`sistemas.py`): el
  generador (o el que nombre `"generador"`, con sus opciones), la etiqueta que nombra el servicio de
  cada pod, el reposo previo de un intermediario (RabbitMQ en Sock Shop), cómo se cuentan los pedidos
  admitidos sin el generador (`orders-db` en Sock Shop; el contador de `SendOrderConfirmation` de
  `checkoutservice` en Online Boutique), las colas del drenaje, lo que se prepara tras desplegar
  (cuentas, escrituras de `session-db`, espera a los servicios sin sonda), las reglas de validez del
  sistema y el módulo del censo. Las reglas generales no dependen del sistema.
- `aplicar` con `"podar": true` retira, en el espacio de nombres de cada overlay (que debe ser una
  copia del plan), los Deployment, Service, ServiceAccount y ConfigMap creados con `kubectl apply`
  que el overlay ya no declara (p. ej. `currencyservice` en el brazo sin divisas, o Jaeger y el
  colector al volver de un overlay con trazado).
- Un brazo puede declarar `"ausentes"`: servicios que no deben correr en su copia; si alguno corre al
  abrir la ventana, la ventana es inválida (regla «ausencia»).

El registro tiene la forma de las campañas 2 y 3: `{"meta": …, "steps": {id: {"type": "window",
"attempts": [fila], "final": …, "valid": …}}}`, con las mismas claves de `counters` y
`journeys`, y las muestras del anfitrión a 1 Hz en un .jsonl.gz aparte. Con dos brazos
llamados A y B, `analisis_campana3.window_metrics` y `block_differences` leen las ventanas tal
cual; con más brazos, la fila trae `arm` y `copy` con el nombre del brazo.
"""

import argparse
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

if __package__ and "." in __package__:
    from . import campana2 as c2
    from . import captura as cap
    from . import confinamiento as conf
    from . import contadores_perf as perf
    from . import memoria_cgroup as mem
    from . import precondiciones as pre
    from . import sistemas
    from .lectores_host import RAPL_PACKAGE, HostSampler, find_pod_cgroup, node_cgroup, parse_proc_stat, read_cpu_stat, summarize_samples
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno import campana2 as c2
    from entorno import captura as cap
    from entorno import confinamiento as conf
    from entorno import contadores_perf as perf
    from entorno import memoria_cgroup as mem
    from entorno import precondiciones as pre
    from entorno import sistemas
    from entorno.lectores_host import RAPL_PACKAGE, HostSampler, find_pod_cgroup, node_cgroup, parse_proc_stat, read_cpu_stat, summarize_samples

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
GENERADOR = AQUI / "generador_abierto.py"
KINDS_PODABLES = ("Deployment", "Service", "ServiceAccount", "ConfigMap")
NODOS = c2.NODES
NODO_FRONTAL = c2.FRONT_NODE

VENTANA = {"reposo_s": 30, "rampa_s": 30, "medida_s": 180, "drenaje_max_s": 120}
DRENAJE_NUCLEOS = 0.1
DRENAJE_QUIETO_S = 10
RABBIT_REPOSO_NUCLEOS = 0.05
RABBIT_REPOSO_S = 5
# Reglas de reposo y de drenaje fijadas por E0 (documentacion/solucion/e0.md, parte E). Se activan con
# "reglas_e0" en el plan; sin esa clave el arnés aplica las de siempre (reposo de RabbitMQ en 5 s y drenaje
# por debajo de `drenaje_nucleos` durante 10 s), de modo que los registros y planes anteriores no cambian.
REGLAS_E0 = {"ref_nucleos": None, "margen_nucleos": 0.05, "suelo_nucleos": 0.13, "tope_segundo_nucleos": 0.25,
             "media_reposo_s": 25, "media_drenaje_s": 10, "memoria_max_mib": {"rabbitmq": 300}}
ESPERA_COPIA_MAX = 0.05
TEMP_MAX_C = 90.0
TOLERANCIA_FRECUENCIA = 0.05
ABORTO = {"invalidas_max_frac": 0.20, "invalidas_min_ventanas": 8, "completos_min_frac_mitad": 0.70,
          "generador_fallos_seguidos": 2}
REGLAS_GENERADOR = ("razon", "emision")
REGLA_GENERADOR = "razon"
CAPACIDAD_LATENCIA_P95_S = 1.0


# Plan -------------------------------------------------------------------------------------

def secuencias_williams(k):
    """Secuencias de Williams para k tratamientos: k filas si k es par, 2k si es impar.

    Cada tratamiento precede a cada otro el mismo número de veces en el conjunto, de modo que el
    arrastre de primer orden queda equilibrado (Williams 1949).
    """
    if k < 2:
        raise ValueError("hacen falta al menos dos brazos")
    primera, bajo, alto = [0], 1, k - 1
    while len(primera) < k:
        primera.append(bajo)
        bajo += 1
        if len(primera) < k:
            primera.append(alto)
            alto -= 1
    filas = [[(x + i) % k for x in primera] for i in range(k)]
    if k % 2:
        filas += [list(reversed(f)) for f in filas]
    return filas


def ident_ventana(nivel, bloque, posicion):
    return f"{nivel}-b{bloque}-{posicion}"


def numero_reintento(bloques, n_originales, indice_original, ronda):
    """Número de bloque de un reintento: después de los inscritos, fijo para cada ronda y bloque."""
    return bloques + ronda * n_originales + indice_original + 1


def plan_bloques(brazos, niveles, bloques, semilla, diseno="auto"):
    """Ventanas de los bloques en orden: [{id, block, level, arm, position, order, seed}].

    `diseno` "abba" (solo dos brazos) usa el sorteo de `campana2.plan_blocks`; "williams" usa
    una ventana por brazo y bloque. "auto" elige abba con dos brazos y williams con más.
    """
    brazos = list(brazos)
    if diseno == "auto":
        diseno = "abba" if len(brazos) == 2 else "williams"
    filas = []
    if diseno == "abba":
        if len(brazos) != 2:
            raise ValueError("ABBA/BAAB solo con dos brazos")
        nombre = {"A": brazos[0], "B": brazos[1]}
        for fila in c2.plan_blocks(niveles, bloques, semilla):
            orden = "".join(nombre[c] if len(brazos[0]) == 1 and len(brazos[1]) == 1 else c for c in fila["order"])
            filas.append({"id": ident_ventana(fila["level"], fila["block"], fila["position"]), "block": fila["block"],
                          "level": fila["level"], "arm": nombre[fila["copy"]],
                          "position": fila["position"], "order": orden, "seed": semilla, "design": "abba"})
        return filas
    if diseno != "williams":
        raise ValueError(f"diseño desconocido: {diseno}")
    secuencias = secuencias_williams(len(brazos))
    m = len(secuencias)
    rondas = {}
    for bloque in range(1, bloques + 1):
        ronda = (bloque - 1) // m
        if ronda not in rondas:
            orden = list(range(m))
            random.Random(f"{semilla}-ronda-{ronda}").shuffle(orden)
            rondas[ronda] = orden
        indice = rondas[ronda][(bloque - 1) % m]
        secuencia = [brazos[i] for i in secuencias[indice]]
        nivel_orden = list(niveles)
        random.Random(f"{semilla}-bloque-{bloque}").shuffle(nivel_orden)
        for nivel in nivel_orden:
            for posicion, brazo in enumerate(secuencia, start=1):
                filas.append({"id": ident_ventana(nivel, bloque, posicion), "block": bloque, "level": nivel, "arm": brazo,
                              "position": posicion, "order": "-".join(secuencia), "sequence": indice, "seed": semilla,
                              "design": "williams"})
    return filas


def _sin_rutas(plan):
    return {k: v for k, v in plan.items() if k not in ("out", "samples", "registros", "enmiendas")}


# Enmiendas durante la captura: cambios del criterio de aborto decididos después de inscribir, con fecha y
# motivo. No forman parte de la huella (el registro se reanuda) pero quedan en `meta.params` y se aplican
# en orden sobre "aborto". Solo pueden tocar el aborto: las reglas de validez de las ventanas no se enmiendan.
CLAVES_ENMIENDA = {"fecha", "motivo", "aborto"}


def umbrales_aborto(plan):
    umbrales = dict(plan.get("aborto") or {})
    for e in plan.get("enmiendas") or []:
        umbrales.update(e.get("aborto") or {})
    return umbrales or None


def huella_plan(plan):
    """sha256 del plan canónico, sin las rutas de salida ni las enmiendas."""
    texto = json.dumps(_sin_rutas(plan), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(texto.encode()).hexdigest()


def niveles_de(plan):
    return {n["nombre"]: n for n in plan.get("niveles") or []}


def validar_plan(plan):
    """Errores de forma del plan; lista vacía si se puede ejecutar."""
    errores = []
    for e in plan.get("enmiendas") or []:
        if set(e) - CLAVES_ENMIENDA or not e.get("fecha") or not e.get("motivo"):
            errores.append(f"enmienda con claves {sorted(e)}: solo fecha, motivo y aborto, con fecha y motivo")
        elif set(e.get("aborto") or {}) - set(ABORTO):
            errores.append(f"enmienda con umbrales de aborto desconocidos: {sorted(set(e['aborto']) - set(ABORTO))}")
    brazos = plan.get("brazos") or {}
    copias = plan.get("copias") or {}
    if len(brazos) < 1:
        errores.append("sin brazos")
    for nombre, brazo in brazos.items():
        if "imagenes" in brazo and "copia" not in brazo:
            if not brazo["imagenes"]:
                errores.append(f"brazo {nombre}: imágenes vacías")
        elif brazo.get("copia") not in copias:
            errores.append(f"brazo {nombre}: copia {brazo.get('copia')} no declarada")
        for b in brazo.get("banderas") or []:
            for clave in ("servicio", "puerto", "ruta", "cuerpo"):
                if clave not in b:
                    errores.append(f"brazo {nombre}: bandera sin {clave}")
        if "ausentes" in brazo and not (isinstance(brazo["ausentes"], list) and all(isinstance(x, str) for x in brazo["ausentes"])):
            errores.append(f"brazo {nombre}: ausentes debe ser una lista de servicios")
    niveles = niveles_de(plan)
    for nombre, nivel in niveles.items():
        if nivel.get("sin_carga"):
            continue
        if not nivel.get("tasa") or nivel["tasa"] <= 0:
            errores.append(f"nivel {nombre}: tasa no positiva")
    if plan.get("regla_generador", REGLA_GENERADOR) not in REGLAS_GENERADOR:
        errores.append(f"regla_generador {plan.get('regla_generador')!r}: debe ser una de {', '.join(REGLAS_GENERADOR)}")
    if plan.get("reglas_e0") is not None:
        e0 = parametros_e0(plan) or {}
        desconocidas = sorted(set(plan["reglas_e0"]) - set(REGLAS_E0))
        if desconocidas:
            errores.append(f"reglas_e0: claves desconocidas {desconocidas}")
        if e0.get("ref_nucleos") is None:
            errores.append("reglas_e0: falta ref_nucleos (CPU de la copia en reposo)")
        reposo_s = dict(VENTANA, **(plan.get("ventana") or {}))["reposo_s"]
        if e0.get("media_reposo_s", 0) > reposo_s:
            errores.append(f"reglas_e0: media_reposo_s {e0.get('media_reposo_s')} mayor que el reposo previo de {reposo_s} s")
    opcion = plan.get("calentar_copia_entrante")
    if opcion is not None and not isinstance(opcion, bool) and not (isinstance(opcion, dict) and float(opcion.get("segundos", 120)) > 0):
        errores.append("calentar_copia_entrante: se espera true o {\"segundos\": S} con S > 0")
    errores += errores_contadores(plan)
    errores += sistemas.errores(plan)
    for nombre, nivel in niveles.items():
        if nivel.get("sin_carga") and nivel.get("tasa"):
            errores.append(f"nivel {nombre}: sin_carga con tasa {nivel['tasa']}")
    tipos = {"precondiciones", "calentar", "reposo", "banderas", "datos", "comprobacion", "trazado", "censo",
             "calibracion", "bloques", "ventana", "aplicar"}
    ids = set()
    for i, paso in enumerate(plan.get("pasos") or []):
        sid = paso.get("id") or f"s{i}"
        if sid in ids:
            errores.append(f"paso repetido: {sid}")
        ids.add(sid)
        if paso.get("tipo") not in tipos:
            errores.append(f"paso {sid}: tipo {paso.get('tipo')} desconocido")
        if paso.get("tipo") in ("bloques", "ventana"):
            for n in paso.get("niveles") or [paso.get("nivel")]:
                if n not in niveles:
                    errores.append(f"paso {sid}: nivel {n} no declarado")
        if paso.get("tipo") == "bloques":
            usados = paso.get("brazos") or list(brazos)
            if any(b not in brazos for b in usados):
                errores.append(f"paso {sid}: brazo no declarado")
            if paso.get("diseno") == "abba" and len(usados) != 2:
                errores.append(f"paso {sid}: ABBA exige dos brazos")
        if paso.get("tipo") == "bloques" and not (1 <= paso.get("primero", 1) <= paso.get("ultimo", paso.get("bloques", 0)) <= paso.get("bloques", 0)):
            errores.append(f"paso {sid}: primero/último fuera de 1..{paso.get('bloques')}")
        if paso.get("tipo") == "censo" and paso.get("silencio"):
            if not (niveles.get(paso["silencio"]) or {}).get("sin_carga"):
                errores.append(f"paso {sid}: el silencio {paso['silencio']} no es un nivel sin carga declarado")
            if paso.get("brazo") is not None and paso["brazo"] not in brazos:
                errores.append(f"paso {sid}: brazo {paso['brazo']} no declarado")
        if paso.get("tipo") == "ventana" and paso.get("brazo") not in brazos:
            errores.append(f"paso {sid}: brazo {paso.get('brazo')} no declarado")
        if paso.get("tipo") == "aplicar" and not isinstance(paso.get("overlays"), list):
            errores.append(f"paso {sid}: aplicar sin lista de overlays")
        if paso.get("tipo") == "aplicar" and paso.get("replicas") is not None and not (isinstance(paso["replicas"], int) and paso["replicas"] >= 0):
            errores.append(f"paso {sid}: réplicas no es un entero no negativo")
        if paso.get("tipo") == "censo" and paso.get("copia") not in copias:
            errores.append(f"paso {sid}: copia {paso.get('copia')} no declarada")
    return errores


# Validez, bloques y aborto (puras) ------------------------------------------------------------

def regla_de(fila, regla=None):
    """La regla del generador que decide sobre la fila: la dada, la que la fila registra o la vigente."""
    return regla or ((fila.get("generator") or {}).get("regla_decide")) or REGLA_GENERADOR


def generador_falla(fila, regla=None):
    """Por qué el generador invalida la ventana con la regla dada (`"razon"` o `"emision"`), o None.

    Con `"razon"`, la vigente: `generator.sustained` (razón lograda/pedida ≥ 0,97 y retraso p99 ≤ 50 ms).
    Con `"emision"`, `generator.regla_emision`, que no depende del sorteo de Poisson; una ventana sin carga
    no tiene llegadas y la cumple, y una fila con carga que no la trae falla. Un aborto falla con las dos.
    """
    regla = regla_de(fila, regla)
    if regla not in REGLAS_GENERADOR:
        raise ValueError(f"regla del generador desconocida: {regla}")
    gen = fila.get("generator") or {}
    if gen.get("aborted"):
        return f"generador: abortado ({gen['aborted']})"
    if regla == "razon":
        if not gen.get("sustained"):
            return f"generador: no sostuvo la tasa (razón {gen.get('rate_ratio')}, retraso p99 {gen.get('start_delay_p99_s')})"
        return None
    if fila.get("idle_level"):
        return None
    emision = gen.get("regla_emision")
    if not isinstance(emision, dict):
        return "generador: la fila no trae la regla de emisión"
    if not emision.get("ok"):
        return (f"generador: no cumplió la regla de emisión (emitidas {emision.get('emitidas')} de {emision.get('programadas')}, "
                f"completadas {emision.get('completadas')}, retraso p99 {emision.get('retraso_p99_s')}; "
                f"razón lograda/pedida {gen.get('rate_ratio')})")
    return None


def pasa_capacidad(fila, regla=None, latencia_p95_max_s=CAPACIDAD_LATENCIA_P95_S):
    """Criterio de «pasa» de la escalera de capacidad (protocoloE0.md, parte A): el generador cumple la
    regla dada, ningún viaje con error y la latencia p95 del viaje ≤ 1 s."""
    viajes = fila.get("journeys") or {}
    p95 = viajes.get("journey_latency_p95_s")
    return (generador_falla(fila, regla) is None and not viajes.get("errors_total")
            and p95 is not None and p95 <= latencia_p95_max_s)


def capacidad_escalera(filas, regla=None, latencia_p95_max_s=CAPACIDAD_LATENCIA_P95_S):
    """Capacidad C de una escalera: la mayor tasa que pasa por debajo de la menor que falla (incluidos los
    pasos de refinamiento); None si no pasa ninguna. Las filas sin tasa (sin carga) no cuentan."""
    con_tasa = [f for f in filas if f.get("rate")]
    fallan = [f["rate"] for f in con_tasa if not pasa_capacidad(f, regla, latencia_p95_max_s)]
    techo = min(fallan) if fallan else float("inf")
    pasan = [f["rate"] for f in con_tasa if f["rate"] < techo and pasa_capacidad(f, regla, latencia_p95_max_s)]
    return max(pasan) if pasan else None


def razones_ventana(fila, esperado=None, freq_ref_khz=None, perfil=None, regla_generador=None):
    """Reglas de validez de una ventana. Lista vacía: válida.

    Las reglas del sistema (reposo previo, pedidos y estrangulamiento) son las que declara su perfil
    (`sistemas.py`); sin perfil, las de Sock Shop. Las demás son generales. La del generador es la dada,
    la que registra la fila (`generator.regla_decide`) o, si no, la vigente (`"razon"`).
    """
    esperado = esperado or {}
    perfil = perfil or sistemas.PERFILES[sistemas.POR_OMISION]
    reglas = perfil.get("reglas") or ()
    razones = []
    host = fila.get("host") or {}
    if host.get("n", 0) == 0:
        return ["host: sin muestras"]
    if not host.get("on_ac_throughout", True):
        razones.append("cargador: desconectado durante la ventana")
    if esperado.get("no_turbo") is not None and host.get("no_turbo") != [esperado["no_turbo"]]:
        razones.append(f"no_turbo: {host.get('no_turbo')}")
    if esperado.get("epp") is not None and host.get("epp") != esperado["epp"]:
        razones.append(f"epp: {host.get('epp')}")
    if host.get("pkg_temp_max_c") is not None and host["pkg_temp_max_c"] > esperado.get("temp_max_c", TEMP_MAX_C):
        razones.append(f"temperatura: {host['pkg_temp_max_c']} C")
    # Sin carga, los núcleos ociosos bajan la frecuencia media del anfitrión (en S1, un 10–11 % por debajo de la
    # referencia de E0, medida con carga): con "frecuencia_sin_carga": false en `estado_esperado`, la regla de
    # frecuencia no se aplica a las ventanas sin carga. Sin esa clave se aplica como siempre.
    sin_carga_exenta = fila.get("idle_level") and esperado.get("frecuencia_sin_carga") is False
    # La frecuencia media del anfitrión sigue a su ocupación: si los brazos difieren en CPU (S4), el brazo que
    # ahorra queda más abajo y la tolerancia general lo invalidaría por el propio efecto. Con
    # "tolerancia_frecuencia" en `estado_esperado` rige la del plan; sin ella, la general.
    tolerancia = esperado.get("tolerancia_frecuencia", TOLERANCIA_FRECUENCIA)
    if freq_ref_khz and host.get("freq_mean_khz") is not None and not sin_carga_exenta:
        deriva = abs(host["freq_mean_khz"] - freq_ref_khz) / freq_ref_khz
        if deriva > tolerancia:
            razones.append(f"frecuencia: {deriva:.1%} de la referencia")
    razones += (fila.get("memory") or {}).get("reasons") or []
    previo = perfil.get("reposo_previo") or {}
    if isinstance(fila.get("reposo_e0"), dict):
        razones += fila["reposo_e0"].get("razones") or []
    elif "reposo_previo" in reglas or "rabbitmq_reposo" in reglas:
        idle = fila.get(previo.get("campo", "rabbit_idle_cores"))
        if idle is None or idle >= previo.get("umbral_nucleos", RABBIT_REPOSO_NUCLEOS):
            razones.append(f"{previo.get('servicio', 'rabbitmq')}_reposo: {idle} núcleos antes de abrir")
    # Sin carga, las dos copias están en reposo y la proporción entre ellas ronda el 100 %: la regla relativa no
    # dice nada. Con "espera_sin_carga_nucleos" en `estado_esperado`, en las ventanas sin carga rige un tope
    # absoluto para la copia en espera (núcleos medios durante la ventana); sin esa clave, la relativa como siempre.
    tope_espera = esperado.get("espera_sin_carga_nucleos") if fila.get("idle_level") else None
    ratio = fila.get("standby_ratio")
    if tope_espera is not None:
        nucleos = fila.get("standby_cores")
        if nucleos is None or nucleos > tope_espera:
            razones.append(f"copia en espera: {nucleos} núcleos (tope sin carga {tope_espera})")
    elif ratio is not None and ratio > ESPERA_COPIA_MAX:
        razones.append(f"copia en espera: {ratio:.1%} de la activa")
    if not (fila.get("drain") or {}).get("ok"):
        razones.append("drenaje: no se alcanzó")
    for problema in fila.get("restart_problems") or []:
        razones.append(f"reinicio: {problema}")
    for pod in fila.get("missing_pods") or []:
        razones.append(f"reinicio: el pod {pod} desapareció")
    if "pedidos" in reglas:
        campo = (perfil.get("pedidos") or {}).get("campo", "orders_db")
        db = fila.get(campo) or {}
        if not db.get("active_ok"):
            razones.append(f"{campo}: {db}")
    motivo_generador = generador_falla(fila, regla_generador)
    if motivo_generador:
        razones.append(motivo_generador)
    if (fila.get("journeys") or {}).get("errors_total"):
        razones.append(f"errores: {fila['journeys']['errors_total']} viajes no admitidos")
    confinamiento = fila.get("confinement")
    if confinamiento is not None and not confinamiento.get("ok"):
        razones.append(f"confinamiento: {confinamiento.get('fallos')}")
    flags = fila.get("flags")
    if flags is not None and not flags.get("ok", True):
        razones.append(f"banderas: {flags}")
    if "estrangulamiento" in reglas and fila.get("throttled"):
        razones.append(f"estrangulamiento: nr_throttled > 0 en {fila['throttled']}")
    if (fila.get("ausentes") or {}).get("presentes"):
        razones.append(f"ausencia: corren {fila['ausentes']['presentes']}, que el brazo declara ausentes")
    razones += (fila.get("structural") or {}).get("razones") or []
    sin_respuesta = fila.get("pasos_sin_respuesta")
    if isinstance(sin_respuesta, dict):
        if sin_respuesta.get("error"):
            razones.append(f"pasos sin respuesta: no se pudo leer el registro del generador ({sin_respuesta['error']})")
        elif sin_respuesta.get("viajes"):
            razones.append(f"pasos sin respuesta: {sin_respuesta['viajes']} viajes con {sin_respuesta['pasos']} pasos sin estado HTTP")
    return razones


# Contadores estructurales por ventana (puras) ---------------------------------------------------
#
# El plan puede declarar en "contadores" lecturas que se toman justo antes de abrir la ventana y
# justo después de cerrarla, fuera de los bordes de CPU, y cuya diferencia queda en la fila de la
# ventana como evidencia de que el brazo hizo lo que declara (llamadas, consultas, aciertos). Los
# denominadores (por segundo, por pedido) se ajustan al intervalo real entre lecturas
# (`normalizacion`):
#
#   {"nombre": "user_peticiones", "tipo": "prometheus", "servicio": "user", "puerto": 80,
#    "ruta": "/metrics", "metrica": "request_duration_seconds_count", "agrupar": ["method", "route"],
#    "excluir": ["health", "metrics", "admin"]}
#   {"nombre": "cache", "tipo": "json", "servicio": "front-end", "puerto": 8090,
#    "ruta": "/admin/estado", "claves": ["aciertos", "fallos"]}
#   {"nombre": "user_db", "tipo": "orden", "orden": ["kubectl", "-n", "{ns}", "exec", ...]}
#
# "prometheus" suma la métrica por los valores de las etiquetas de "agrupar" (unidos por un
# espacio) y descarta las claves que contienen alguna cadena de "excluir"; "json" toma las claves
# (rutas con puntos) de la respuesta; "orden" ejecuta la orden ({ns} se sustituye por la copia) y
# lee un objeto JSON en la última línea. En los tres casos se suman los pods del servicio y se
# aplanan los números a {clave: valor}. Cada brazo puede declarar en "contadores_esperados" lo que
# la diferencia debe valer, por pedido, por segundo o en total, con una tolerancia absoluta:
#
#   {"clave": "cache.aciertos", "por": "pedido", "valor": 1.0, "tolerancia": 0.05}
#   {"clave": "user_tx.valor", "por": "pedido", "minimo": 66423}
#   {"clave": "seguimiento.avisos_recibidos", "por": "pedido", "valor": 1.0, "tolerancia": 0.05, "niveles": ["L40"]}
#
# Un esperado con "niveles" solo se comprueba en esos niveles.
# "orden" acepta también un número solo en la última línea ({"valor": n}).
# Una lectura fallida o un valor fuera de tolerancia invalida la ventana (regla «manipulación»),
# salvo que el contador se declare con "obligatorio": false.

TIPOS_CONTADOR = {"prometheus": ("servicio", "puerto", "ruta", "metrica"), "json": ("servicio", "puerto", "ruta", "claves"),
                  "orden": ("orden",)}
BASES_ESPERADO = ("pedido", "segundo", "total")


def errores_contadores(plan):
    errores, nombres = [], set()
    for i, decl in enumerate(plan.get("contadores") or []):
        nombre = decl.get("nombre") or f"#{i}"
        if nombre in nombres:
            errores.append(f"contador repetido: {nombre}")
        nombres.add(nombre)
        if "." in nombre:
            errores.append(f"contador {nombre}: el nombre no puede llevar puntos")
        tipo = decl.get("tipo")
        if tipo not in TIPOS_CONTADOR:
            errores.append(f"contador {nombre}: tipo {tipo} desconocido")
            continue
        for clave in TIPOS_CONTADOR[tipo]:
            if clave not in decl:
                errores.append(f"contador {nombre}: sin {clave}")
    for nombre_brazo, brazo in (plan.get("brazos") or {}).items():
        for e in brazo.get("contadores_esperados") or []:
            contador = str(e.get("clave", "")).split(".", 1)[0]
            if contador not in nombres:
                errores.append(f"brazo {nombre_brazo}: esperado sobre el contador {contador} no declarado")
            if e.get("por", "pedido") not in BASES_ESPERADO:
                errores.append(f"brazo {nombre_brazo}: esperado por {e.get('por')} desconocido")
            if any(n not in niveles_de(plan) for n in e.get("niveles") or []):
                errores.append(f"brazo {nombre_brazo}: esperado en un nivel no declarado")
            if "valor" not in e and "minimo" not in e and "maximo" not in e:
                errores.append(f"brazo {nombre_brazo}: esperado sin valor, mínimo ni máximo")
    return errores


def aplanar(valor, prefijo=""):
    """{ruta.con.puntos: número} de un objeto JSON; ignora lo que no es numérico (y los booleanos)."""
    out = {}
    if isinstance(valor, bool):
        return out
    if isinstance(valor, (int, float)):
        out[prefijo or "valor"] = valor
    elif isinstance(valor, dict):
        for k, v in valor.items():
            out.update(aplanar(v, f"{prefijo}.{k}" if prefijo else str(k)))
    return out


def extraer_json(texto, claves):
    """Números de las claves declaradas (rutas con puntos; una clave que es un objeto se aplana)."""
    datos = json.loads(texto)
    out = {}
    for clave in claves:
        valor = datos
        for parte in clave.split("."):
            if not isinstance(valor, dict) or parte not in valor:
                raise KeyError(f"falta la clave {clave}")
            valor = valor[parte]
        out.update(aplanar(valor, clave))
    return out


def _etiquetas_prometheus(texto):
    out, i = {}, 0
    while i < len(texto):
        igual = texto.find("=", i)
        if igual < 0:
            break
        nombre = texto[i:igual].strip().lstrip(",").strip()
        j, valor = igual + 2, []
        while j < len(texto) and texto[j] != '"':
            if texto[j] == "\\" and j + 1 < len(texto):
                j += 1
            valor.append(texto[j])
            j += 1
        out[nombre] = "".join(valor)
        i = j + 1
    return out


def parse_prometheus(texto, metrica, agrupar=(), excluir=()):
    """{clave: suma} de las series de `metrica`; la clave une los valores de `agrupar` con un espacio.

    Se descartan las series con alguna etiqueta cuyo valor contiene una cadena de `excluir`.
    """
    out = {}
    for linea in texto.splitlines():
        if linea.startswith("#") or not linea.startswith(metrica):
            continue
        resto = linea[len(metrica):]
        if resto.startswith("{"):
            cierre = resto.rfind("}")
            etiquetas, valor = _etiquetas_prometheus(resto[1:cierre]), resto[cierre + 1:]
        elif resto.startswith(" "):
            etiquetas, valor = {}, resto
        else:
            continue  # otra métrica con el mismo prefijo
        clave = " ".join(etiquetas.get(e, "") for e in agrupar) if agrupar else "total"
        if any(x in v for x in excluir for v in etiquetas.values()):
            continue
        try:
            numero = float(valor.split()[0])
        except (IndexError, ValueError):
            continue
        out[clave] = out.get(clave, 0.0) + numero
    return out


def ultima_linea_json(texto):
    """Números del último objeto JSON de la salida, o {"valor": n} si la última línea es un número."""
    lineas = [x.strip() for x in texto.strip().splitlines() if x.strip()]
    for linea in reversed(lineas):
        if linea.startswith("{"):
            return aplanar(json.loads(linea))
    if lineas:
        try:
            return {"valor": _numero(float(lineas[-1]))}
        except ValueError:
            pass
    raise ValueError("la orden no devolvió un objeto JSON ni un número")


def sumar(lecturas):
    out = {}
    for lectura in lecturas:
        for k, v in lectura.items():
            out[k] = out.get(k, 0) + v
    return out


def _numero(x):
    return int(x) if isinstance(x, float) and x.is_integer() else round(x, 6) if isinstance(x, float) else x


def diferencias_contadores(antes, despues, pedidos, segundos):
    """{contador: {"delta", "por_pedido", "por_segundo"}} de dos lecturas {contador: {clave: valor}}."""
    out = {}
    for nombre in sorted(set(antes) & set(despues)):
        a, d = antes[nombre], despues[nombre]
        delta = {k: _numero(d.get(k, 0) - a.get(k, 0)) for k in sorted(set(a) | set(d))}
        out[nombre] = {
            "delta": delta,
            "por_pedido": {k: round(v / pedidos, 6) for k, v in delta.items()} if pedidos else None,
            "por_segundo": {k: round(v / segundos, 6) for k, v in delta.items()} if segundos else None,
        }
    return out


def esperados_del_nivel(brazo, nivel):
    """Los esperados del brazo que valen en el nivel (los que no declaran "niveles" valen en todos)."""
    return [e for e in brazo.get("contadores_esperados") or [] if not e.get("niveles") or nivel in e["niveles"]]


def razones_manipulacion(estructural, esperados, obligatorios=None):
    """Razones de invalidez por contadores: lecturas fallidas (obligatorias) y valores fuera de tolerancia."""
    razones = []
    obligatorios = set(obligatorios if obligatorios is not None else (estructural.get("errores") or {}))
    for nombre, error in sorted((estructural.get("errores") or {}).items()):
        if nombre in obligatorios:
            razones.append(f"manipulación: el contador {nombre} no se pudo leer ({error})")
    difs = estructural.get("diferencias") or {}
    for e in esperados or []:
        contador, _, clave = e["clave"].partition(".")
        if contador not in difs:
            continue  # ya cuenta como lectura fallida si era obligatorio
        base = e.get("por", "pedido")
        tabla = difs[contador]["delta" if base == "total" else f"por_{base}"]
        if tabla is None:
            razones.append(f"manipulación: {e['clave']} por {base} sin denominador")
            continue
        valor = tabla.get(clave, 0)
        if "valor" in e and abs(valor - e["valor"]) > e.get("tolerancia", 0):
            razones.append(f"manipulación: {e['clave']} = {valor} por {base}, se declara {e['valor']} ± {e.get('tolerancia', 0)}")
        if "minimo" in e and valor < e["minimo"]:
            razones.append(f"manipulación: {e['clave']} = {valor} por {base}, se declara al menos {e['minimo']}")
        if "maximo" in e and valor > e["maximo"]:
            razones.append(f"manipulación: {e['clave']} = {valor} por {base}, se declara a lo sumo {e['maximo']}")
    return razones


def bloque_completo(filas, brazos, diseno):
    """True si el bloque tiene todas sus ventanas válidas (2 por brazo en abba, 1 en williams)."""
    por_brazo = {}
    for fila in filas:
        if fila.get("valid"):
            por_brazo[fila["arm"]] = por_brazo.get(fila["arm"], 0) + 1
    necesarias = 2 if diseno == "abba" else 1
    return all(por_brazo.get(b, 0) == necesarias for b in brazos)


def motivo_aborto(ventanas, bloques_hechos, bloques_planeados, completos, umbrales=None, regla_generador=None):
    """Criterio de aborto de la campaña, o None. `ventanas`: filas en orden de ejecución. El fallo del
    generador se juzga con la regla dada o, si no, con la que registra cada fila (`generador_falla`)."""
    u = dict(ABORTO, **(umbrales or {}))
    medidas = [v for v in ventanas if v.get("block") is not None]
    seguidos = 0
    for v in medidas:
        seguidos = seguidos + 1 if generador_falla(v, regla_generador) else 0
        if seguidos >= u["generador_fallos_seguidos"]:
            if regla_de(v, regla_generador) == "emision":
                return f"el generador no cumplió la regla de emisión en {seguidos} ventanas seguidas"
            return f"el generador no sostuvo la tasa en {seguidos} ventanas seguidas"
    if len(medidas) >= u["invalidas_min_ventanas"]:
        invalidas = sum(1 for v in medidas if not v.get("valid")) / len(medidas)
        if invalidas > u["invalidas_max_frac"]:
            return f"{invalidas:.0%} de ventanas inválidas (máximo {u['invalidas_max_frac']:.0%})"
    # «A mitad del plan» solo tiene sentido con un plan de varios bloques.
    if bloques_planeados >= 4 and bloques_hechos >= bloques_planeados / 2:
        frac = completos / bloques_hechos
        if frac < u["completos_min_frac_mitad"]:
            return f"a mitad del plan solo el {frac:.0%} de los bloques está completo"
    return None


# Clúster ----------------------------------------------------------------------------------------

def leer_rapl(root="/"):
    """Como `lectores_host.read_rapl`, pero salta las subzonas sin permiso de lectura.

    En este anfitrión solo `intel-rapl:0` (package) y `intel-rapl:0:0` (core) son legibles; uncore
    y dram exigen `sudo chmod a+r` sobre su `energy_uj`. Las que faltan se listan en "ilegibles".
    """
    base = Path(root) / RAPL_PACKAGE
    fila = {"package": int((base / "energy_uj").read_text()), "range": {"package": int((base / "max_energy_range_uj").read_text())}}
    ilegibles = []
    for sub in sorted(base.parent.glob("intel-rapl:0:*")):
        nombre = (sub / "name").read_text().strip()
        try:
            fila[nombre] = int((sub / "energy_uj").read_text())
            fila["range"][nombre] = int((sub / "max_energy_range_uj").read_text())
        except OSError:
            ilegibles.append(nombre)
    if ilegibles:
        fila["range"]["_ilegibles"] = ilegibles
    return fila



def _run(cmd, stdin=None, timeout=600):
    return subprocess.run(cmd, input=stdin, capture_output=True, text=True, check=True, timeout=timeout).stdout


def _json(*args):
    return json.loads(_run(["kubectl", *args, "-o", "json"]))


class Cluster:
    """Pods de las copias del plan: cgroups, perf y memoria, con la interfaz de `campana2.Cluster`."""

    def __init__(self, copias, eventos=("cycles", "instructions", "ref_cycles"), etiquetas=("name",)):
        self.copias = list(copias)
        self.etiquetas = tuple(etiquetas)
        self.ids = c2.node_ids()
        self.paths = {}
        self.info = {}
        self.eventos = eventos
        self.perf = None
        self.memoria = None

    def refresh(self):
        paths = {}
        info = {}
        for ns in self.copias:
            filas = {}
            for pod in _json("-n", ns, "get", "pods")["items"]:
                if pod["status"].get("phase") != "Running" or pod["metadata"].get("deletionTimestamp"):
                    continue
                nodo = pod["spec"].get("nodeName")
                ruta = find_pod_cgroup(self.ids[nodo], pod["metadata"]["uid"])
                if ruta is None:
                    raise RuntimeError(f"sin cgroup para {ns}/{pod['metadata']['name']}")
                servicio = sistemas.servicio_de_etiquetas(pod["metadata"].get("labels"), self.etiquetas)
                filas[pod["metadata"]["name"]] = {"service": servicio, "path": ruta, "node": nodo,
                                                  "ip": pod["status"].get("podIP"),
                                                  "images": sorted(c["image"] for c in pod["spec"]["containers"])}
                info[f"{ns}/{pod['metadata']['name']}"] = dict(cap.info_pod(pod, ruta), servicio=servicio)
            paths[ns] = filas
        self.paths = paths
        self.info = info
        planos = {f"{ns}/{n}": {"servicio": i["service"], "ruta": i["path"].parent, "ns": ns}
                  for ns, filas in paths.items() for n, i in filas.items()}
        if self.perf is None:
            self.perf = perf.ContadoresPods(planos, eventos=self.eventos)
        else:
            self.perf.actualizar(planos)
        if self.memoria is None:
            self.memoria = mem.MemoriaCluster(planos, self.ids)
        else:
            self.memoria.actualizar(planos)

    def pods(self):
        out = {}
        for ns, filas in self.paths.items():
            out[ns] = {}
            for pod, info in filas.items():
                try:
                    completo = cap.leer_cpu_stat(info["path"])
                except OSError:
                    continue
                completo.setdefault("nr_throttled", 0)
                completo.setdefault("throttled_usec", 0)
                out[ns][pod] = {"service": info["service"], **completo}
        return out

    def snapshot(self):
        t = time.time()
        pods = self.pods()
        nodos_stat = {n: cap.leer_cpu_stat(node_cgroup(i)) for n, i in self.ids.items()}
        rapl = leer_rapl()
        proc_texto = Path("/proc/stat").read_text()
        return {"t": t, "t_end_read": time.time(), "pods": pods, "nodes": {n: x["usage_usec"] for n, x in nodos_stat.items()},
                "rapl": rapl, "proc": parse_proc_stat(proc_texto), "por_cpu": conf.parse_stat_por_cpu(proc_texto),
                "cpu_stat": {f"{ns}/{pod}": {k: v for k, v in x.items() if k != "service"} for ns, filas in pods.items() for pod, x in filas.items()},
                "nodes_cpu_stat": nodos_stat}

    def usos(self, ns, servicio=None):
        """{pod: usage_usec} de los pods conocidos de la copia (o de un servicio) cuyo cgroup sigue existiendo.

        Un pod retirado durante la ventana o el drenaje (escalado, reinicio) deja de aparecer en lugar de
        hacer fallar la lectura; las tasas se calculan con `tasa_pods`, sobre los pods presentes en las dos
        lecturas, para que su desaparición no se lea como un consumo negativo de la copia.
        """
        out = {}
        for pod, info in self.paths[ns].items():
            if servicio is not None and info["service"] != servicio:
                continue
            try:
                out[pod] = read_cpu_stat(info["path"])["usage_usec"]
            except OSError:
                continue
        return out

    def faltan(self, ns):
        """Pods conocidos de la copia cuyo cgroup ya no existe."""
        return sorted(pod for pod, info in self.paths[ns].items() if not Path(info["path"]).exists())

    def namespace_usage(self, ns):
        return sum(self.usos(ns).values())

    def service_usage(self, ns, servicio):
        return sum(self.usos(ns, servicio).values())

    def pod_of(self, ns, servicio):
        for info in self.paths[ns].values():
            if info["service"] == servicio:
                return info
        raise RuntimeError(f"{servicio} no está en {ns}")

    def imagenes(self, ns):
        out = {}
        for info in self.paths[ns].values():
            out.setdefault(info["service"], sorted(set(out.get(info["service"], [])) | set(info["images"])))
        return out

    def cerrar(self):
        if self.perf is not None:
            self.perf.cerrar()


def estado_pods(namespaces):
    out = {}
    for ns in namespaces:
        for pod in _json("-n", ns, "get", "pods")["items"]:
            estados = pod["status"].get("containerStatuses") or []
            reinicios = sum(s.get("restartCount", 0) for s in estados)
            oom = any(((s.get("lastState") or {}).get("terminated") or {}).get("reason") == "OOMKilled"
                      or ((s.get("state") or {}).get("terminated") or {}).get("reason") == "OOMKilled" for s in estados)
            out[f"{ns}/{pod['metadata']['name']}"] = {"restarts": reinicios, "oom": oom}
    return out


def _curl(cluster, ns, servicio, puerto, ruta, metodo="GET", cuerpo=None):
    """HTTP a cada pod del servicio desde su nodo (sin port-forward). Devuelve {pod: texto}."""
    out = {}
    for pod, info in cluster.paths[ns].items():
        if info["service"] != servicio:
            continue
        cmd = ["docker", "exec", info["node"], "curl", "-s", "-m", "10", "-X", metodo]
        if cuerpo is not None:
            cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(cuerpo)]
        cmd.append(f"http://{info['ip']}:{puerto}{ruta}")
        out[pod] = _run(cmd, timeout=30)
    return out


def leer_contadores(cluster, ns, declaraciones):
    """Una lectura de los contadores del plan: {"t_inicio", "t_fin", "valores", "errores"}."""
    t0 = time.time()
    valores, errores = {}, {}
    for decl in declaraciones:
        nombre = decl["nombre"]
        try:
            if decl["tipo"] == "orden":
                orden = [x.replace("{ns}", ns) for x in decl["orden"]]
                valores[nombre] = ultima_linea_json(_run(orden, timeout=decl.get("timeout", 60)))
                continue
            textos = _curl(cluster, ns, decl["servicio"], decl["puerto"], decl["ruta"])
            if not textos:
                raise RuntimeError(f"sin pods de {decl['servicio']}")
            if decl["tipo"] == "prometheus":
                partes = [parse_prometheus(t, decl["metrica"], decl.get("agrupar") or (), decl.get("excluir") or ())
                          for t in textos.values()]
            else:
                partes = [extraer_json(t, decl["claves"]) for t in textos.values()]
            valores[nombre] = sumar(partes)
        except (subprocess.SubprocessError, OSError, ValueError, KeyError, RuntimeError) as exc:
            errores[nombre] = str(exc)[-300:]
    return {"t_inicio": round(t0, 3), "t_fin": round(time.time(), 3), "valores": valores, "errores": errores}


def normalizacion(antes, despues, pedidos, t_abre=None, t_cierre=None):
    """Denominadores de las diferencias: segundos entre lecturas y pedidos equivalentes.

    Las lecturas se toman fuera de los bordes de CPU (la previa termina poco antes de abrir y la
    posterior empieza al cerrar), así que la diferencia cubre algo más que la ventana. Los segundos
    son los que separan los puntos medios de las dos lecturas; los pedidos de la ventana se escalan
    al intervalo en que el generador seguía lanzando viajes (desde la lectura previa hasta el cierre),
    con la tasa constante del nivel. Sin bordes, se usan los pedidos tal cual.
    """
    m0 = (antes["t_inicio"] + antes["t_fin"]) / 2
    m1 = (despues["t_inicio"] + despues["t_fin"]) / 2
    segundos = max(m1 - m0, 1e-9)
    if pedidos and t_abre is not None and t_cierre is not None and t_cierre > t_abre:
        pedidos = pedidos * (t_cierre - m0) / (t_cierre - t_abre)
    return {"segundos": round(segundos, 3), "pedidos_equivalentes": round(pedidos, 3) if pedidos else pedidos}


def contadores_ventana(antes, despues, declaraciones, esperados, pedidos, t_abre=None, t_cierre=None):
    """Registro "structural" de una ventana a partir de las dos lecturas."""
    norma = normalizacion(antes, despues, pedidos, t_abre, t_cierre)
    segundos, pedidos = norma["segundos"], norma["pedidos_equivalentes"]
    errores = {k: f"antes: {v}" for k, v in antes["errores"].items()}
    errores.update({k: f"después: {v}" for k, v in despues["errores"].items() if k not in errores})
    out = {
        "lecturas": {"antes": [antes["t_inicio"], antes["t_fin"]], "despues": [despues["t_inicio"], despues["t_fin"]]},
        "normalizacion": norma,
        "antes": antes["valores"],
        "despues": despues["valores"],
        "diferencias": diferencias_contadores(antes["valores"], despues["valores"], pedidos, segundos),
        "errores": errores,
    }
    obligatorios = [d["nombre"] for d in declaraciones if d.get("obligatorio", True)]
    out["razones"] = razones_manipulacion(out, esperados, obligatorios)
    return out


def copia_por_imagenes(imagenes_por_copia, esperadas):
    """La copia cuyas imágenes coinciden con las del brazo; error si ninguna o varias."""
    candidatas = [ns for ns, imgs in imagenes_por_copia.items()
                  if all(imgs.get(servicio) == imagen for servicio, imagen in esperadas.items())]
    if len(candidatas) != 1:
        raise RuntimeError(f"las imágenes {esperadas} corren en {candidatas or 'ninguna copia'}")
    return candidatas[0]


def imagenes_desplegadas(ns, servicios):
    out = {}
    for servicio in servicios:
        out[servicio] = _run(["kubectl", "-n", ns, "get", f"deploy/{servicio}", "-o",
                              "jsonpath={.spec.template.spec.containers[0].image}"]).strip()
    return out


def copia_de(run, brazo_nombre):
    """Copia en la que corre el brazo ahora: la declarada o la que corre sus imágenes."""
    brazo = run.plan["brazos"][brazo_nombre]
    if "copia" in brazo:
        return brazo["copia"]
    servicios = sorted(brazo["imagenes"])
    return copia_por_imagenes({ns: imagenes_desplegadas(ns, servicios) for ns in run.copias}, brazo["imagenes"])


def fijar_banderas(cluster, brazo, ns=None):
    """Aplica las banderas del brazo y comprueba su estado; {"ok", "respuestas"}."""
    banderas = brazo.get("banderas") or []
    if not banderas:
        return {"ok": True, "banderas": 0}
    respuestas, ok = [], True
    for b in banderas:
        r = _curl(cluster, ns or brazo["copia"], b["servicio"], b["puerto"], b["ruta"], b.get("metodo", "POST"), b["cuerpo"])
        fila = {"servicio": b["servicio"], "respuesta": r}
        if b.get("estado"):
            estado = _curl(cluster, ns or brazo["copia"], b["servicio"], b["puerto"], b["estado"])
            fila["estado"] = estado
            for texto in estado.values():
                try:
                    leido = json.loads(texto)
                except json.JSONDecodeError:
                    ok = False
                    continue
                if any(leido.get(k) != v for k, v in (b.get("esperado") or b["cuerpo"]).items()):
                    ok = False
        respuestas.append(fila)
    return {"ok": ok, "banderas": len(banderas), "respuestas": respuestas}


def frente(plan, ns):
    return f"http://{c2.node_ip(NODO_FRONTAL)}:{plan['copias'][ns]['nodeport']}"


def contar_pedidos(cluster, ns, perfil):
    """Pedidos admitidos según el sistema en la copia `ns`, con la fuente que declara el perfil.

    `orders_db` es la cuenta de `campana2.orders_count` (un error se propaga, como siempre). Con
    `admin_json`, la suma entre los pods del servicio del número en `camino`; None si la copia no
    tiene pods de ese servicio o alguno no responde.
    """
    decl = perfil.get("pedidos") or {}
    if decl.get("tipo") == "orders_db":
        return c2.orders_count(ns)
    if decl.get("tipo") == "admin_json":
        try:
            textos = _curl(cluster, ns, decl["servicio"], decl["puerto"], decl["ruta"])
            if not textos:
                return None
            return sum(sistemas.valor_en(json.loads(t), decl["camino"]) for t in textos.values())
        except (subprocess.SubprocessError, OSError, ValueError, KeyError, RuntimeError):
            return None
    return None


def fila_pedidos(perfil, antes, despues, ns, generador_201):
    """Registro de la regla «pedidos»: cuentas antes y después y si la de la copia activa cuadra."""
    decl = perfil.get("pedidos") or {}
    a, d = antes.get(ns), despues.get(ns)
    delta = d - a if a is not None and d is not None else None
    fila = {"before": antes, "after": despues, "active_delta": delta, "generator_201": generador_201,
            "active_ok": delta is not None and delta == generador_201}
    if decl.get("tipo") != "orders_db":
        fila = {"fuente": f"{decl.get('servicio')} {decl.get('ruta')} {'/'.join(decl.get('camino') or [])}", **fila}
    return fila


def objetos_json(texto):
    """Objetos de una salida con varios documentos JSON seguidos (`kubectl create --dry-run -o json`)."""
    decodificador, i, out = json.JSONDecoder(), 0, []
    while True:
        while i < len(texto) and texto[i].isspace():
            i += 1
        if i >= len(texto):
            return out
        objeto, i = decodificador.raw_decode(texto, i)
        out.extend(objeto.get("items") or [] if objeto.get("kind") == "List" else [objeto])


def a_podar(declarados, vivos, copias):
    """Objetos vivos que el overlay ya no declara y se pueden retirar: [(kind, ns, nombre)].

    Solo en el espacio de nombres del overlay, que debe ser uno y una copia del plan; solo de
    `KINDS_PODABLES`, y solo los creados con `kubectl apply` (con la anotación de la última
    configuración aplicada): nunca `kube-root-ca.crt`, la ServiceAccount `default` ni el espacio de
    nombres. Un overlay con objetos en varios espacios de nombres o fuera de las copias es un error.
    """
    espacios = {o["metadata"].get("namespace") for o in declarados if o.get("kind") != "Namespace"}
    if len(espacios) != 1 or None in espacios:
        raise RuntimeError(f"podar: el overlay declara objetos en {sorted(map(str, espacios))}; se exige un solo espacio de nombres")
    ns = espacios.pop()
    if ns not in copias:
        raise RuntimeError(f"podar: {ns} no es una copia del plan")
    nombres = {(o["kind"], o["metadata"]["name"]) for o in declarados}
    out = []
    for o in vivos:
        meta = o.get("metadata") or {}
        if o.get("kind") not in KINDS_PODABLES or meta.get("namespace") != ns:
            continue
        if "kubectl.kubernetes.io/last-applied-configuration" not in (meta.get("annotations") or {}):
            continue
        if (o["kind"], meta["name"]) not in nombres:
            out.append((o["kind"], ns, meta["name"]))
    return sorted(out)


def podar(overlay, copias):
    """Retira lo que el overlay ya no declara (véase `a_podar`); devuelve lo retirado."""
    declarados = objetos_json(_run(["kubectl", "create", "-k", str(overlay), "--dry-run=client", "-o", "json"]))
    ns = next((o["metadata"].get("namespace") for o in declarados if o.get("kind") != "Namespace"), None)
    vivos = _json("-n", ns, "get", "deploy,svc,sa,cm")["items"] if ns else []
    retirar = a_podar(declarados, vivos, copias)
    for kind, espacio, nombre in retirar:
        _run(["kubectl", "-n", espacio, "delete", kind.lower(), nombre, "--wait=true", "--timeout=300s"], timeout=360)
    return [f"{espacio}/{kind}/{nombre}" for kind, espacio, nombre in retirar]


def espacio_del_overlay(overlay, copias):
    """El espacio de nombres de un overlay, que debe ser uno y una copia del plan."""
    declarados = objetos_json(_run(["kubectl", "create", "-k", str(overlay), "--dry-run=client", "-o", "json"]))
    espacios = {o["metadata"].get("namespace") for o in declarados if o.get("kind") != "Namespace"}
    if len(espacios) != 1 or None in espacios or next(iter(espacios)) not in copias:
        raise RuntimeError(f"el overlay {overlay} declara objetos en {sorted(map(str, espacios))}, no en una sola copia del plan")
    return espacios.pop()


def escalar(overlay, copias, replicas):
    """Todos los Deployment de la copia del overlay a `replicas` (apply no cambia las réplicas que el
    manifiesto no declara: una copia escalada a cero sigue a cero tras aplicarla)."""
    ns = espacio_del_overlay(overlay, copias)
    _run(["kubectl", "-n", ns, "scale", "deploy", "--all", f"--replicas={int(replicas)}"])
    return ns


def presentes(cluster, ns, servicios):
    """Servicios de la lista que corren en la copia (pods o Deployment)."""
    if not servicios:
        return []
    corren = {i["service"] for i in (cluster.paths.get(ns) or {}).values()}
    try:
        despliegues = {n.split("/", 1)[-1] for n in _run(["kubectl", "-n", ns, "get", "deploy", "-o", "name"]).split()}
    except (subprocess.SubprocessError, OSError):
        despliegues = set()
    return sorted(s for s in servicios if s in corren or s in despliegues)


def filtrar_activos(servicios, replicas):
    """Los servicios de la lista con despliegue y al menos una réplica pedida (`replicas`: nombre -> réplicas)."""
    return [n for n in servicios if (replicas.get(n) or 0) > 0]


def servicios_activos(ns, servicios):
    """Servicios a los que esperar: un despliegue escalado a 0 por el overlay (p. ej. queue-master en S4) no responde."""
    salida = _run(["kubectl", "-n", ns, "get", "deploy", "-o",
                   "jsonpath={range .items[*]}{.metadata.name}={.spec.replicas}{\"\\n\"}{end}"])
    replicas = {}
    for linea in salida.split():
        nombre, _, n = linea.partition("=")
        replicas[nombre] = int(n) if n.isdigit() else 0
    return filtrar_activos(servicios, replicas)


def preparar_copia(perfil, ns):
    for accion in perfil.get("preparar_copia") or []:
        if accion == "redis_escrituras":
            c2.redis_writes(ns)


def asegurar_cuentas(plan, ns, n):
    if __package__ and "." in __package__:
        from . import carga_aislada
        from .cuentas import cuentas
    else:
        from entorno import carga_aislada
        from entorno.cuentas import cuentas

    previo = carga_aislada.FRONT
    carga_aislada.FRONT = frente(plan, ns)
    try:
        for fila in cuentas(n):
            carga_aislada.asegurar(fila)
    finally:
        carga_aislada.FRONT = previo


def ruta_repo(ruta):
    """Una ruta del plan: tal cual si es absoluta; si no, relativa a la raíz del repositorio."""
    ruta = Path(ruta)
    return ruta if ruta.is_absolute() else RAIZ / ruta


def lanzar_generador(base, tasa, duracion, semilla, inicio, cpus, ventana, registro, resumen, cuentas=None, retraso_max=None, claves=None,
                     generador=None, opciones=None):
    """El generador del plan (`generador_abierto.py` si no se nombra otro) como proceso aparte."""
    cmd = [sys.executable, str(ruta_repo(generador) if generador else GENERADOR), "--base", base, "--tasa", str(tasa), "--duracion", str(duracion),
           "--semilla", str(semilla), "--inicio", f"{inicio:.6f}", "--registro", str(registro), "--resumen", str(resumen)]
    if cpus:
        cmd += ["--cpus", ",".join(str(c) for c in cpus)]
    if ventana:
        cmd += ["--ventana", str(ventana[0]), str(ventana[1])]
    if cuentas:
        cmd += ["--cuentas", str(cuentas)]
    if retraso_max is not None:
        cmd += ["--retraso-max", str(retraso_max)]
    if claves:
        cmd += ["--claves", json.dumps(claves, sort_keys=True)]
    cmd += sistemas.opciones_cli(opciones or {})
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)


def _esperar_hasta(instante):
    while True:
        falta = instante - time.time()
        if falta <= 0:
            return
        time.sleep(min(falta, 0.2) if falta > 0.01 else falta)


def parametros_e0(plan):
    """Constantes de las reglas de E0 del plan (con las de omisión), o None si el plan no las activa."""
    if not plan.get("reglas_e0"):
        return None
    return dict(REGLAS_E0, **plan["reglas_e0"])


def umbral_e0(p):
    """T = máx(ref + margen; suelo) núcleos de la copia."""
    return max((p.get("ref_nucleos") or 0.0) + p["margen_nucleos"], p["suelo_nucleos"])


def razones_reposo_e0(media, maximo, mensajes, memorias, p):
    """Regla de reposo de E0: media de la copia ≤ T, ningún segundo por encima del tope, colas vacías al
    abrir y memoria de los servicios vigilados por debajo de su máximo. Lista vacía: cumple."""
    t = umbral_e0(p)
    razones = []
    if media is None:
        razones.append("reposo: sin lectura de la copia")
    elif media > t:
        razones.append(f"reposo: la copia gastó {media:.3f} núcleos en los últimos {p['media_reposo_s']} s (máximo {t:.3f})")
    if maximo is not None and maximo > p["tope_segundo_nucleos"]:
        razones.append(f"reposo: un segundo con {maximo:.3f} núcleos (máximo {p['tope_segundo_nucleos']})")
    if mensajes is None:
        razones.append("reposo: no se pudo leer la cola al abrir")
    elif mensajes > 0:
        razones.append(f"reposo: {mensajes} mensajes en cola al abrir")
    for servicio, mib in sorted((memorias or {}).items()):
        limite = (p.get("memoria_max_mib") or {}).get(servicio)
        if limite is not None and mib is not None and mib > limite:
            razones.append(f"reposo: {servicio} con {mib:.0f} MiB (máximo {limite})")
    return razones


def drenaje_e0_alcanzado(historia, p):
    """Regla de drenaje de E0 sobre la historia completa [(s, núcleos, mensajes)] de 1 s: los últimos
    `media_drenaje_s` segundos con la cola registrada y vacía, su media ≤ T y ninguno por encima del tope."""
    n = int(p["media_drenaje_s"])
    if len(historia) < n:
        return False
    ultimos = historia[-n:]
    if any(m is None or m > 0 for _, _, m in ultimos) or any(x is None for _, x, _ in ultimos):
        return False
    nucleos = [x for _, x, _ in ultimos]
    return sum(nucleos) / n <= umbral_e0(p) and max(nucleos) <= p["tope_segundo_nucleos"]


def pasos_sin_respuesta(viajes, t0, t1, ejemplos=5):
    """Viajes programados en [t0, t1) con algún paso sin respuesta HTTP (estado None) en el registro del generador.

    `viajes` son las filas de `generador_abierto` (`t_prog` y `pasos` como [paso, estado, inicio, duración, bytes]).
    El generador admite un viaje mirando solo el carrito y el pedido; un paso intermedio sin respuesta (conexión
    cerrada, tiempo agotado) no lo invalida, y sin esta cuenta pasaría inadvertido.
    """
    malos, pasos = [], 0
    for v in viajes:
        if not (t0 <= v.get("t_prog", -1) < t1):
            continue
        sin = [p[0] for p in v.get("pasos") or [] if p[1] is None]
        if sin:
            malos.append({"i": v.get("i"), "pasos": sin})
            pasos += len(sin)
    return {"viajes": len(malos), "pasos": pasos, "ejemplos": malos[:ejemplos]}


def tasa_pods(antes, despues, segundos):
    """Núcleos entre dos lecturas {pod: usage_usec}, sumando solo los pods presentes en las dos.

    Sin pods retirados ni nuevos es exactamente (Σ después − Σ antes) / segundos, el cálculo de siempre.
    """
    if segundos <= 0:
        return 0.0
    return sum(despues[p] - antes[p] for p in antes if p in despues) / 1e6 / segundos


def reposo_servicio(cluster, ns, servicio, segundos):
    """Núcleos que consume un servicio de la copia durante `segundos`; None si no está."""
    try:
        a = cluster.usos(ns, servicio)
    except (OSError, RuntimeError, KeyError):
        return None
    if not a:
        return None
    t0 = time.time()
    time.sleep(segundos)
    b = cluster.usos(ns, servicio)
    if not set(a) & set(b):
        return None
    return tasa_pods(a, b, time.time() - t0)


def reposo_rabbit(cluster, ns, segundos=RABBIT_REPOSO_S):
    return reposo_servicio(cluster, ns, "rabbitmq", segundos)


def drenar(cluster, ns, t_cierre, maximo_s, umbral=DRENAJE_NUCLEOS, colas=("shipping-task",), reglas_e0=None):
    """Espera a que la cola quede vacía y la copia por debajo de `umbral` núcleos durante 10 s.

    Con varias colas, el número de mensajes es la suma; si alguna no se puede leer, es None.

    Si un pod de la copia desaparece (escalado o sustituido), el CPU de cada segundo se calcula sobre los
    pods presentes en las dos lecturas y se vuelven a descubrir los pods (`Cluster.refresh`) para incluir su
    sustituto en cuanto esté en marcha; los cambios quedan en `pods_cambiados` como (segundo, cambio, pod).

    La historia de todos los segundos queda en `historia_completa` (`history` conserva las últimas entradas,
    como antes). Con `reglas_e0` (constantes de `parametros_e0`) el drenaje se da por alcanzado con la regla
    de E0 (`drenaje_e0_alcanzado`) y la fila lo dice en `regla: "e0"`.
    """
    historia = []
    cambios = []
    previo = (time.time(), cluster.usos(ns))
    while time.time() - t_cierre <= maximo_s:
        time.sleep(1.0)
        ahora = time.time()
        if cluster.faltan(ns):
            conocidos = set(cluster.paths[ns])
            try:
                cluster.refresh()
            except (subprocess.SubprocessError, RuntimeError, OSError, ValueError):
                pass
            s = round(ahora - t_cierre, 2)
            cambios += [(s, "desaparece", p) for p in sorted(conocidos - set(cluster.paths[ns]))]
            cambios += [(s, "aparece", p) for p in sorted(set(cluster.paths[ns]) - conocidos)]
        uso = cluster.usos(ns)
        nucleos = tasa_pods(previo[1], uso, ahora - previo[0])
        previo = (ahora, uso)
        try:
            leidos = [c2.queue_messages(c2.rabbit_api(cluster, ns, f"queues/%2F/{cola}")) for cola in colas]
            mensajes = None if any(m is None for m in leidos) else sum(leidos)
        except (subprocess.SubprocessError, ValueError, RuntimeError):
            mensajes = None
        historia.append((round(ahora - t_cierre, 2), round(nucleos, 4), mensajes))
        alcanzado = drenaje_e0_alcanzado(historia, reglas_e0) if reglas_e0 else c2.drain_reached(historia, umbral, DRENAJE_QUIETO_S)
        if alcanzado:
            return _fila_drenaje(True, historia[-1][0], historia, 15, cambios, reglas_e0)
    return _fila_drenaje(False, None, historia, 30, cambios, reglas_e0)


def _fila_drenaje(ok, segundos, historia, ultimas, cambios, reglas_e0):
    fila = {"ok": ok, "drain_s": segundos, "history": historia[-ultimas:], "historia_completa": historia}
    if cambios:
        fila["pods_cambiados"] = cambios
    if reglas_e0:
        fila.update({"regla": "e0", "umbral_nucleos": umbral_e0(reglas_e0)})
    return fila


def contadores(s0, s1):
    """Las claves de `campana2.delta` más el CPU del anfitrión por grupo de CPU."""
    d = c2.delta(s0, s1)
    d["cpu_por_cpu"] = {str(k): round(v, 4) for k, v in conf.uso_por_cpu(s0["por_cpu"], s1["por_cpu"]).items()}
    return d


# Registro -----------------------------------------------------------------------------------------

class Run:
    """Un registro de campaña: muestreador, clúster y JSON incremental (como `campana2.Run`)."""

    def __init__(self, plan):
        self.plan = plan
        self.out = Path(plan["out"])
        self.registros = Path(plan.get("registros") or str(self.out.with_suffix("")) + "-viajes")
        self.copias = sorted(plan["copias"])
        self.perfil = sistemas.perfil(plan)
        self.generador = sistemas.generador(plan)
        self.cluster = Cluster(self.copias, etiquetas=self.perfil["etiquetas_servicio"])
        self.cluster.refresh()
        self.data = json.loads(self.out.read_text()) if self.out.is_file() else {}
        huella = huella_plan(plan)
        previa = (self.data.get("meta") or {}).get("plan_sha256")
        if previa and previa != huella:
            raise RuntimeError(f"el registro {self.out} es de otro plan ({previa[:12]}…), no se reanuda con {huella[:12]}…")
        self.data.setdefault("meta", {}).update({"params": plan, "plan_sha256": huella})
        self.data.setdefault("steps", {})
        muestras = plan.get("samples") or str(self.out.with_suffix("")) + "Muestras.jsonl.gz"
        self.sampler = HostSampler(muestras, nodes=self.cluster.ids, extra=self._nucleos_copias)
        self._ultimo = None
        self.brazo_actual = None
        self.copia_activa = None
        self.trazado = bool(self.data["meta"].get("trazado_actual", False))
        self.dir = self.out.parent

    def volcar(self, sid, momento):
        """Volcado de manifiestos de las copias, guardado junto a los viajes; su entrada para la fila."""
        try:
            return cap.volcar_manifiestos(self.copias, self.registros / f"{sid}-manifiestos-{momento}.json.gz", self.dir)
        except (subprocess.SubprocessError, OSError, ValueError) as exc:
            return {"error": str(exc)[-300:]}

    def _nucleos_copias(self):
        ahora = time.time()
        try:
            uso = {ns: self.cluster.usos(ns) for ns in self.copias}
        except (OSError, KeyError):
            return None
        ultimo, self._ultimo = self._ultimo, (ahora, uso)
        if ultimo is None:
            return None
        dt = ahora - ultimo[0]
        return {ns: round(tasa_pods(ultimo[1].get(ns, {}), uso[ns], dt), 4) for ns in uso}

    def save(self):
        self.out.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.out.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=1, default=str) + "\n")
        tmp.replace(self.out)

    def done(self, sid):
        fila = self.data["steps"].get(sid)
        return fila is not None and fila.get("final")

    def record(self, sid, fila):
        self.data["steps"][sid] = fila
        self.save()


def plan_confinamiento(plan):
    c = plan.get("confinamiento")
    if not c:
        return None
    if c == "auto":
        return conf.plan(conf.nucleos())
    return {"nodos": c["nodos"], "generador": c["generador"], "arnes": c["arnes"], "nucleos": [list(n) for n in conf.nucleos()]}


def leer_viajes(ruta):
    import gzip as _gzip

    with _gzip.open(ruta, "rt") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def mensajes_en_colas(cluster, ns, colas):
    """Suma de los mensajes de las colas; 0 sin colas; None si alguna no se puede leer."""
    if not colas:
        return 0
    try:
        leidos = [c2.queue_messages(c2.rabbit_api(cluster, ns, f"queues/%2F/{cola}")) for cola in colas]
    except (subprocess.SubprocessError, ValueError, RuntimeError):
        return None
    return None if any(m is None for m in leidos) else sum(leidos)


def medir_reposo_e0(run, cluster, ns, uso_inicio, colas, p):
    """Registro `reposo_e0` de la fila: media de la copia en el tramo final del reposo, máximo de 1 s de
    las muestras del anfitrión en ese tramo, mensajes en cola y memoria de los servicios vigilados al abrir,
    con sus razones según `razones_reposo_e0`."""
    t1, uso_fin = time.time(), cluster.usos(ns)
    t0, uso_ini = uso_inicio
    media = tasa_pods(uso_ini, uso_fin, t1 - t0) if set(uso_ini) & set(uso_fin) else None
    serie = [m["extra"][ns] for m in run.sampler.window(t0, t1) if isinstance(m.get("extra"), dict) and m["extra"].get(ns) is not None]
    maximo = max(serie) if serie else None
    mensajes = mensajes_en_colas(cluster, ns, colas)
    memorias = {}
    for servicio in (p.get("memoria_max_mib") or {}):
        actuales = [cap._entero(Path(i["cgroup"]) / "memory.current") for clave, i in cluster.info.items()
                    if clave.startswith(f"{ns}/") and i.get("servicio") == servicio and i.get("cgroup")]
        actuales = [x for x in actuales if x is not None]
        if actuales:
            memorias[servicio] = round(sum(actuales) / 2**20, 1)
    razones = razones_reposo_e0(media, maximo, mensajes, memorias, p)
    return {"regla": "e0", "segundos": round(t1 - t0, 2), "media_nucleos": None if media is None else round(media, 4),
            "maximo_segundo_nucleos": maximo, "muestras": len(serie), "mensajes": mensajes, "memoria_mib": memorias,
            "umbral_nucleos": umbral_e0(p), "ok": not razones, "razones": razones}


def ventana(run, brazo_nombre, nivel_nombre, extra=None, etiqueta="ventana", semilla=None):
    """Una ventana medida con carga abierta. Devuelve la fila con sus razones de invalidez."""
    plan = run.plan
    brazo = plan["brazos"][brazo_nombre]
    nivel = niveles_de(plan)[nivel_nombre]
    v = dict(VENTANA, **(plan.get("ventana") or {}))
    ns = copia_de(run, brazo_nombre)
    perfil = getattr(run, "perfil", None) or sistemas.perfil(plan)
    generador, opciones = getattr(run, "generador", None) or sistemas.generador(plan)
    cluster = run.cluster
    cluster.refresh()
    banderas = fijar_banderas(cluster, brazo, ns)
    ausentes = {"declarados": brazo["ausentes"], "presentes": presentes(cluster, ns, brazo["ausentes"])} if "ausentes" in brazo else None
    run.brazo_actual = brazo_nombre
    sid = (extra or {}).get("step_id") or f"{nivel_nombre}-{brazo_nombre}-{int(time.time())}"
    entrante = calentar_copia_entrante(run, ns, nivel, sid, v, perfil)
    manifiesto_abre = run.volcar(sid, "apertura")
    t_reposo = time.time()
    previo = perfil.get("reposo_previo")
    e0 = parametros_e0(plan)
    colas = tuple(v.get("colas_drenaje") or perfil.get("colas_drenaje") or ())
    uso_e0 = None
    if e0:
        # Regla de reposo de E0: un par de lecturas de cgroup que cubre los últimos `media_reposo_s` del reposo.
        time.sleep(max(0.0, v["reposo_s"] - e0["media_reposo_s"]))
        uso_e0 = (time.time(), cluster.usos(ns))
    if previo:
        time.sleep(max(0.0, t_reposo + v["reposo_s"] - previo["segundos"] - time.time()))
        idle_previo = reposo_servicio(cluster, ns, previo["servicio"], previo["segundos"])
    else:
        time.sleep(max(0.0, t_reposo + v["reposo_s"] - time.time()))
    reposo_e0 = medir_reposo_e0(run, cluster, ns, uso_e0, colas, e0) if e0 else None
    antes = estado_pods(run.copias)
    pedidos0 = {c: contar_pedidos(cluster, c, perfil) for c in run.copias}
    run.registros.mkdir(parents=True, exist_ok=True)
    registro, resumen = run.registros / f"{sid}.jsonl.gz", run.registros / f"{sid}.json"
    if resumen.exists():
        resumen.unlink()
    pc = plan_confinamiento(plan)
    inicio = time.time() + 2.0
    semilla_v = semilla if semilla is not None else int(hashlib.sha256(sid.encode()).hexdigest()[:8], 16)
    sin_carga = bool(nivel.get("sin_carga"))
    proceso = None
    if not sin_carga:
        proceso = lanzar_generador(frente(plan, ns), nivel["tasa"], v["rampa_s"] + v["medida_s"], semilla_v, inicio,
                                   pc["generador"] if pc else None, (v["rampa_s"], v["medida_s"]), registro, resumen,
                                   plan.get("cuentas"), claves=nivel.get("claves", plan.get("claves")), generador=generador,
                                   opciones=opciones)
    t_abre = inicio + v["rampa_s"]
    declaraciones = plan.get("contadores") or []
    c0 = None
    if declaraciones:
        # La lectura previa se lanza con la antelación que tardó la última, para terminar antes de abrir.
        _esperar_hasta(t_abre - getattr(run, "duracion_contadores", 1.0) - 0.2)
        c0 = leer_contadores(cluster, ns, declaraciones)
        run.duracion_contadores = c0["t_fin"] - c0["t_inicio"]
    _esperar_hasta(t_abre)
    s0 = cluster.snapshot()
    p0 = cluster.perf.leer()
    m0 = cluster.memoria.leer()
    confinado = conf.verificar(pc, cluster.ids, [proceso.pid] if proceso else [], [os.getpid()]) if pc else None
    pods_info = dict(cluster.info)
    muestras = {}
    periodo = v.get("muestreo_memoria_s", 5)
    siguiente = s0["t"] + periodo
    while periodo and siguiente < t_abre + v["medida_s"] - 0.5:
        _esperar_hasta(siguiente)
        for clave, punto in cap.muestrear_memoria(pods_info).items():
            muestras.setdefault(clave, []).append(punto)
        siguiente += periodo
    _esperar_hasta(t_abre + v["medida_s"])
    s1 = cluster.snapshot()
    p1 = cluster.perf.leer()
    m1 = cluster.memoria.leer()
    c1 = leer_contadores(cluster, ns, declaraciones) if declaraciones else None
    t_cierre = s1["t"]
    if sin_carga:
        gen = {"orders_in_window": 0, "journeys_total": 0, "orders_201_total": 0, "errors_total": 0, "rate_requested_per_s": 0.0,
               "rate_achieved_per_s": 0.0, "rate_ratio": None, "sustained": True, "aborted": None, "arrivals": 0}
    else:
        _, error_gen = proceso.communicate(timeout=600)
        gen = json.loads(resumen.read_text()) if resumen.is_file() else {"aborted": f"sin resumen (código {proceso.returncode}): {error_gen[-300:]}"}
    drenaje = drenar(cluster, ns, t_cierre, v["drenaje_max_s"], v.get("drenaje_nucleos", DRENAJE_NUCLEOS), colas, e0)
    pedidos1 = {c: contar_pedidos(cluster, c, perfil) for c in run.copias}
    despues = estado_pods(run.copias)
    manifiesto_cierra = run.volcar(sid, "cierre")
    host = summarize_samples(run.sampler.window(s0["t"], t_cierre), s0["t"], t_cierre)
    cont = contadores(s0, s1)
    activo = cont["cpu"][ns]["_total"]["cpu_s"]
    en_espera = sum(cont["cpu"][c]["_total"]["cpu_s"] for c in run.copias if c != ns)
    def de_copia(lectura):
        return dict(lectura, pods={k: x for k, x in lectura["pods"].items() if k.startswith(f"{ns}/")})

    dm = mem.delta(de_copia(m0), de_copia(m1))
    dp = perf.delta(de_copia(p0), de_copia(p1), cluster.eventos)
    pedidos = gen.get("orders_in_window") or 0
    grupos = conf.uso_por_grupo({int(k): x for k, x in cont["cpu_por_cpu"].items()}, pc) if pc else None
    decl_pedidos = perfil.get("pedidos")
    fila = {
        "label": etiqueta,
        "copy": brazo_nombre,
        "arm": brazo_nombre,
        "namespace": ns,
        "level": nivel_nombre,
        "rate": nivel.get("tasa", 0),
        "tracing": run.trazado,
        "simultaneous": False,
        "utc_open": c2._utc(s0["t"]),
        "utc_close": c2._utc(t_cierre),
        "counters": cont,
        "journeys": {k: gen.get(k) for k in ("orders_in_window", "journeys_total", "orders_201_total", "errors_total",
                                             "throughput_per_s", "order_latency_p50_s", "order_latency_p95_s",
                                             "journey_latency_p50_s", "journey_latency_p95_s", "journey_latency_p99_s")},
        "generator": {k: gen.get(k) for k in ("rate_requested_per_s", "rate_achieved_per_s", "rate_ratio", "sustained",
                                              "start_delay_p50_s", "start_delay_p99_s", "start_delay_max_s", "aborted",
                                              "generator_cpu_s", "generator_wall_s", "cpus", "schedule_sha256", "seed",
                                              "arrivals", "accounts", "emitter", "keys", "item", "process", "regla_emision")},
        "generator_log": str(registro),
        "generator_log_sha256": cap.sha256_archivo(registro) if registro.is_file() else None,
        "generator_summary_sha256": cap.sha256_archivo(resumen) if resumen.is_file() else None,
        "lecturas": cap.lecturas_ventana(s0, s1, p0, p1, m0, m1, pods_info, muestras),
        "manifiestos": {"apertura": manifiesto_abre, "cierre": manifiesto_cierra},
        "perf": {"total": dp["total"], "por_servicio": dp["por_servicio"], "razon_programado_min": dp["razon_programado_min"],
                 "faltan": dp["faltan"], "por_pedido": perf.por_pedido(dp, pedidos)},
        "memory": {"namespace": dm["total"], "por_servicio": dm["por_servicio"], "nodos": dm["nodos"], "host": dm["host"],
                   "faltan": dm["faltan"], "descriptivos": mem.descriptivos(dm),
                   "reasons": mem.razones_memoria(dm, host.get("mem_available_min_bytes"), plan.get("umbral_majfault"))},
        "cpu_groups": grupos,
        "confinement": confinado,
        "flags": banderas,
        "images": cluster.imagenes(ns),
        **({previo["campo"]: idle_previo} if previo else {}),
        **({"reposo_e0": reposo_e0} if reposo_e0 is not None else {}),
        **({"calentamiento_entrante": entrante} if entrante is not None else {}),
        "idle_s": round(inicio - 2.0 - t_reposo, 1),
        "standby_ratio": (en_espera / activo if activo > 0 else None) if len(run.copias) > 1 else None,
        "standby_cores": round(en_espera / (s1["t"] - s0["t"]), 6) if len(run.copias) > 1 and s1["t"] > s0["t"] else None,
        "drain": drenaje,
        **({decl_pedidos["campo"]: fila_pedidos(perfil, pedidos0, pedidos1, ns, gen.get("orders_201_total"))} if decl_pedidos else {}),
        "restart_problems": c2.restart_problems(antes, despues),
        "missing_pods": cont["cpu"]["_missing"],
        "host": host,
    }
    if "estrangulamiento" in (perfil.get("reglas") or ()):
        fila["throttled"] = {svc: x["nr_throttled"] for svc, x in sorted(cont["cpu"][ns].items())
                             if svc != "_total" and x.get("nr_throttled", 0) > 0}
    if ausentes is not None:
        fila["ausentes"] = ausentes
    if sin_carga:
        fila["idle_level"] = True
    if declaraciones:
        fila["structural"] = contadores_ventana(c0, c1, declaraciones, esperados_del_nivel(brazo, nivel_nombre), pedidos,
                                                s0["t"], t_cierre)
    if plan.get("regla_pasos_sin_respuesta") and not sin_carga:
        try:
            fila["pasos_sin_respuesta"] = pasos_sin_respuesta(leer_viajes(registro), t_abre, t_abre + v["medida_s"])
        except (OSError, ValueError, EOFError) as exc:
            fila["pasos_sin_respuesta"] = {"error": str(exc)[-200:]}
    fila["generator"]["regla_decide"] = plan.get("regla_generador", REGLA_GENERADOR)
    run.copia_activa = ns
    fila.update(extra or {})
    fila["reasons"] = razones_ventana(fila, plan.get("estado_esperado"), run.data["meta"].get("freq_ref_khz"), perfil)
    fila["valid"] = not fila["reasons"]
    return fila


def reposo(run, sid, segundos):
    """Ventana sin carga: CPU por segundo, RAPL y memoria del reposo."""
    if run.done(sid):
        return
    run.cluster.refresh()
    declaraciones = run.plan.get("contadores") or []
    ns_activa = run.copias[0]
    c0 = leer_contadores(run.cluster, ns_activa, declaraciones) if declaraciones and len(run.copias) == 1 else None
    s0, m0, p0 = run.cluster.snapshot(), run.cluster.memoria.leer(), run.cluster.perf.leer()
    time.sleep(segundos)
    s1, m1, p1 = run.cluster.snapshot(), run.cluster.memoria.leer(), run.cluster.perf.leer()
    c1 = leer_contadores(run.cluster, ns_activa, declaraciones) if c0 is not None else None
    cont = contadores(s0, s1)
    host = summarize_samples(run.sampler.window(s0["t"], s1["t"]), s0["t"], s1["t"])
    dm = mem.delta(m0, m1)
    run.record(sid, {"type": "idle", "final": True, "utc_open": c2._utc(s0["t"]), "utc_close": c2._utc(s1["t"]),
                     "counters": cont, "host": host, "memory_reasons": mem.razones_memoria(dm, host.get("mem_available_min_bytes")),
                     "cores_por_copia": {ns: round(cont["cpu"][ns]["_total"]["cpu_s"] / cont["duration_s"], 4) for ns in run.copias},
                     "package_w": cont["rapl_j"]["package"] / cont["duration_s"],
                     "tracing": run.trazado,
                     "lecturas": cap.lecturas_ventana(s0, s1, p0, p1, m0, m1, dict(run.cluster.info)),
                     **({"structural": contadores_ventana(c0, c1, declaraciones, None, 0)} if c0 else {})})


def calentar(run, sid, tasa, segundos, brazos):
    """Carga abierta repartida entre los brazos, alternando, para calentar todas las rutas."""
    if run.done(sid):
        return
    trozo = max(10.0, segundos / max(1, len(brazos)))
    for brazo in brazos:
        info = run.plan["brazos"][brazo]
        ns = copia_de(run, brazo)
        run.cluster.refresh()
        fijar_banderas(run.cluster, info, ns)
        resumen = run.registros / f"{sid}-{brazo}.json"
        run.registros.mkdir(parents=True, exist_ok=True)
        pc = plan_confinamiento(run.plan)
        generador, opciones = getattr(run, "generador", None) or sistemas.generador(run.plan)
        p = lanzar_generador(frente(run.plan, ns), tasa, trozo, 1, time.time() + 1, pc["generador"] if pc else None,
                             None, run.registros / f"{sid}-{brazo}.jsonl.gz", resumen, run.plan.get("cuentas"), retraso_max=1e9,
                             claves=run.plan.get("claves"), generador=generador, opciones=opciones)
        p.communicate(timeout=int(trozo) + 600)
        run.copia_activa = ns
        errores = json.loads(resumen.read_text()).get("errors_total") if resumen.is_file() else "sin resumen"
        print(f"   calentamiento {brazo}: {errores} viajes con error", flush=True)
    run.record(sid, {"type": "warm", "final": True, "utc": c2._utc(time.time()), "rate": tasa, "seconds": segundos})


def debe_calentar(plan, copia_activa, ns, nivel):
    """Si la ventana empieza con un calentamiento de la copia que entra (enmienda 1 de E1)."""
    opcion = plan.get("calentar_copia_entrante")
    return bool(opcion) and not nivel.get("sin_carga") and copia_activa != ns


def calentar_copia_entrante(run, ns, nivel, sid, v, perfil):
    """Con `"calentar_copia_entrante": {"segundos": S}` en el plan, si la copia de la ventana no es la que
    estaba activa (la de la ventana o el calentamiento anterior), la carga a la tasa del nivel durante S
    segundos, sin aborto por atraso, y espera a que drene antes del reposo previo. Devuelve su registro, o None.

    En E1 (dos copias), una copia que llevaba minutos ociosa mientras se medía la otra no sostuvo L75 en los
    primeros segundos de la rampa y el generador abortó (`protocoloE1.md`, enmienda 1); con una sola copia el
    caso no se da y la opción no se declara.
    """
    plan = run.plan
    if not debe_calentar(plan, run.copia_activa, ns, nivel):
        return None
    opcion = plan["calentar_copia_entrante"]
    previa = run.copia_activa
    segundos = float(opcion.get("segundos", 120) if isinstance(opcion, dict) else 120)
    run.registros.mkdir(parents=True, exist_ok=True)
    resumen = run.registros / f"{sid}-calentar.json"
    pc = plan_confinamiento(plan)
    generador, opciones = getattr(run, "generador", None) or sistemas.generador(plan)
    t0 = time.time()
    proceso = lanzar_generador(frente(plan, ns), nivel["tasa"], segundos, 1, t0 + 1, pc["generador"] if pc else None, None,
                               run.registros / f"{sid}-calentar.jsonl.gz", resumen, plan.get("cuentas"), retraso_max=1e9,
                               claves=nivel.get("claves", plan.get("claves")), generador=generador, opciones=opciones)
    proceso.communicate(timeout=int(segundos) + 600)
    gen = json.loads(resumen.read_text()) if resumen.is_file() else {}
    t_fin = time.time()
    drenaje = drenar(run.cluster, ns, t_fin, v["drenaje_max_s"], v.get("drenaje_nucleos", DRENAJE_NUCLEOS),
                     tuple(v.get("colas_drenaje") or perfil.get("colas_drenaje") or ()), parametros_e0(plan))
    run.copia_activa = ns
    return {"desde": previa, "segundos": segundos, "tasa": nivel["tasa"], "utc_inicio": c2._utc(t0),
            "utc_fin": c2._utc(t_fin), "viajes": gen.get("journeys_total"), "errores": gen.get("errors_total"),
            "latencia_p95_s": gen.get("journey_latency_p95_s"), "drenaje": {k: drenaje.get(k) for k in ("ok", "drain_s")}}


def paso_medido(run, sid, brazo, nivel, extra, etiqueta):
    if run.done(sid):
        return run.data["steps"][sid]["attempts"][-1]
    print(f"[{c2._utc(time.time())}] {sid}: brazo {brazo} nivel {nivel}", flush=True)
    fila = ventana(run, brazo, nivel, dict(extra or {}, step_id=sid), etiqueta)
    run.record(sid, {"type": "window", "attempts": [fila], "final": True, "valid": fila["valid"]})
    run.sampler.flush()
    print(f"   valid={fila['valid']} pedidos={fila['journeys']['orders_in_window']} "
          f"tasa={fila['generator'].get('rate_achieved_per_s')} cpu_ns={fila['counters']['cpu'][fila['namespace']]['_total']['cpu_s']:.1f}s "
          f"razones={fila['reasons']}", flush=True)
    return fila


def intento(run, sid, filas_bloque, numero):
    """Filas registradas de un intento de bloque (número de bloque dado), o None si falta alguna."""
    filas = []
    for f in filas_bloque:
        paso = run.data["steps"].get(f"{sid}-{ident_ventana(f['level'], numero, f['position'])}")
        if not paso or not paso.get("final"):
            return None
        filas.append(paso["attempts"][-1])
    return filas


def bloques_del_paso(plan, paso):
    """(brazos, diseño, filas por bloque inscrito, claves (nivel, bloque) en orden) de un paso de bloques."""
    brazos = paso.get("brazos") or list(plan["brazos"])
    diseno = paso.get("diseno", "auto")
    if diseno == "auto":
        diseno = "abba" if len(brazos) == 2 else "williams"
    primero, ultimo = paso.get("primero", 1), paso.get("ultimo", paso["bloques"])
    por_bloque = {}
    for f in plan_bloques(brazos, paso["niveles"], paso["bloques"], paso["semilla"], diseno):
        if primero <= f["block"] <= ultimo:
            por_bloque.setdefault((f["level"], f["block"]), []).append(f)
    return brazos, diseno, por_bloque, list(por_bloque)


def historial_previo(run, sid):
    """Ventanas, bloques y bloques completos de los bloques inscritos de los pasos de bloques anteriores a
    `sid` (sin reintentos), para que el criterio de aborto se juzgue sobre la campaña y no sobre cada fase
    cuando el plan reparte sus bloques entre varios pasos (`bloques_totales`)."""
    filas, hechos, completos = [], 0, 0
    for p in run.plan.get("pasos", []):
        if p["id"] == sid:
            break
        if p.get("tipo") != "bloques" or not p.get("bloques_totales"):
            continue
        brazos, diseno, por_bloque, originales = bloques_del_paso(run.plan, p)
        for clave in originales:
            x = intento(run, p["id"], por_bloque[clave], clave[1])
            if x is None:
                continue
            filas += x
            hechos += 1
            completos += bloque_completo(x, brazos, diseno)
    return filas, hechos, completos


def bloques(run, sid, paso, inicio_campana):
    """Bloques inscritos y, al final, reintentos de los incompletos (regla de parada fija)."""
    plan = run.plan
    brazos, diseno, por_bloque, originales = bloques_del_paso(plan, paso)
    parada = dict({"reintentos": 1, "tope_horas": 10}, **(plan.get("parada") or {}))
    perfil = plan.get("precondiciones")

    def tope():
        return (time.time() - inicio_campana) / 3600 > parada["tope_horas"]

    def correr(filas_bloque, numero, reintento_de=None):
        if intento(run, sid, filas_bloque, numero) is None and perfil:
            exigir_precondiciones(run, perfil)
        salida = []
        for f in filas_bloque:
            extra = {"block": numero, "level": f["level"], "order": f["order"], "position": f["position"],
                     "seed": f["seed"], "design": f["design"], "retry_of": reintento_de, "phase": paso.get("fase")}
            salida.append(paso_medido(run, f"{sid}-{ident_ventana(f['level'], numero, f['position'])}", f["arm"], f["level"], extra, diseno))
        return salida

    hechas, previos, completos = historial_previo(run, sid) if paso.get("bloques_totales") else ([], 0, 0)
    total_plan = paso.get("bloques_totales", paso["bloques"]) * len(paso["niveles"])
    for i, clave in enumerate(originales, start=previos + 1):
        if tope():
            print("tope de horas alcanzado: se detiene la captura", flush=True)
            return {"tope": True}
        resultado = correr(por_bloque[clave], clave[1])
        hechas += resultado
        completos += bloque_completo(resultado, brazos, diseno)
        motivo = motivo_aborto(hechas, i, total_plan if paso.get("bloques_totales") else len(originales), completos, umbrales_aborto(plan),
                               plan.get("regla_generador", REGLA_GENERADOR))
        if motivo:
            raise RuntimeError(f"aborto: {motivo}")
    for ronda in range(parada["reintentos"]):
        pendientes = []
        for indice, clave in enumerate(originales):
            intentos = [intento(run, sid, por_bloque[clave], clave[1])]
            intentos += [intento(run, sid, por_bloque[clave], numero_reintento(paso["bloques"], len(originales), indice, r))
                         for r in range(ronda)]
            if not any(x is not None and bloque_completo(x, brazos, diseno) for x in intentos):
                pendientes.append((indice, clave))
        if not pendientes:
            break
        for indice, clave in pendientes:
            if tope():
                return {"tope": True}
            correr(por_bloque[clave], numero_reintento(paso["bloques"], len(originales), indice, ronda), reintento_de=clave[1])
    return {"tope": False}


# Una precondición que falla entre bloques por un motivo pasajero (una tarea programada del sistema, lecturas
# del intercambio tras ella) no aborta la campaña: se vuelve a comprobar cada ESPERA_PRECONDICIONES_PASO_S
# hasta ESPERA_PRECONDICIONES_S ("espera_precondiciones_s" en el plan) y solo se aborta si sigue fallando.
# Cada comprobación queda en `meta.precondiciones`; ninguna ventana se mide mientras falla.
ESPERA_PRECONDICIONES_S = 1800
ESPERA_PRECONDICIONES_PASO_S = 60


def exigir_precondiciones(run, perfil, dormir=time.sleep, reloj=time.monotonic):
    limite = reloj() + run.plan.get("espera_precondiciones_s", ESPERA_PRECONDICIONES_S)
    while True:
        try:
            return _exigir_precondiciones(run, perfil)
        except pre.PrecondicionFallida as e:
            if reloj() + ESPERA_PRECONDICIONES_PASO_S > limite:
                raise
            print(f"   precondiciones: {e}; nueva comprobación en {ESPERA_PRECONDICIONES_PASO_S} s", flush=True)
            dormir(ESPERA_PRECONDICIONES_PASO_S)


def _exigir_precondiciones(run, perfil):
    pc = plan_confinamiento(run.plan)
    resultado = pre.comprobar(perfil, 3.0, list(run.cluster.ids.values()))
    numero = len(run.data["meta"].get("precondiciones") or []) + 1
    archivo = cap.guardar(run.registros / f"precondiciones-{numero:03d}.json",
                          json.dumps(resultado, indent=1, ensure_ascii=False).encode(), run.dir)
    run.data["meta"].setdefault("precondiciones", []).append({k: resultado[k] for k in ("ok", "t", "perfil")} |
                                                             {"fallos": [f for f in resultado["comprobaciones"] if not f["ok"]],
                                                              "valores": {f["nombre"]: f.get("valor") for f in resultado["comprobaciones"]},
                                                              "archivo": archivo})
    run.data["meta"]["precondiciones_archivo"] = archivo
    run.save()
    if not resultado["ok"]:
        raise pre.PrecondicionFallida(pre.mensaje(resultado))
    if pc:
        v = conf.verificar(pc, run.cluster.ids, (), [os.getpid()])
        if not v["ok"]:
            raise RuntimeError(f"confinamiento no cumplido: {v['fallos']}")


def numero_cuentas(plan):
    if __package__ and "." in __package__:
        from .generador_abierto import cuentas_para
    else:
        from entorno.generador_abierto import cuentas_para

    return plan.get("cuentas") or max((cuentas_para(nv["tasa"]) for nv in plan["niveles"] if not nv.get("sin_carga")), default=cuentas_para(1))


def preparar_arranque(run, plan):
    """Prepara cada copia y asegura las cuentas de carga en cada arranque, también al reanudar un registro.

    Las dos cosas son idempotentes. Antes, las cuentas solo se registraban en un registro nuevo: si la copia se
    había recreado entre medias (un reinicio del equipo deja `user-db`, sin volumen persistente, vacío), la
    reanudación habría corrido sin ellas (S3, 2026-11-16). Cada arranque queda en `meta.cuentas_aseguradas`.
    """
    for ns in run.copias:
        preparar_copia(run.perfil, ns)
    if not run.perfil.get("cuentas"):
        return None
    n = numero_cuentas(plan)
    for ns in run.copias:
        asegurar_cuentas(plan, ns, n)
    run.data["meta"]["accounts"] = f"carga-01..{n:02d} en cada copia"
    run.data["meta"].setdefault("cuentas_aseguradas", []).append({"utc": c2._utc(time.time()), "cuentas": n, "copias": list(run.copias)})
    return n


def ejecutar(plan):
    errores = validar_plan(plan)
    if errores:
        raise ValueError("; ".join(errores))
    pc = plan_confinamiento(plan)
    if pc and plan.get("confinar_arnes", True):
        os.sched_setaffinity(0, set(pc["arnes"]))
    run = Run(plan)
    run.sampler.start()
    inicio = time.time()
    try:
        preparar_arranque(run, plan)
        ruta_gen, opciones_gen = run.generador
        run.data["meta"]["sistema"] = sistemas.nombre(plan)
        run.data["meta"]["generador"] = {"ruta": ruta_gen, "opciones": opciones_gen,
                                         "sha256": cap.sha256_archivo(ruta_repo(ruta_gen)) if ruta_repo(ruta_gen).is_file() else None}
        run.data["meta"].setdefault("utc_start", c2._utc(time.time()))
        run.data["meta"]["confinamiento"] = {k: conf.formato_lista(v) for k, v in pc.items() if k != "nucleos"} if pc else None
        run.data["meta"]["anfitrion"] = cap.estado_anfitrion(ids_nodos=run.cluster.ids)
        # Cada arranque (el primero y cada reanudación) deja su estado del anfitrión: `anfitrion` es el último.
        run.data["meta"].setdefault("arranques", []).append({"utc": c2._utc(time.time()), "anfitrion": run.data["meta"]["anfitrion"],
                                                             "pasos_hechos": sum(1 for p in run.data["steps"].values() if isinstance(p, dict) and p.get("final"))})
        if "freq_ref_khz" in plan:
            run.data["meta"]["freq_ref_khz"] = plan["freq_ref_khz"]
        run.save()
        for i, paso in enumerate(plan["pasos"]):
            sid = paso.get("id") or f"s{i}"
            tipo = paso["tipo"]
            if tipo == "precondiciones":
                if not run.done(sid):
                    exigir_precondiciones(run, paso.get("perfil") or plan.get("precondiciones") or "campana")
                    run.record(sid, {"type": "preconditions", "final": True, "utc": c2._utc(time.time())})
            elif tipo == "calentar":
                calentar(run, sid, paso.get("tasa", 10), paso.get("segundos", 900), paso.get("brazos") or list(plan["brazos"]))
            elif tipo == "reposo":
                reposo(run, sid, paso.get("segundos", 180))
            elif tipo == "banderas":
                if not run.done(sid):
                    run.cluster.refresh()
                    r = fijar_banderas(run.cluster, plan["brazos"][paso["brazo"]], copia_de(run, paso["brazo"]))
                    run.record(sid, {"type": "flags", "final": r["ok"], **r})
                    if not r["ok"]:
                        raise RuntimeError(f"banderas del brazo {paso['brazo']} no quedaron fijadas: {r}")
            elif tipo == "datos":
                if not run.done(sid):
                    salida = _run(paso["orden"], timeout=paso.get("timeout", 600))
                    run.record(sid, {"type": "data", "final": True, "orden": paso["orden"], "sha256": hashlib.sha256(salida.encode()).hexdigest(),
                                     "salida": salida[-2000:], "utc": c2._utc(time.time())})
            elif tipo == "comprobacion":
                if not run.done(sid):
                    r = subprocess.run(paso["orden"], capture_output=True, text=True, timeout=paso.get("timeout", 900))
                    run.record(sid, {"type": "check", "final": True, "ok": r.returncode == 0, "codigo": r.returncode,
                                     "salida": (r.stdout + r.stderr)[-3000:], "utc": c2._utc(time.time())})
                    if r.returncode != 0 and paso.get("abortar_si_falla", True):
                        raise RuntimeError(f"aborto: la comprobación {sid} falló con código {r.returncode}")
            elif tipo == "trazado":
                if not run.done(sid):
                    if __package__ and "." in __package__:
                        from .frontend_trazas import conmutar
                    else:
                        from entorno.frontend_trazas import conmutar
                    accion = conmutar.encender if paso["encender"] else conmutar.apagar
                    kwargs = {"todo": paso.get("todo", True)}
                    if not paso["encender"] and paso.get("overlay"):
                        kwargs["overlay"] = paso["overlay"]
                    r = accion(paso["copia"], **kwargs)
                    run.trazado = bool(paso["encender"])
                    run.data["meta"]["trazado_actual"] = run.trazado
                    run.cluster.refresh()
                    run.record(sid, {"type": "tracing", "final": True, "enabled": paso["encender"], "estado": r, "utc": c2._utc(time.time())})
                    if r.get("igual_al_overlay") is False:
                        raise RuntimeError(f"la copia {paso['copia']} no volvió a su overlay al apagar el trazado")
            elif tipo == "censo":
                if not run.done(sid):
                    if __package__ and "." in __package__:
                        from .frontend_trazas import censo
                    else:
                        from entorno.frontend_trazas import censo
                    silencio = None
                    if paso.get("silencio"):
                        # Ventana sin carga con el trazado encendido tras la meseta del censo (R3); su reposo
                        # previo hace de drenaje. Se registra como una ventana más, `<id>-silencio`.
                        brazo = paso.get("brazo") or next(iter(plan["brazos"]))

                        def silencio():
                            fila = paso_medido(run, f"{sid}-silencio", brazo, paso["silencio"], {"census": sid}, "silencio")
                            return f"{sid}-silencio", fila
                    argumentos = dict(semilla=paso.get("semilla", 20261114), salida=run.registros / f"{sid}-jaeger.json.gz", base_rutas=run.dir,
                                      limite=paso.get("limite", 5000), claves=paso.get("claves", plan.get("claves")), silencio=silencio)
                    if run.perfil["censo"] != "frontend_trazas.censo":
                        import importlib
                        paquete = __package__ if __package__ and "." in __package__ else "entorno"
                        censo = importlib.import_module(f"{paquete}.{run.perfil['censo']}")
                        argumentos.update(arranque_s=paso.get("arranque_s", 0.0), variante=paso.get("variante"))
                        if paso.get("brazo") is not None:
                            run.cluster.refresh()
                            r_banderas = fijar_banderas(run.cluster, plan["brazos"][paso["brazo"]], paso["copia"])
                            if not r_banderas["ok"]:
                                raise RuntimeError(f"censo {sid}: banderas del brazo {paso['brazo']} no fijadas: {r_banderas}")
                    r = censo.censar(paso["copia"], frente(plan, paso["copia"]), paso.get("viajes", 150), paso.get("tasa", 3.0), **argumentos)
                    run.record(sid, {"type": "census", "final": True, **r, "tracing": run.trazado, "utc": c2._utc(time.time())})
                    if paso.get("exigir") and not r.get("ok", True):
                        raise RuntimeError(f"aborto: el censo {sid} no reproduce la predicción: {r.get('errores')}")
            elif tipo == "aplicar":
                if not run.done(sid):
                    retirados = []
                    for overlay in paso["overlays"]:
                        _run(["kubectl", "apply", "-k", overlay])
                        if paso.get("podar"):
                            retirados += podar(overlay, run.copias)
                        if paso.get("replicas") is not None:
                            escalar(overlay, run.copias, paso["replicas"])
                    esperar = run.perfil.get("esperar_http")
                    for ns in run.copias:
                        for nombre in _run(["kubectl", "-n", ns, "get", "deploy", "-o", "name"]).split():
                            _run(["kubectl", "-n", ns, "rollout", "status", nombre, "--timeout=900s"], timeout=960)
                        if esperar:
                            # Servicios sin sonda de disponibilidad (los Java de Sock Shop): se espera a que escuchen.
                            if __package__ and "." in __package__:
                                from .frontend_trazas import conmutar
                            else:
                                from entorno.frontend_trazas import conmutar
                            conmutar._esperar_http(ns, servicios_activos(ns, esperar["servicios"]),
                                                   ruta=esperar.get("ruta", "/health"))
                        preparar_copia(run.perfil, ns)
                    run.cluster.refresh()
                    # Un paso que retira las copias (réplicas a 0) no deja imágenes que asignar a los brazos.
                    asignacion = {} if paso.get("replicas") == 0 else {b: copia_de(run, b) for b in (paso.get("brazos") or plan["brazos"])}
                    if paso.get("calentar_s"):
                        calentar(run, f"{sid}-calentar", paso.get("tasa", 10), paso["calentar_s"], list(paso.get("brazos") or plan["brazos"]))
                    run.record(sid, {"type": "apply", "final": True, "overlays": paso["overlays"], "asignacion": asignacion,
                                     **({"retirados": retirados} if paso.get("podar") else {}), "utc": c2._utc(time.time())})
            elif tipo == "calibracion":
                c2.calibration(run, sid, paso.get("nucleos", [0, 1, 2, 4, 6]), paso.get("segundos", 60))
            elif tipo == "ventana":
                paso_medido(run, sid, paso["brazo"], paso["nivel"], {}, paso.get("etiqueta", "ventana"))
            elif tipo == "bloques":
                r = bloques(run, sid, paso, inicio)
                if r.get("tope"):
                    break
        run.data["meta"]["utc_end"] = c2._utc(time.time())
        run.save()
    finally:
        run.sampler.stop()
        run.cluster.cerrar()
    return run.data


def mostrar(plan):
    filas = []
    for paso in plan["pasos"]:
        if paso["tipo"] == "bloques":
            for f in plan_bloques(paso.get("brazos") or list(plan["brazos"]), paso["niveles"], paso["bloques"], paso["semilla"],
                                  paso.get("diseno", "auto")):
                filas.append(f"{paso.get('id')}-{f['id']}: brazo {f['arm']} nivel {f['level']} orden {f['order']}")
        else:
            filas.append(f"{paso.get('id')}: {paso['tipo']}")
    return filas


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("validar", "mostrar", "capturar"))
    parser.add_argument("--plan", required=True)
    args = parser.parse_args(argv)
    plan = json.loads(Path(args.plan).read_text())
    if args.orden == "validar":
        errores = validar_plan(plan)
        print(json.dumps({"ok": not errores, "errores": errores, "plan_sha256": huella_plan(plan)}, indent=1, ensure_ascii=False))
        return 0 if not errores else 1
    if args.orden == "mostrar":
        print("\n".join(mostrar(plan)))
        return 0
    _inhibido(argv)
    ejecutar(plan)
    return 0


def _inhibido(argv):
    """Se reejecuta bajo systemd-inhibit para que el portátil no se suspenda a mitad."""
    if os.environ.get("CAMPANA_INHIBIDA") == "1":
        return
    env = dict(os.environ, CAMPANA_INHIBIDA="1")
    cmd = ["systemd-inhibit", "--what=sleep:idle:handle-lid-switch", "--who=campana", "--why=medición de campaña", "--mode=block",
           sys.executable, str(Path(__file__).resolve()), *(argv if argv is not None else sys.argv[1:])]
    raise SystemExit(subprocess.call(cmd, env=env))


if __name__ == "__main__":
    sys.exit(main())
