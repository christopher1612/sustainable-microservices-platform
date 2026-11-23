"""Admisión de los datos y estructura de las trazas (01 §1.1 y §1.2).

De los spans de una observación 1.0.0 obtiene, por traza: el árbol (por ``padre`` o por una
referencia ``CHILD_OF``), las raíces, la raíz funcional, el estado de la traza (funcional, de
actividad propia, ambigua o huérfana), su operación, si es completa y nominal, y sus llamadas con
destino resuelto, punto de acceso, activación, clave de lectura, huella de respuesta y tamaños.

En una observación plana (sin referencia al padre, 01 §1.2.6) la raíz y las activaciones no son
observables: la operación sale de la declaración ``operacion_por_firma`` y la activación de
``activacion_unica``; los resultados quedan rotulados ``por_declaracion``.

Semántica de ``operacion_por_firma`` (la fija esta fase; f1-cierre, decisión 6): las firmas se
prueban en su orden y gana la primera que coincide. Una firma coincide si sus elementos aparecen,
en ese orden, como subsecuencia de las llamadas de la traza ordenadas por ``(inicio, id)``. Un
elemento es un punto de acceso (``POST /paymentAuth``, ``hipstershop.CartService/GetCart``) o, para
fijar el consumidor, ``consumidor: punto de acceso``. Una traza plana sin firma que coincida no
tiene operación y se trata como huérfana.
"""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from urllib.parse import urlsplit

HEX = re.compile(r"^[0-9a-fA-F]{8,}$")
UUID = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
METODOS_LECTURA_HTTP = ("GET", "HEAD")
CLASES_NO_APLICACION = ("almacen", "intermediario", "telemetria")
CLAVES_METODO = ("http.request.method", "http.method")
CLAVES_RUTA = ("url.path", "http.target", "http.path", "http.route")
CLAVES_URL = ("url.full", "http.url")
ERROR_OTEL = ("ERROR", "STATUS_CODE_ERROR")
RPC_OK = ("OK", "0")


@dataclass
class Llamada:
    """Un span cliente síncrono de un servicio de aplicación a otro distinto (01 §1.1)."""

    span: object
    u: str
    v: str
    destino_por: str
    ep: str | None
    traza: str
    ventana: str | None
    lectura: bool | None
    clave: str | None
    huella: tuple | None
    tamanos: dict
    activacion: object = None

    @property
    def inicio(self):
        return self.span.inicio_us

    @property
    def fin(self):
        return self.span.inicio_us + self.span.duracion_us

    @property
    def id(self):
        return self.span.span


@dataclass
class Traza:
    id: str
    estado: str  # funcional, propia, ambigua, huerfana, sin_operacion (plana sin firma declarada)
    ventana: str | None
    operacion: str | None = None
    completa: bool = False
    nominal: bool = False
    llamadas: list = field(default_factory=list)
    raices_extra_hoja: int = 0
    activaciones: Counter = field(default_factory=Counter)
    por_declaracion: bool = False


@dataclass
class Admision:
    """Lo que la admisión deja para las magnitudes y para la calidad del informe."""

    estructura: str
    trazas: dict
    llamadas: list
    descartes: Counter
    servidores: Counter  # spans server por (ventana, servicio), sin sondas de salud
    asincronas: Counter  # mensajes por (ventana, productor, consumidor)
    accesos: dict  # servicio -> {almacén o intermediario}
    emisores: set
    resolucion: dict  # servicio -> (µs, "declarada" | "inferida")
    spans_leidos: int
    duplicados: int
    advertencias: list
    sin_operacion_observable: bool = False


# ---------------------------------------------------------------- normalización (01 §1.1)


def plantilla(ruta, declaradas=()):
    """N(ruta): la primera plantilla declarada que coincide entera; si no, la regla por defecto."""
    ruta = (ruta or "").split("?", 1)[0]
    for declarada in declaradas:
        if re.fullmatch(declarada.regex, ruta):
            return declarada.plantilla
    segmentos = []
    for segmento in ruta.split("/"):
        if segmento and (segmento.isdigit() or HEX.match(segmento) or UUID.match(segmento)):
            segmentos.append("{id}")
        else:
            segmentos.append(segmento)
    return "/".join(segmentos) or "/"


def _atributo(span, claves):
    atributos = span.atributos or {}
    for clave in claves:
        valor = atributos.get(clave)
        if valor not in (None, ""):
            return str(valor)
    return None


def metodo_rpc(span):
    rpc = span.rpc
    if rpc is None or not (rpc.metodo or rpc.servicio):
        return None
    metodo = (rpc.metodo or "").lstrip("/")
    if rpc.servicio and "/" not in metodo:
        return f"{rpc.servicio}/{metodo}"
    return metodo or None


def _http(span):
    """(método, ruta sin normalizar, url) de un span HTTP, de los campos estructurados o de los atributos."""
    http = span.http
    metodo = (http.metodo if http else None) or _atributo(span, CLAVES_METODO)
    url = (http.url if http else None) or _atributo(span, CLAVES_URL)
    ruta = (http.ruta if http else None) or _atributo(span, CLAVES_RUTA)
    if ruta is None and url:
        ruta = urlsplit(url if "://" in url else f"//{url}").path or None
    return metodo, ruta, url


def punto_de_acceso(span, plantillas):
    """ep(σ): el método gRPC completo, o «MÉTODO plantilla» para HTTP; None si no se puede formar."""
    rpc = metodo_rpc(span)
    if rpc:
        return rpc
    metodo, ruta, _ = _http(span)
    if metodo is None and ruta is None:
        return None
    if span.http and span.http.ruta_plantilla:
        forma = span.http.ruta_plantilla
    else:
        forma = plantilla(ruta, plantillas)
    return f"{(metodo or '?').upper()} {forma}"


def es_salud(span, rutas_salud):
    rpc = metodo_rpc(span)
    if rpc and rpc in rutas_salud:
        return True
    _, ruta, _ = _http(span)
    return ruta is not None and ruta.split("?", 1)[0] in rutas_salud


def clave_http(span):
    """p(c) para HTTP: la ruta completa sin normalizar y la consulta con los parámetros ordenados (01 §1.1)."""
    _, ruta, url = _http(span)
    if url:
        partes = urlsplit(url if "://" in url else f"//{url}")
        ruta, consulta = partes.path or "/", partes.query
    elif ruta:
        ruta, _, consulta = ruta.partition("?")
    else:
        return None
    if consulta:
        ruta = ruta + "?" + "&".join(sorted(consulta.split("&")))
    return ruta


def es_error(span, raiz=False):
    """est(σ) = error (01 §1.1): indicador de error, HTTP ≥ 400 en la raíz y ≥ 500 en los demás, gRPC ≠ OK."""
    estado = span.estado
    if estado.error or _atributo(span, ("otel.status_code",)) in ERROR_OTEL:
        return True
    if estado.http is not None and estado.http >= (400 if raiz else 500):
        return True
    return estado.rpc is not None and estado.rpc not in RPC_OK


def es_lectura(span, metodos_lectura):
    """Lectura: GET o HEAD en HTTP; en gRPC, solo si la observación lo declara (None si no declara ninguno)."""
    rpc = metodo_rpc(span)
    if rpc:
        if rpc in metodos_lectura:
            return True
        return False if metodos_lectura else None
    metodo, _, _ = _http(span)
    if metodo is None:
        return None
    return metodo.upper() in METODOS_LECTURA_HTTP


def huella(span):
    """η(c): la huella registrada o, si solo hay tamaño de respuesta declarado, una huella de tamaño."""
    if span.huella_respuesta is not None:
        return (span.huella_respuesta.tipo, span.huella_respuesta.valor)
    tamanos = span.tamanos
    if tamanos is not None and tamanos.respuesta is not None:
        return ("tamano", str(tamanos.respuesta))
    return None


MARCA_TRUNCADO = "plataforma.truncado"


def truncado(span):
    """C3 (01 §1.2.3, 05 §5.2): el span lleva la marca de truncado que escribe la recolección."""
    return bool((span.atributos or {}).get(MARCA_TRUNCADO))


def tamanos_admisibles(span):
    """{peticion, respuesta}: bytes de carga útil sin comprimir, o el motivo por el que no se admiten."""
    tamanos = span.tamanos
    if tamanos is None:
        return {"peticion": None, "respuesta": None, "motivo": "sin_tamano"}
    if tamanos.unidad != "carga_util" or tamanos.comprimido:
        return {"peticion": None, "respuesta": None, "motivo": "no_es_carga_util_sin_comprimir"}
    return {"peticion": tamanos.peticion, "respuesta": tamanos.respuesta, "motivo": None}


# ---------------------------------------------------------------- admisión


class _Contexto:
    def __init__(self, documento):
        self.documento = documento
        self.ventanas = {v.id: v for v in documento.ventanas}
        clasificacion = documento.clasificacion_servicios
        self.clases = dict(clasificacion.clases)
        self.entrada = clasificacion.servicio_entrada
        self.propios = set(clasificacion.servicios_con_actividad_propia)
        puntos = documento.puntos_de_acceso
        self.plantillas = puntos.plantillas_ruta
        self.salud = set(puntos.rutas_salud)
        self.lectura = set(puntos.metodos_lectura)
        declaraciones = documento.declaraciones
        self.firmas = declaraciones.operacion_por_firma if declaraciones else None
        self.unicas = defaultdict(set)
        for entrada in (declaraciones.activacion_unica if declaraciones else None) or []:
            self.unicas[entrada.operacion].update(entrada.servicios)

    def clase(self, servicio, span=None):
        if servicio in self.clases:
            return self.clases[servicio]
        if span is not None:
            atributos = span.atributos or {}
            if atributos.get("db.system"):
                return "almacen"
            if atributos.get("messaging.system"):
                return "intermediario"
        return "aplicacion"


def admitir(leida):
    """Admisión de una observación leída (``modelo.ObservacionLeida``): devuelve una ``Admision``."""
    documento = leida.documento
    contexto = _Contexto(documento)
    descartes = Counter()
    unicos, duplicados = _deduplicar(leida.spans)
    if duplicados:
        descartes["duplicados"] += duplicados
    por_traza = defaultdict(list)
    for span in unicos:
        if span.ventana is None:
            descartes["fuera_de_ventana"] += 1
            continue
        por_traza[span.traza].append(span)
    estructura = documento.trazado.estructura if documento.trazado else "plana"
    admision = Admision(
        estructura=estructura,
        trazas={},
        llamadas=[],
        descartes=descartes,
        servidores=Counter(),
        asincronas=Counter(),
        accesos=defaultdict(set),
        emisores=set(),
        resolucion=_resoluciones(documento, unicos),
        spans_leidos=len(leida.spans),
        duplicados=duplicados,
        advertencias=[],
    )
    for traza_id in sorted(por_traza):
        spans = sorted(por_traza[traza_id], key=lambda s: (s.inicio_us, s.span, s.tipo))
        if estructura == "arbol":
            _traza_arbol(traza_id, spans, contexto, admision)
        else:
            _traza_plana(traza_id, spans, contexto, admision)
    if estructura != "arbol" and contexto.firmas is None:
        admision.sin_operacion_observable = True
        admision.advertencias.append(
            "observación plana sin operacion_por_firma: no hay operaciones observables (01 §1.2.6); "
            "R1 y R2 se abstienen con referencia_al_padre"
        )
    if any(ll.lectura is None for ll in admision.llamadas):
        admision.advertencias.append(
            "hay llamadas gRPC y la observación no declara metodos_lectura: no se toman como lecturas (01 §1.1)"
        )
    return admision


def _deduplicar(spans):
    """Un registro por identidad (traza, span, tipo); los idénticos repetidos se cuentan (P6)."""
    vistos = {}
    duplicados = 0
    for span in spans:
        anterior = vistos.get(span.identidad)
        if anterior is None:
            vistos[span.identidad] = span
        elif anterior == span:
            duplicados += 1
        else:
            # La lectura del modelo ya rechaza este caso; se repite aquí para entradas construidas a mano.
            raise ValueError(f"identidad {span.identidad} repetida con contenido distinto")
    return list(vistos.values()), duplicados


def _resoluciones(documento, spans):
    """ε(u): la declarada o la inferida de los inicios (99 % múltiplos de 1000 µs: 1000; si no, 1) (§1.3.1, E1)."""
    declaradas = documento.trazado.resolucion_us if documento.trazado else {}
    inicios = defaultdict(list)
    for span in spans:
        inicios[span.servicio].append(span.inicio_us)
    resolucion = {}
    for servicio in sorted(inicios):
        valor = declaradas.get(servicio)
        if isinstance(valor, int):
            resolucion[servicio] = (valor, "declarada")
            continue
        lista = inicios[servicio]
        multiplos = sum(1 for t in lista if t % 1000 == 0)
        resolucion[servicio] = (1000 if multiplos * 100 >= 99 * len(lista) else 1, "inferida")
    return resolucion


# ---------------------------------------------------------------- trazas con árbol


def _traza_arbol(traza_id, spans, contexto, admision):
    padre_de, hijos = _arbol(spans)
    raices = [s for s in spans if padre_de.get(id(s)) is None]
    if any(es_salud(r, contexto.salud) for r in raices):
        admision.descartes["trazas_salud"] += 1
        admision.descartes["salud"] += len(spans)
        return
    vivos = []
    for span in spans:
        if es_salud(span, contexto.salud):
            admision.descartes["salud"] += 1
        elif _es_telemetria(span, contexto):
            admision.descartes["telemetria"] += 1
        else:
            vivos.append(span)
    if not vivos:
        admision.descartes["trazas_vacias"] += 1
        return
    admision.emisores.update(s.servicio for s in vivos)
    vivos_ids = {id(s) for s in vivos}
    raices = [r for r in raices if id(r) in vivos_ids]
    candidatas = [r for r in raices if r.tipo == "server" and r.servicio == contexto.entrada]
    for span in vivos:
        if span.tipo == "server" and span.ventana:
            admision.servidores[(span.ventana, span.servicio)] += 1
    _asincronas(vivos, padre_de, admision)
    llamadas = _llamadas_arbol(vivos, padre_de, hijos, contexto, admision, traza_id)
    raiz = None
    if len(candidatas) > 1:
        estado = "ambigua"
    elif len(candidatas) == 1:
        estado, raiz = "funcional", candidatas[0]
    else:
        propias = [r for r in raices if r.tipo in ("client", "internal") and r.servicio in contexto.propios]
        estado, raiz = ("propia", propias[0]) if len(propias) == 1 and len(raices) == 1 else ("huerfana", None)
    ventana = (raiz or vivos[0]).ventana
    traza = Traza(id=traza_id, estado=estado, ventana=ventana, llamadas=llamadas)
    if raiz is not None:
        extra = [r for r in raices if r is not raiz]
        hoja = [r for r in extra if r.tipo == "server" and not any(h.tipo == "client" for h in hijos.get(id(r), ()))]
        traza.raices_extra_hoja = len(hoja)
        traza.operacion = _operacion(raiz, estado, contexto)
        traza.completa = (
            len(hoja) == len(extra)
            and all(_alcanza(ll.span, raiz, padre_de) for ll in llamadas)
            and not any(truncado(s) for s in vivos)
        )
        traza.nominal = not es_error(raiz, raiz=True) and not any(es_error(s) for s in vivos if s is not raiz)
        for llamada in llamadas:
            llamada.activacion = _activacion(llamada.span, raiz, padre_de)
        traza.activaciones = Counter(s.servicio for s in vivos if s.tipo in ("server", "consumer"))
    admision.trazas[traza_id] = traza
    admision.llamadas.extend(llamadas)


def _arbol(spans):
    """Padre efectivo de cada span (por identidad de objeto) e hijos de cada uno.

    Con el modelo B3 de Zipkin el span cliente y el servidor de una invocación comparten id: el padre
    del servidor es ese cliente, y un id referido por un hijo se resuelve al span de su mismo servicio.
    """
    por_id = defaultdict(list)
    for span in spans:
        por_id[span.span].append(span)
    padre_de = {}
    hijos = defaultdict(list)
    for span in spans:
        padre = None
        if span.tipo == "server":
            compartido = [s for s in por_id[span.span] if s.tipo == "client" and s.servicio != span.servicio]
            if compartido:
                padre = compartido[0]
        if padre is None:
            referido = span.padre
            if referido is None:
                referido = next((r.span for r in span.referencias or () if r.tipo == "CHILD_OF"), None)
            opciones = [s for s in por_id.get(referido, ()) if s is not span]
            if opciones:
                mismos = [s for s in opciones if s.servicio == span.servicio]
                padre = (mismos or sorted(opciones, key=lambda s: s.tipo != "client"))[0]
        padre_de[id(span)] = padre
        if padre is not None:
            hijos[id(padre)].append(span)
    return padre_de, hijos


def _es_telemetria(span, contexto):
    if contexto.clase(span.servicio) == "telemetria":
        return True
    return span.tipo == "client" and span.destino is not None and contexto.clase(span.destino.servicio) == "telemetria"


def _asincronas(vivos, padre_de, admision):
    """Aristas asíncronas u ⇒ v: un span consumer cuyo padre (o FOLLOWS_FROM) es un producer de otro servicio."""
    productores = {s.span: s for s in vivos if s.tipo == "producer"}
    for span in vivos:
        if span.tipo != "consumer":
            continue
        padre = padre_de.get(id(span))
        if padre is None or padre.tipo != "producer":
            referido = next((r.span for r in span.referencias or () if r.tipo == "FOLLOWS_FROM"), None)
            padre = productores.get(referido)
        if padre is not None and padre.servicio != span.servicio and span.ventana:
            admision.asincronas[(span.ventana, padre.servicio, span.servicio)] += 1


def _llamadas_arbol(vivos, padre_de, hijos, contexto, admision, traza_id):
    llamadas = []
    for span in vivos:
        if span.tipo != "client" or contexto.clase(span.servicio) != "aplicacion":
            continue
        destino = _destino_arbol(span, hijos)
        llamada = _llamada(span, destino, contexto, admision, traza_id)
        if llamada is not None:
            llamadas.append(llamada)
    return llamadas


def _destino_arbol(span, hijos):
    """(servicio, por): el servidor hijo en otro proceso; si no, el destino que registró la recolección."""
    for hijo in hijos.get(id(span), ()):
        if hijo.tipo == "server" and hijo.servicio != span.servicio:
            return hijo.servicio, "hijo_servidor"
    if span.destino is not None:
        return span.destino.servicio, span.destino.por
    return None


def _llamada(span, destino, contexto, admision, traza_id):
    if destino is None:
        admision.descartes["destino_no_resuelto"] += 1
        return None
    v, por = destino
    if v == span.servicio:
        admision.descartes["auto_llamada"] += 1
        return None
    clase = contexto.clase(v, span)
    if clase in ("almacen", "intermediario"):
        admision.accesos[span.servicio].add(v)
        return None
    if clase == "telemetria":
        admision.descartes["telemetria"] += 1
        return None
    lectura = es_lectura(span, contexto.lectura)
    clave = span.clave_lectura
    if clave is None and metodo_rpc(span) is None:
        clave = clave_http(span)
    return Llamada(
        span=span,
        u=span.servicio,
        v=v,
        destino_por=por,
        ep=punto_de_acceso(span, contexto.plantillas),
        traza=traza_id,
        ventana=span.ventana,
        lectura=lectura,
        clave=clave,
        huella=huella(span),
        tamanos=tamanos_admisibles(span),
    )


def _alcanza(span, raiz, padre_de):
    vistos = set()
    actual = span
    while actual is not None and id(actual) not in vistos:
        if actual is raiz:
            return True
        vistos.add(id(actual))
        actual = padre_de.get(id(actual))
    return False


def _activacion(cliente, raiz, padre_de):
    """a(c): el ancestro más cercano que es activación de u sin salir de spans de u; si no, la pseudoactivación."""
    u = cliente.servicio
    actual = cliente
    alto = cliente
    while actual is not None and actual.servicio == u:
        if actual.tipo in ("server", "consumer") or actual is raiz:
            return ("span", actual.span, actual.tipo)
        alto = actual
        actual = padre_de.get(id(actual))
    return ("pseudo", alto.span, alto.tipo)


def _operacion(raiz, estado, contexto):
    if estado == "propia":
        return f"propia {raiz.servicio} {plantilla(raiz.nombre)}"
    return punto_de_acceso(raiz, contexto.plantillas) or raiz.nombre


# ---------------------------------------------------------------- trazas planas (01 §1.2.6)


def _traza_plana(traza_id, spans, contexto, admision):
    vivos = []
    for span in spans:
        if es_salud(span, contexto.salud):
            admision.descartes["salud"] += 1
        elif _es_telemetria(span, contexto):
            admision.descartes["telemetria"] += 1
        else:
            vivos.append(span)
    if not vivos:
        admision.descartes["trazas_vacias"] += 1
        return
    admision.emisores.update(s.servicio for s in vivos)
    for span in vivos:
        if span.tipo == "server" and span.ventana:
            admision.servidores[(span.ventana, span.servicio)] += 1
    llamadas = []
    for span in vivos:
        if span.tipo != "client" or contexto.clase(span.servicio) != "aplicacion":
            continue
        destino = None if span.destino is None else (span.destino.servicio, span.destino.por)
        llamada = _llamada(span, destino, contexto, admision, traza_id)
        if llamada is not None:
            llamadas.append(llamada)
    operacion = _por_firma(llamadas, contexto.firmas)
    # Sin firma que coincida la traza no se puede atribuir: huérfana. Sin ninguna firma declarada, la
    # operación no es observable y la traza no se trata como propagación rota.
    estado = "funcional" if operacion is not None else ("huerfana" if contexto.firmas is not None else "sin_operacion")
    traza = Traza(id=traza_id, estado=estado, ventana=vivos[0].ventana)
    traza.llamadas = llamadas
    if operacion is not None:
        traza.operacion = operacion
        traza.por_declaracion = True
        traza.completa = True  # no verificable sin padre: se declara con la firma (resultado por_declaracion)
        traza.nominal = not any(es_error(s) for s in vivos)
        unicas = contexto.unicas.get(operacion, set())
        for llamada in llamadas:
            if llamada.u in unicas:
                llamada.activacion = ("unica", traza_id, llamada.u)
    admision.trazas[traza_id] = traza
    admision.llamadas.extend(llamadas)


def _por_firma(llamadas, firmas):
    if firmas is None:
        return None
    secuencia = [(ll.u, ll.ep) for ll in sorted(llamadas, key=lambda ll: (ll.inicio, ll.id))]
    for firma in firmas.firmas:
        if _subsecuencia(firma.secuencia, secuencia):
            return firma.operacion
    return None


def _subsecuencia(elementos, secuencia):
    posicion = 0
    for elemento in elementos:
        consumidor, separador, ep = elemento.partition(": ")
        if not separador:
            consumidor, ep = None, elemento
        while posicion < len(secuencia) and not (
            secuencia[posicion][1] == ep and (consumidor is None or secuencia[posicion][0] == consumidor)
        ):
            posicion += 1
        if posicion == len(secuencia):
            return False
        posicion += 1
    return True
