"""Registro del arnés de campañas (``entorno/campana.py``) → ventanas, métricas, energía y contexto.

El registro tiene la forma ``{"meta": {"params": plan, "plan_sha256", "confinamiento", …}, "steps": {id:
paso}}``. Cada paso de tipo ``window`` guarda sus intentos; se toma el último. De cada ventana medida:

- ventanas: la meseta ``[utc_open, utc_close)`` (``silencio`` si el nivel es sin carga), el arranque de
  la rampa anterior (``rampa_s`` del plan) y el drenaje posterior si se alcanzó (``drain.drain_s``);
  un paso ``idle`` es una ventana de reposo; ``trazado`` es el campo ``tracing`` de la fila;
- métricas por pod (filas con ``lecturas``, la captura completa de ``documentacion/mejora/entorno/captura.md``):
  ``cpu.stat`` completo, memoria (``memory.current`` muestreado, ``memory.stat``, PSI) y contadores
  (``instructions``, ``cycles``, ``ref_cycles``, ``time_enabled``, ``time_running``) en los **dos bordes**
  exactos de la ventana, con el cgroup, el nodo y el límite de CPU del pod: ``lectura: {nivel: pod,
  bordes: lecturas}``; un contador de CPU que baja es un reinicio;
- métricas por servicio (filas antiguas, sin ``lecturas``): el arnés guarda la **diferencia** en la ventana, sumada por servicio, de
  ``cpu.stat`` (``usage``, ``nr_throttled``, ``throttled``), de la memoria (``memory.stat``,
  ``memory.events``, ``memory.pressure``; ``memory.current`` solo al final) y de los contadores
  ``instructions`` y ``cycles``. Se escriben con ``lectura: {nivel: servicio, bordes: diferencia}`` y
  los campos que el arnés no guarda (``nr_periods``, el cgroup, ``ciclos_ref``, ``time_enabled``,
  ``time_running``, el límite de CPU si no hay manifiestos) en ``no_registrados``: el motor los trata
  como desconocidos (05 §5.2, versión 1.1.0);
- energía: ``energy_uj`` de RAPL en los dos bordes con ``max_energy_range_uj`` por dominio (un contador
  que baja dio la vuelta una vez: ``desbordes = 1``); en las filas antiguas, los julios de la diferencia;
- conteo externo de la unidad funcional: los pedidos del generador en la ventana
  (``journeys.orders_in_window``), con el registro del generador y su huella;
- reinicio: un pod del servicio en ``restart_problems``, o un contador de CPU del pod que baja;
- anfitrión: turbo, gobernador y EPP de las muestras de la ventana; el resto de ``meta.anfitrion``
  (perfiles, SMT, frecuencias, cpuset de los nodos, afinidad del arnés); cpuset del generador del
  confinamiento o, sin él, la afinidad registrada del generador; ``perf_event_paranoid``,
  ``swappiness``, ``nmi_watchdog``, núcleo y modelo del registro de precondiciones;
- carga: generador abierto con la tasa de los niveles con carga (y del censo), semilla y cardinalidad de
  las claves (``generator.keys``, ``generador.claves``); el nombre del generador sale de
  ``meta.generador.ruta`` (el archivo del generador del plan, sin extensión) para las ventanas y de
  ``generador.emisor`` para el censo (``generador_abierto`` en los registros anteriores, que no lo
  guardan); el arranque del censo (``arranque_s``, ``viajes_arranque``) queda en la carga;
- imágenes: las de la fila, con el digest de ``status.containerStatuses[].imageID`` de los volcados de pods;
- protocolo: id del plan, brazo, nivel y bloque.

Un censo (paso ``census``) nombra su volcado de Jaeger (``archivo_trazas``, con su huella, su consulta y su
límite) y su intervalo de carga (``carga_us``), que es su meseta. Si el censo funde varias consultas
(``consultas``, una por servicio en Online Boutique), la fuente las registra por separado. ``meta.sistema``
(o el ``sistema`` del censo) se contrasta con el de las declaraciones.
"""

import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.tipos import ErrorDeValidacion
else:
    from modelo import archivos
    from modelo.tipos import ErrorDeValidacion

VENTANA_POR_DEFECTO = {"reposo_s": 30, "rampa_s": 30, "medida_s": 180, "drenaje_max_s": 120}
EPOCA = datetime(1970, 1, 1, tzinfo=timezone.utc)
CAMPOS_MEMORIA = ("pgfault", "pgmajfault", "workingset_refault_anon", "workingset_refault_file", "pswpin", "pswpout")
NO_REGISTRADOS_CPU = ["cgroup", "cpu.nr_periods"]
NO_REGISTRADOS_PERF = ["perf.ciclos_ref", "perf.time_enabled", "perf.time_running"]
CAMPOS_CPU = ("usage_usec", "nr_periods", "nr_throttled", "throttled_usec")
CAMPOS_PERF = (("instrucciones", "instructions"), ("ciclos", "cycles"), ("ciclos_ref", "ref_cycles"), ("time_enabled", "time_enabled"), ("time_running", "time_running"))
DOMINIOS_RAPL = ("package", "core", "uncore", "dram", "psys")


def us_de_utc(texto):
    """Microsegundos desde la época de una marca ISO 8601 del arnés («2026-11-15T00:55:21.772753Z»), exactos."""
    instante = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    if instante.tzinfo is None:
        instante = instante.replace(tzinfo=timezone.utc)
    return (instante - EPOCA) // timedelta(microseconds=1)


def leer_registro(ruta):
    """(registro, sha256) de un registro del arnés.

    También admite la salida de ``frontend_trazas/censo.py --out`` (un censo suelto): se lee como un
    registro con un único paso de censo llamado ``censo``.
    """
    datos, sha = archivos.leer_json(ruta)
    if isinstance(datos, dict) and "steps" not in datos and "enlaces_front_end" in datos:
        return {"meta": {"params": {}}, "steps": {"censo": {"type": "census", **datos}}}, sha
    if not isinstance(datos, dict) or not isinstance(datos.get("steps"), dict) or not isinstance(datos.get("meta"), dict):
        raise ErrorDeValidacion("se espera un registro del arnés: un objeto con «meta» y «steps»", archivo=ruta, categoria="formato")
    return datos, sha


def fila_de(paso):
    """La fila final de un paso de ventana (último intento), o el paso mismo si no tiene intentos."""
    intentos = paso.get("attempts")
    if isinstance(intentos, list) and intentos:
        return intentos[-1]
    return paso


def ventanas_medidas(registro, brazo=None, nivel=None, pasos=None, incluir_invalidas=False):
    """[(id, fila)] de las ventanas medidas del registro que cumplen los filtros, en orden de apertura."""
    salida = []
    for sid, paso in registro["steps"].items():
        if not isinstance(paso, dict) or paso.get("type") != "window":
            continue
        if pasos is not None and sid not in pasos:
            continue
        fila = fila_de(paso)
        if brazo is not None and fila.get("arm", fila.get("copy")) != brazo:
            continue
        if nivel is not None and fila.get("level") != nivel:
            continue
        if not incluir_invalidas and not fila.get("valid", paso.get("valid")):
            continue
        if not fila.get("utc_open") or not fila.get("utc_close"):
            continue
        salida.append((fila.get("step_id") or sid, fila))
    return sorted(salida, key=lambda par: us_de_utc(par[1]["utc_open"]))


def reposos(registro, pasos=None):
    """[(id, paso)] de los pasos de reposo (``idle``) con sus bordes."""
    salida = []
    for sid, paso in registro["steps"].items():
        if isinstance(paso, dict) and paso.get("type") == "idle" and paso.get("utc_open") and paso.get("utc_close"):
            if pasos is None or sid in pasos:
                salida.append((sid, paso))
    return sorted(salida, key=lambda par: us_de_utc(par[1]["utc_open"]))


def parametros_ventana(registro):
    return dict(VENTANA_POR_DEFECTO, **((registro["meta"].get("params") or {}).get("ventana") or {}))


def ventanas(registro, filas, idle=()):
    """Ventanas de la observación (forma JSON) para las filas medidas y los reposos dados."""
    rampa_us = int(round(parametros_ventana(registro)["rampa_s"] * 1_000_000))
    salida = []
    for sid, fila in filas:
        abre, cierra = us_de_utc(fila["utc_open"]), us_de_utc(fila["utc_close"])
        trazado = bool(fila.get("tracing"))
        sin_carga = bool(fila.get("idle_level"))
        if not sin_carga and rampa_us > 0:
            salida.append({"id": f"{sid}-arranque", "tramo": "arranque", "inicio_us": abre - rampa_us, "fin_us": abre, "trazado": trazado})
        salida.append({"id": sid, "tramo": "silencio" if sin_carga else "meseta", "inicio_us": abre, "fin_us": cierra, "trazado": trazado})
        drenaje = fila.get("drain") or {}
        if drenaje.get("ok") and drenaje.get("drain_s"):
            salida.append({"id": f"{sid}-drenaje", "tramo": "drenaje", "inicio_us": cierra, "fin_us": cierra + int(round(drenaje["drain_s"] * 1_000_000)), "trazado": trazado})
    for sid, paso in idle:
        salida.append({"id": sid, "tramo": "reposo", "inicio_us": us_de_utc(paso["utc_open"]), "fin_us": us_de_utc(paso["utc_close"]), "trazado": False})
    return sorted(salida, key=lambda v: v["inicio_us"])


def _bordes(delta, escala=1):
    valor = int(round((delta or 0) * escala))
    return {"inicio": 0, "fin": max(valor, 0)}


def _reiniciados(fila, servicio):
    patron = re.compile(rf"(?:^|/){re.escape(servicio)}-[a-z0-9]+-[a-z0-9]+(?::|$)")
    return any(patron.search(str(problema).split(" ")[0]) for problema in fila.get("restart_problems") or [])


def metricas(filas, limites=None):
    """Registros ``MetricaServicio`` (forma JSON) de las filas del arnés, por servicio y ventana.

    ``limites`` es ``{servicio: milinúcleos o None}`` de los manifiestos; sin él el límite de CPU no
    está registrado (y G1b no puede evaluarse).
    """
    salida = []
    for sid, fila in filas:
        pods = (fila.get("lecturas") or {}).get("pods")
        if isinstance(pods, dict) and pods:
            salida.extend(metricas_por_pod(sid, fila, limites))
            continue
        ns = fila.get("namespace")
        cpu = ((fila.get("counters") or {}).get("cpu") or {}).get(ns) or {}
        memoria = (fila.get("memory") or {}).get("por_servicio") or {}
        perf = (fila.get("perf") or {}).get("por_servicio") or {}
        for servicio in sorted(cpu):
            if servicio.startswith("_"):
                continue
            uso = cpu[servicio]
            mem = memoria.get(servicio)
            no_registrados = list(NO_REGISTRADOS_CPU)
            if mem is None:
                no_registrados += ["memoria.current_muestras"] + [f"memoria.{c}" for c in CAMPOS_MEMORIA] + ["memoria.psi_some_total_us", "memoria.psi_full_total_us"]
                mem = {}
            contadores = perf.get(servicio)
            if contadores is not None:
                no_registrados += NO_REGISTRADOS_PERF
            limite = None
            if limites is None or servicio not in limites:
                no_registrados.append("limite_cpu_milinucleos")
            else:
                limite = limites[servicio]
            salida.append(
                {
                    "ventana": sid,
                    "servicio": servicio,
                    "pod": servicio,
                    "contenedor": "todos",
                    "cgroup": "no_registrado",
                    "cpu": {
                        "usage_usec": _bordes(uso.get("cpu_s"), 1_000_000),
                        "nr_periods": _bordes(0),
                        "nr_throttled": _bordes(uso.get("nr_throttled")),
                        "throttled_usec": _bordes(uso.get("throttled_s"), 1_000_000),
                    },
                    "memoria": {
                        "current_muestras": [int(mem["current_fin"])] if mem.get("current_fin") is not None else [],
                        **{c: _bordes(mem.get(c)) for c in CAMPOS_MEMORIA},
                        "psi_some_total_us": _bordes(mem.get("psi_some_us")),
                        "psi_full_total_us": _bordes(mem.get("psi_full_us")),
                    },
                    "perf": None
                    if contadores is None
                    else {
                        "instrucciones": _bordes(contadores.get("instructions")),
                        "ciclos": _bordes(contadores.get("cycles")),
                        "ciclos_ref": _bordes(0),
                        "time_enabled": _bordes(0),
                        "time_running": _bordes(0),
                    },
                    "red": None,
                    "limite_cpu_milinucleos": limite,
                    "reiniciado": _reiniciados(fila, servicio),
                    "lectura": {"nivel": "servicio", "bordes": "diferencia", "no_registrados": sorted(set(no_registrados))},
                }
            )
    return salida


def _entero_no_negativo(valor):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    valor = int(round(valor))
    return valor if valor >= 0 else None


def _par(bordes, campo, subcampo=None):
    """(inicio, fin) de un campo en ``{inicio: {...}, fin: {...}}``, o None si falta en algún borde."""
    valores = []
    for borde in ("inicio", "fin"):
        lectura = (bordes or {}).get(borde)
        if not isinstance(lectura, dict):
            return None
        if subcampo is not None:
            lectura = lectura.get(subcampo)
            if not isinstance(lectura, dict):
                return None
        valor = _entero_no_negativo(lectura.get(campo))
        if valor is None:
            return None
        valores.append(valor)
    return tuple(valores)


def metricas_por_pod(sid, fila, limites=None):
    """Registros ``MetricaServicio`` (forma JSON) de las lecturas por pod de una fila, en los dos bordes."""
    salida = []
    ns_fila = fila.get("namespace")
    for clave in sorted(fila["lecturas"]["pods"]):
        pod = fila["lecturas"]["pods"][clave]
        if not isinstance(pod, dict):
            continue
        ns, _, nombre = clave.rpartition("/")
        if ns_fila and ns and ns != ns_fila:
            continue
        servicio = pod.get("servicio") or re.sub(r"-[a-z0-9]{6,10}-[a-z0-9]{5}$", "", nombre)
        no_registrados, retrocede = [], False
        cero = {"inicio": 0, "fin": 0}
        cpu = {}
        for campo in CAMPOS_CPU:
            par = _par(pod.get("cpu"), campo)
            if par is None:
                cpu[campo] = cero
                no_registrados.append(f"cpu.{campo}")
                continue
            retrocede = retrocede or (campo in ("usage_usec", "nr_periods") and par[1] < par[0])
            cpu[campo] = {"inicio": par[0], "fin": par[1]}
        memoria_pod = pod.get("memoria") or {}
        muestras = [_entero_no_negativo(m[1]) for m in memoria_pod.get("muestras_current") or [] if isinstance(m, (list, tuple)) and len(m) == 2]
        muestras = [m for m in muestras if m is not None]
        if not muestras:
            par = _par(memoria_pod, "current")
            muestras = list(par) if par is not None else []
        if not muestras:
            no_registrados.append("memoria.current_muestras")
        memoria = {"current_muestras": muestras}
        for campo in CAMPOS_MEMORIA:
            par = _par(memoria_pod, campo, "stat")
            memoria[campo] = cero if par is None else {"inicio": par[0], "fin": par[1]}
            if par is None:
                no_registrados.append(f"memoria.{campo}")
        for campo, origen in (("psi_some_total_us", "psi_some_us"), ("psi_full_total_us", "psi_full_us")):
            par = _par(memoria_pod, origen)
            memoria[campo] = cero if par is None else {"inicio": par[0], "fin": par[1]}
            if par is None:
                no_registrados.append(f"memoria.{campo}")
        perf = None
        if isinstance(pod.get("perf"), dict):
            perf = {}
            for campo, origen in CAMPOS_PERF:
                par = _par(pod["perf"], origen)
                perf[campo] = cero if par is None else {"inicio": par[0], "fin": par[1]}
                if par is None:
                    no_registrados.append(f"perf.{campo}")
        if "limite_cpu_milinucleos" in pod:
            limite = _entero_no_negativo(pod["limite_cpu_milinucleos"])
        elif limites is not None and servicio in limites:
            limite = limites[servicio]
        else:
            limite = None
            no_registrados.append("limite_cpu_milinucleos")
        cgroup = pod.get("cgroup")
        if not cgroup:
            no_registrados.append("cgroup")
        salida.append(
            {
                "ventana": sid,
                "servicio": servicio,
                "pod": nombre,
                "contenedor": "todos",
                "cgroup": cgroup or "no_registrado",
                "cpu": cpu,
                "memoria": memoria,
                "perf": perf,
                "red": None,
                "limite_cpu_milinucleos": limite,
                "reiniciado": retrocede or _pod_reiniciado(fila, nombre),
                "lectura": {"nivel": "pod", "bordes": "lecturas", "no_registrados": sorted(set(no_registrados))},
            }
        )
    return salida


def _pod_reiniciado(fila, pod):
    return any(str(problema).split(" ")[0].rstrip(":").rpartition("/")[2] == pod for problema in fila.get("restart_problems") or [])


def energia(filas):
    """Registros ``RegistroEnergia`` (forma JSON): RAPL de cada ventana por dominio, en los bordes si se registraron.

    Con lecturas en los bordes, un contador que baja dio la vuelta: ``desbordes = 1``. Más de una vuelta
    en una ventana no es posible en la práctica (``max_energy_range_uj`` del i7-9750H es 262 143 J, más de
    una hora a la potencia máxima del paquete); un contador que baja sin rango registrado deja la energía
    de ese dominio sin registrar.
    """
    salida = []
    for sid, fila in filas:
        rapl = (fila.get("lecturas") or {}).get("rapl")
        if isinstance(rapl, dict) and isinstance(rapl.get("energy_uj"), dict):
            salida.extend(_energia_bordes(sid, rapl))
            continue
        julios = (fila.get("counters") or {}).get("rapl_j") or {}
        for dominio in ("package", "core", "uncore", "dram", "psys"):
            if julios.get(dominio) is None:
                continue
            salida.append(
                {
                    "ventana": sid,
                    "dominio": dominio,
                    "energia_uj_inicio": 0,
                    "energia_uj_fin": max(int(round(julios[dominio] * 1_000_000)), 0),
                    "max_energy_range_uj": 0,
                    "desbordes": 0,
                    "lectura": {"nivel": "anfitrion", "bordes": "diferencia", "no_registrados": ["desbordes", "max_energy_range_uj"]},
                }
            )
    return salida


def _energia_bordes(sid, rapl):
    salida = []
    energia_uj = rapl["energy_uj"]
    rangos = rapl.get("max_energy_range_uj") or {}
    for dominio in DOMINIOS_RAPL:
        inicio = _entero_no_negativo(((energia_uj.get("inicio") or {}).get(dominio)))
        fin = _entero_no_negativo(((energia_uj.get("fin") or {}).get(dominio)))
        if inicio is None or fin is None:
            continue
        rango = _entero_no_negativo(rangos.get(dominio))
        no_registrados = []
        if rango is None:
            no_registrados.append("max_energy_range_uj")
            rango = 0
            if fin < inicio:
                no_registrados.append("desbordes")
        salida.append(
            {
                "ventana": sid,
                "dominio": dominio,
                "energia_uj_inicio": inicio,
                "energia_uj_fin": fin,
                "max_energy_range_uj": rango,
                "desbordes": 1 if fin < inicio else 0,
                "lectura": {"nivel": "anfitrion", "bordes": "lecturas", "no_registrados": no_registrados},
            }
        )
    return salida


def buscar_archivo(nombre, base, sha256=None):
    """Ruta existente de un archivo que el registro nombra: relativa al registro, junto a él o en una de sus
    carpetas. Nunca relativa al directorio de trabajo: la observación no debe depender de dónde se lanza.

    Con ``sha256`` (la huella que el registro guarda) gana el primer candidato que la cumple: dos registros en el
    mismo directorio pueden tener en sus carpetas archivos del mismo nombre (V1, `validacionV1.md` §6.4). Si
    ninguno la cumple, se devuelve el primero que existe y quien llama rechaza la huella."""
    if not nombre:
        return None
    ruta = Path(nombre)
    candidatos = [ruta] if ruta.is_absolute() else [Path(base) / ruta, Path(base) / ruta.name]
    if not ruta.is_absolute():
        candidatos += sorted(p / ruta.name for p in Path(base).iterdir() if p.is_dir()) if Path(base).is_dir() else []
    existentes = [c for c in candidatos if c.is_file()]
    if sha256:
        coincide = next((c for c in existentes if archivos.sha256_de_archivo(c) == sha256), None)
        if coincide is not None:
            return coincide
    return existentes[0] if existentes else None


def conteo_externo(filas, base=None, avisos=None):
    """Conteo externo de la unidad funcional por ventana: los pedidos del generador en la meseta.

    Con ``base`` (el directorio del registro) cada conteo nombra el registro del generador y su huella
    (``generator_log``, ``generator_log_sha256``); si el archivo está, la huella se comprueba.
    """
    salida = []
    for sid, fila in filas:
        pedidos = (fila.get("journeys") or {}).get("orders_in_window")
        if fila.get("idle_level"):
            pedidos = 0
        if not isinstance(pedidos, int) or isinstance(pedidos, bool):
            continue
        conteo = {"ventana": sid, "conteo": pedidos, "fuente": "generador"}
        sha = fila.get("generator_log_sha256")
        if base is not None and sha and not fila.get("idle_level"):
            ruta = buscar_archivo(fila.get("generator_log"), base, sha)
            if ruta is not None:
                if archivos.sha256_de_archivo(ruta) != sha:
                    raise ErrorDeValidacion(f"el registro del generador {ruta.name} no coincide con su sha256", f"steps.{sid}.generator_log_sha256", categoria="huella")
                conteo["archivo"] = ruta
            elif avisos is not None:
                avisos.append(f"{sid}: no se encuentra el registro del generador {fila.get('generator_log')}; su huella queda sin comprobar")
            conteo["sha256"] = sha
        salida.append(conteo)
    return salida


def _unico(valores):
    distintos = {v for v in valores if v is not None}
    return distintos.pop() if len(distintos) == 1 else None


def lista_cpus(cpus):
    """[0, 1, 2, 5] → «0-2,5»; None si no es una lista de enteros."""
    if not isinstance(cpus, list) or not cpus or not all(isinstance(c, int) and not isinstance(c, bool) for c in cpus):
        return None
    tramos, inicio, previo = [], None, None
    for cpu in sorted(set(cpus)):
        if previo is not None and cpu == previo + 1:
            previo = cpu
            continue
        if inicio is not None:
            tramos.append(f"{inicio}-{previo}" if previo != inicio else str(inicio))
        inicio = previo = cpu
    tramos.append(f"{inicio}-{previo}" if previo != inicio else str(inicio))
    return ",".join(tramos)


def _de_lista(valor):
    """Un valor de ``meta.anfitrion`` que puede venir como lista de las CPU: el único, o None."""
    if isinstance(valor, list):
        return _unico(valor)
    return valor


def anfitrion(registro, filas, precondiciones=None):
    """Estado del anfitrión (forma JSON) y los avisos de lo que no coincide entre ventanas o con la cabecera."""
    avisos = []
    turbos, gobernadores, epps = [], [], []
    for _, fila in filas:
        host = fila.get("host") or {}
        turbos += list(host.get("no_turbo") or [])
        gobernadores += list(host.get("governor") or [])
        epps += list(host.get("epp") or [])
    cabecera = registro["meta"].get("anfitrion") if isinstance(registro["meta"].get("anfitrion"), dict) else {}
    for nombre, vistos, en_cabecera in (("no_turbo", turbos, cabecera.get("no_turbo")), ("el gobernador", gobernadores, cabecera.get("gobernador")), ("el EPP", epps, cabecera.get("epp"))):
        if len(set(vistos)) > 1:
            avisos.append(f"{nombre} cambió entre ventanas: {sorted(set(vistos))}")
        cabecera_valor = _de_lista(en_cabecera)
        if vistos and cabecera_valor is not None and len(set(vistos)) == 1 and vistos[0] != cabecera_valor:
            avisos.append(f"{nombre} de las ventanas ({vistos[0]}) no coincide con la cabecera del registro ({cabecera_valor})")
    no_turbo = _unico(turbos) if turbos else _de_lista(cabecera.get("no_turbo"))
    gobernador = _unico(gobernadores) if gobernadores else _de_lista(cabecera.get("gobernador"))
    epp = _unico(epps) if epps else _de_lista(cabecera.get("epp"))
    valores = {}
    for comprobacion in (precondiciones or {}).get("comprobaciones") or []:
        valores[comprobacion.get("nombre")] = comprobacion.get("valor")
    for clave in ("perf_event_paranoid", "nmi_watchdog", "swappiness", "kernel", "modelo"):
        if valores.get(clave) is None and cabecera.get(clave) is not None:
            valores[clave] = cabecera[clave]
    confinamiento = registro["meta"].get("confinamiento") or {}
    cpuset = confinamiento.get("generador") if isinstance(confinamiento, dict) else None
    if cpuset is None:
        afinidades = {lista_cpus((fila.get("generator") or {}).get("cpus")) for _, fila in filas if not fila.get("idle_level")} - {None}
        if len(afinidades) == 1:
            cpuset = afinidades.pop()
        elif len(afinidades) > 1:
            avisos.append(f"la afinidad del generador cambió entre ventanas: {sorted(afinidades)}")
    salida = {
        "no_turbo": None if no_turbo is None else bool(no_turbo),
        "perf_event_paranoid": valores.get("perf_event_paranoid"),
        "nmi_watchdog": valores.get("nmi_watchdog"),
        "swappiness": valores.get("swappiness"),
        "gobernador": gobernador,
        "cpuset_generador": cpuset,
        "kernel": valores.get("kernel"),
        "modelo": valores.get("modelo"),
    }
    nodos = cabecera.get("cpuset_nodos")
    opcionales = {
        "epp": epp,
        "perfil_energia": cabecera.get("perfil_energia"),
        "perfil_plataforma": cabecera.get("perfil_plataforma"),
        "smt": cabecera.get("smt"),
        "cpus_en_linea": cabecera.get("cpus_en_linea"),
        "frecuencia_min_khz": _de_lista(cabecera.get("frecuencia_min_khz")),
        "frecuencia_max_khz": _de_lista(cabecera.get("frecuencia_max_khz")),
        "cpuset_nodos": {n: {"cpus": (v or {}).get("cpus"), "efectivo": (v or {}).get("efectivo")} for n, v in sorted(nodos.items())} if isinstance(nodos, dict) and nodos else None,
        "afinidad_arnes": lista_cpus(cabecera.get("afinidad_arnes")),
    }
    salida.update({k: v for k, v in opcionales.items() if v is not None})
    return salida, avisos


def _cardinalidad(claves, cuentas_generador=None):
    """{cuentas, productos} distintos de una asignación de claves del generador (``generator.keys``)."""
    salida = {}
    if isinstance(claves, dict):
        for nombre, campo in (("cuentas", "cuentas_distintas"), ("productos", "productos_distintos")):
            valor = claves.get(campo)
            if isinstance(valor, int) and not isinstance(valor, bool):
                salida[nombre] = valor
    if "cuentas" not in salida and isinstance(cuentas_generador, int) and not isinstance(cuentas_generador, bool):
        salida["cuentas"] = cuentas_generador
    return salida


def carga(registro, filas, censo=None, avisos=None):
    """Carga abierta del generador (forma JSON): la de los niveles con carga y, si se da, la del censo.

    Las ventanas sin carga (silencio) no cuentan para la tasa. La cardinalidad de las claves sale de la
    asignación registrada (``generator.keys`` de cada fila, ``generador.claves`` del censo): cuentas y
    productos distintos; sin ella, las cuentas del generador.
    """
    avisos = [] if avisos is None else avisos
    con_carga = [fila for _, fila in filas if not fila.get("idle_level")]
    tasas, semillas, cardinalidades, nombres = set(), set(), [], set()
    if con_carga:
        nombres.add(nombre_generador(registro))
    for fila in con_carga:
        if isinstance(fila.get("rate"), (int, float)) and not isinstance(fila.get("rate"), bool):
            tasas.add(float(fila["rate"]))
        generador = fila.get("generator") or {}
        semilla = fila.get("seed", generador.get("seed"))
        if semilla is not None:
            semillas.add(semilla)
        cardinalidades.append(_cardinalidad(generador.get("keys"), generador.get("accounts")))
    if censo is not None:
        generador = censo.get("generador") or {}
        tasa = generador.get("tasa")
        if tasa is None:
            plan = next((p for p in (registro["meta"].get("params") or {}).get("pasos") or [] if p.get("tipo") == "censo"), {})
            tasa = plan.get("tasa")
        if isinstance(tasa, (int, float)) and not isinstance(tasa, bool) and tasa > 0:
            tasas.add(float(tasa))
        if generador.get("semilla") is not None:
            semillas.add(generador["semilla"])
        cardinalidades.append(_cardinalidad(generador.get("claves"), generador.get("cuentas")))
        nombres.add(generador.get("emisor") if isinstance(generador.get("emisor"), str) and generador.get("emisor") else nombre_generador(registro))
    tasa = tasas.pop() if len(tasas) == 1 else None
    if len(tasas) > 1:
        avisos.append(f"tasas distintas entre las ventanas con carga y el censo ({sorted(tasas)}): la carga no declara una tasa")
    cardinalidad = {}
    for nombre in sorted({k for c in cardinalidades for k in c}):
        valores = {c.get(nombre) for c in cardinalidades}
        if len(valores) == 1:
            cardinalidad[nombre] = valores.pop()
        else:
            avisos.append(f"{nombre} distintas entre ventanas ({sorted(v for v in valores if v is not None)}): no se registran en la cardinalidad de claves")
    if len(nombres) > 1:
        avisos.append(f"generadores distintos entre las ventanas con carga y el censo ({sorted(nombres)}): la carga no declara un generador")
    salida = {
        "generador": nombres.pop() if len(nombres) == 1 else (None if nombres else POR_OMISION_GENERADOR),
        "modelo": "abierto" if tasa is not None else None,
        "tasa": tasa,
        "usuarios": None,
        "cardinalidad_claves": cardinalidad,
        "semilla": semillas.pop() if len(semillas) == 1 else None,
    }
    if censo is not None:
        salida.update(_arranque(censo, avisos))
    return salida


POR_OMISION_GENERADOR = "generador_abierto"


def nombre_generador(registro):
    """Nombre del generador del plan: el archivo de ``meta.generador.ruta`` sin extensión.

    Los registros anteriores a la generalización del arnés no guardan ``meta.generador`` y todos usaron
    ``generador_abierto``.
    """
    ruta = (registro["meta"].get("generador") or {}).get("ruta")
    if isinstance(ruta, str) and ruta:
        return Path(ruta).stem
    return POR_OMISION_GENERADOR


def _arranque(censo, avisos):
    """{arranque_s, viajes_arranque} del resumen del censo, si los registra (observación 1.4.0)."""
    salida = {}
    arranque = censo.get("arranque_s")
    if isinstance(arranque, (int, float)) and not isinstance(arranque, bool):
        if arranque < 0:
            avisos.append(f"arranque_s negativo en el censo ({arranque}): no se registra")
        else:
            salida["arranque_s"] = float(arranque)
            viajes = censo.get("viajes_arranque")
            if isinstance(viajes, int) and not isinstance(viajes, bool) and viajes >= 0:
                salida["viajes_arranque"] = viajes
    return salida


def sistema_registrado(registro, censo=None):
    """El sistema que declara el registro (``meta.sistema``, o el del censo); None en los registros anteriores."""
    for valor in ((registro["meta"] or {}).get("sistema"), (censo or {}).get("sistema")):
        if isinstance(valor, str) and valor:
            return valor
    return None


def protocolo(registro, filas, archivo=None, sha256=None, commit=None):
    """Protocolo (forma JSON): id del plan, brazo, nivel y bloque de las ventanas."""
    plan = registro["meta"].get("params") or {}
    brazos = sorted({fila.get("arm", fila.get("copy")) for _, fila in filas} - {None})
    niveles = sorted({fila.get("level") for _, fila in filas} - {None})
    bloques = sorted({fila.get("block") for _, fila in filas} - {None}, key=str)
    return {
        "id": plan.get("nombre") or plan.get("name"),
        "archivo": archivo,
        "sha256": sha256,
        "commit": commit,
        "condicion": ",".join(brazos) or None,
        "nivel_carga": niveles[0] if len(niveles) == 1 else (",".join(niveles) or None),
        "repeticion": None,
        "bloque": bloques[0] if len(bloques) == 1 else (",".join(str(b) for b in bloques) or None),
    }


def imagenes(filas, digests=None):
    """Imágenes por servicio de las filas, con el digest de los volcados de pods (``{(servicio, imagen): {digest}}``).

    Una imagen sin volcado que la muestre queda con ``digest: null``; una con dos digests distintos se
    lista dos veces (la imagen cambió entre volcados).
    """
    digests = digests or {}
    vistas = {}
    for _, fila in filas:
        for servicio, lista in (fila.get("images") or {}).items():
            vistas.setdefault(servicio, set()).update(lista)
    for servicio, imagen in digests:
        vistas.setdefault(servicio, set()).add(imagen)
    salida = []
    for servicio in sorted(vistas):
        for imagen in sorted(vistas[servicio]):
            for digest in sorted(digests.get((servicio, imagen)) or [None]):
                salida.append({"servicio": servicio, "imagen": imagen, "digest": digest})
    return salida


def censo(registro, paso):
    """El resumen de un paso de censo del registro."""
    datos = registro["steps"].get(paso)
    if not isinstance(datos, dict) or datos.get("type") != "census":
        raise ErrorDeValidacion(f"no hay un paso de censo {paso!r} en el registro", "steps", categoria="dato")
    return datos


def ruta_relativa(ruta, base):
    """Ruta de un archivo relativa al directorio de la observación (estable, para la huella del documento)."""
    import os

    return Path(os.path.relpath(Path(ruta).resolve(), Path(base).resolve())).as_posix()
