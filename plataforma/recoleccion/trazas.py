"""Lectores de trazas: volcado de la API de Jaeger, Zipkin v2 JSON y OTLP JSON (05 §5.2, 01 §1.1–§1.2).

Cada lector devuelve una ``LecturaTrazas``: los spans crudos en una forma común, los registros que no
pudo leer contados por motivo, si la fuente se truncó y con qué límite y consulta. ``normalizar``
convierte los crudos en registros ``Span`` de la observación:

- tipo, padre y referencias (``CHILD_OF``, ``FOLLOWS_FROM``; los enlaces OTLP como ``FOLLOWS_FROM``);
- método, URL, ruta y plantilla HTTP, sistema, servicio y método RPC, con las convenciones semánticas
  de OpenTelemetry anteriores a 1.21 (``http.method``, ``http.url``, ``http.target``,
  ``http.status_code``, ``net.peer.name``, ``http.request.size``…) y posteriores
  (``http.request.method``, ``url.full``, ``url.path``, ``http.response.status_code``,
  ``server.address``, ``http.request.body.size``…), y los atributos propios del trazado del
  *front-end* de Sock Shop (``frontend_trazas/trazas.js``: ``http.path``, ``http.request.size``,
  ``http.response.size``, ``peer.service``);
- destino de cada span cliente con las estrategias de 01 §1.1 en su orden (servidor hijo, RPC,
  anfitrión no IP, ``peer.service`` o el extremo remoto de Zipkin distinto del emisor);
- tamaños de carga útil, solo si el archivo de declaraciones declara su unidad y su compresión para
  el servicio emisor (sin declaración quedan en ``atributos`` y el motor se abstiene de R4);
- clave de lectura (``rpc.request.hash``) y huella de respuesta por hash (``http.response.hash``,
  ``rpc.response.hash``) cuando el span las trae; si el archivo de declaraciones pide la forma canónica
  para el proveedor o el punto de acceso de un span cliente, la de ``http.response.hash.canonico``;
- compresión comprobada: con ``http.response.content_encoding`` distinto de ``identity`` el span se
  escribe ``comprimido: true`` aunque la declaración diga lo contrario (y se avisa);
- resolución temporal por servicio de la etiqueta ``trazado.resolucion_us`` (``resoluciones``);
- instancia (``k8s.pod.name``, ``host.name`` o ``hostname``, del span o de su recurso);
- marca de truncado ``plataforma.truncado`` (C3, 05 §5.2) cuando la fuente declara elementos
  descartados.

Deduplicación por ``(traza, span, tipo)``: un registro idéntico repetido se cuenta en ``duplicados``;
uno con la misma identidad y contenido distinto es un error de identidad (01 §1.1), nunca un descarte.
Ningún lector inventa un valor: lo que el span no trae queda ``null`` o ausente.
"""

import gzip
import ipaddress
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

if __package__ and "." in __package__:
    from ..modelo.tipos import ErrorDeValidacion
    from ..operaciones.trazas import plantilla as plantilla_de_ruta
else:
    from modelo.tipos import ErrorDeValidacion
    from operaciones.trazas import plantilla as plantilla_de_ruta

FORMATOS = ("jaeger", "zipkin", "otlp")
TIPOS = ("server", "client", "producer", "consumer", "internal")
TIPOS_OTLP = {1: "internal", 2: "server", 3: "client", 4: "producer", 5: "consumer"}
MARCA_TRUNCADO = "plataforma.truncado"

CLAVES_METODO = ("http.request.method", "http.method")
CLAVES_URL = ("url.full", "http.url")
CLAVES_RUTA = ("url.path", "http.target", "http.path")
CLAVES_PLANTILLA = ("http.route",)
CLAVES_ESTADO_HTTP = ("http.response.status_code", "http.status_code")
CLAVES_ESTADO_RPC = ("rpc.grpc.status_code", "rpc.response.status_code")
CLAVES_ANFITRION = ("server.address", "http.host", "net.peer.name", "peer.hostname")
CLAVES_INSTANCIA = ("k8s.pod.name", "host.name", "hostname")
CLAVES_PETICION = ("http.request.body.size", "http.request.size", "rpc.request.size")
CLAVES_RESPUESTA = ("http.response.body.size", "http.response.size", "rpc.response.size")
CLAVES_CLAVE = ("rpc.request.hash", "plataforma.clave_lectura")
CLAVES_HUELLA = ("http.response.hash", "http.response.body.hash", "rpc.response.hash")
CLAVES_HUELLA_CANONICA = ("http.response.hash.canonico",)
CLAVE_CODIFICACION = "http.response.content_encoding"
CLAVE_RESOLUCION = "trazado.resolucion_us"
SIN_CODIFICACION = ("", "identity")
CLAVE_TRUNCADO_PROPIA = "trazado.truncado"
ERROR_OTEL = ("ERROR", "STATUS_CODE_ERROR")


@dataclass
class LecturaTrazas:
    """Lo leído de una fuente de trazas, antes de normalizar."""

    formato: str
    crudos: list
    descartes: Counter = field(default_factory=Counter)
    trazas: int = 0
    truncada: bool = False
    limite: int | None = None
    consulta: str | None = None
    avisos: list = field(default_factory=list)


def _formato(mensaje, archivo=None):
    return ErrorDeValidacion(mensaje, archivo=archivo, categoria="formato")


# ---------------------------------------------------------------- archivos


def cargar(ruta):
    """Valor JSON de un archivo (comprimido si termina en .gz). Varias líneas JSON se leen como lista."""
    ruta = Path(ruta)
    try:
        datos = ruta.read_bytes()
    except FileNotFoundError:
        raise _formato("no existe el archivo", ruta) from None
    if ruta.suffix == ".gz":
        datos = gzip.decompress(datos)
    try:
        texto = datos.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise _formato(f"no es texto UTF-8: {exc.reason}", ruta) from None
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        pass
    valores = []
    for numero, linea in enumerate(texto.splitlines(), 1):
        if not linea.strip():
            continue
        try:
            valores.append(json.loads(linea))
        except json.JSONDecodeError as exc:
            raise ErrorDeValidacion(f"JSON inválido: {exc.msg}", archivo=ruta, linea=numero, categoria="formato") from None
    return valores


def detectar(datos):
    """Formato de un volcado de trazas, o None si no se reconoce."""
    if isinstance(datos, dict):
        if isinstance(datos.get("data"), list):
            return "jaeger"
        if "resourceSpans" in datos:
            return "otlp"
        return None
    if isinstance(datos, list):
        if all(isinstance(x, dict) and "resourceSpans" in x for x in datos) and datos:
            return "otlp"
        planos = [x for grupo in datos for x in (grupo if isinstance(grupo, list) else [grupo])]
        if planos and all(isinstance(x, dict) and "traceId" in x and ("localEndpoint" in x or "id" in x) for x in planos):
            return "zipkin"
        if not datos:
            return "zipkin"
    return None


def leer_archivo(ruta, formato=None, limite=None, consulta=None):
    """LecturaTrazas de un archivo ya capturado; el formato se detecta si no se da."""
    datos = cargar(ruta)
    formato = formato or detectar(datos)
    if formato is None:
        raise _formato("formato de trazas no reconocido: se espera la respuesta de /api/traces de Jaeger, Zipkin v2 JSON u OTLP JSON", ruta)
    lectores = {"jaeger": leer_jaeger, "zipkin": leer_zipkin, "otlp": leer_otlp}
    try:
        return lectores[formato](datos, limite=limite, consulta=consulta)
    except ErrorDeValidacion as exc:
        raise exc.en(archivo=ruta) from None


# ---------------------------------------------------------------- Jaeger


def _etiquetas_jaeger(lista):
    return {t.get("key"): t.get("value") for t in lista or [] if isinstance(t, dict) and t.get("key")}


def leer_jaeger(datos, limite=None, consulta=None):
    """Respuesta de ``/api/traces`` de la API de consulta de Jaeger (``{"data": [traza]}``)."""
    if not isinstance(datos, dict) or not isinstance(datos.get("data"), list):
        raise _formato("se espera la respuesta de /api/traces de Jaeger: un objeto con la lista de trazas en «data»")
    if datos.get("errors"):
        raise _formato(f"la consulta de Jaeger devolvió errores: {datos['errors']}")
    lectura = LecturaTrazas("jaeger", [], limite=limite, consulta=consulta)
    lectura.trazas = len(datos["data"])
    lectura.truncada = datos.get("truncado") is True or (limite is not None and lectura.trazas >= limite)
    for traza in datos["data"]:
        if not isinstance(traza, dict):
            lectura.descartes["traza_no_es_objeto"] += 1
            continue
        procesos = traza.get("processes") or {}
        for span in traza.get("spans") or []:
            proceso = procesos.get(span.get("processID")) or {}
            etiquetas = _etiquetas_jaeger(span.get("tags"))
            referencias = [
                {"tipo": r.get("refType"), "span": str(r.get("spanID")).lower()}
                for r in span.get("references") or []
                if r.get("refType") in ("CHILD_OF", "FOLLOWS_FROM") and r.get("spanID")
            ]
            padre = next((r["span"] for r in referencias if r["tipo"] == "CHILD_OF"), None)
            avisos = [str(w) for w in span.get("warnings") or []]
            truncado = None
            if any("truncat" in w.lower() for w in avisos):
                truncado = {"origen": "jaeger", "elementos": {"atributos": None, "eventos": None, "enlaces": None}, "limite": None}
            crudo = {
                "traza": span.get("traceID") or traza.get("traceID"),
                "span": span.get("spanID"),
                "padre": padre,
                "referencias": referencias,
                "servicio": proceso.get("serviceName"),
                "tipo": etiquetas.get("span.kind"),
                "nombre": span.get("operationName") or "",
                "inicio_us": span.get("startTime"),
                "duracion_us": span.get("duration"),
                "etiquetas": etiquetas,
                "recurso": _etiquetas_jaeger(proceso.get("tags")),
                "remoto": None,
                "error_fuente": False,
                "truncado": truncado,
            }
            _admitir_crudo(crudo, lectura)
    return lectura


# ---------------------------------------------------------------- Zipkin v2


def leer_zipkin(datos, limite=None, consulta=None):
    """Zipkin v2 JSON: una lista de spans o una lista de trazas (``/api/v2/traces``)."""
    if not isinstance(datos, list):
        raise _formato("se espera Zipkin v2 JSON: una lista de spans o de trazas")
    trazas = [grupo for grupo in datos if isinstance(grupo, list)]
    sueltos = [x for x in datos if not isinstance(x, list)]
    planos = [x for grupo in trazas for x in grupo] + sueltos
    lectura = LecturaTrazas("zipkin", [], limite=limite, consulta=consulta)
    lectura.trazas = len(trazas) if trazas else len({x.get("traceId") for x in planos if isinstance(x, dict)})
    lectura.truncada = limite is not None and lectura.trazas >= limite
    for span in planos:
        if not isinstance(span, dict):
            lectura.descartes["span_no_es_objeto"] += 1
            continue
        local = span.get("localEndpoint") or {}
        remoto = span.get("remoteEndpoint") or {}
        etiquetas = dict(span.get("tags") or {})
        tipo = (span.get("kind") or "").lower() or None
        if tipo is not None:
            etiquetas.setdefault("span.kind", tipo)
        crudo = {
            "traza": span.get("traceId"),
            "span": span.get("id"),
            "padre": span.get("parentId"),
            "referencias": [{"tipo": "CHILD_OF", "span": str(span["parentId"]).lower()}] if span.get("parentId") else [],
            "servicio": local.get("serviceName"),
            "tipo": tipo,
            "nombre": span.get("name") or "",
            "inicio_us": span.get("timestamp"),
            "duracion_us": span.get("duration"),
            "etiquetas": etiquetas,
            "recurso": {k: v for k, v in (("zipkin.local.ipv4", local.get("ipv4")), ("zipkin.local.port", local.get("port"))) if v is not None},
            "remoto": remoto.get("serviceName"),
            "error_fuente": False,
            "truncado": None,
        }
        _admitir_crudo(crudo, lectura)
    return lectura


# ---------------------------------------------------------------- OTLP JSON


def _valor_otlp(valor):
    if not isinstance(valor, dict):
        return valor
    if "stringValue" in valor:
        return valor["stringValue"]
    if "intValue" in valor:
        try:
            return int(valor["intValue"])
        except (TypeError, ValueError):
            return valor["intValue"]
    if "boolValue" in valor:
        return bool(valor["boolValue"])
    if "doubleValue" in valor:
        return valor["doubleValue"]
    if "arrayValue" in valor:
        return [_valor_otlp(v) for v in (valor["arrayValue"] or {}).get("values") or []]
    if "kvlistValue" in valor:
        return _atributos_otlp((valor["kvlistValue"] or {}).get("values"))
    if "bytesValue" in valor:
        return valor["bytesValue"]
    return None


def _atributos_otlp(lista):
    return {a.get("key"): _valor_otlp(a.get("value")) for a in lista or [] if isinstance(a, dict) and a.get("key")}


def _hex(valor):
    return str(valor).lower() if valor not in (None, "") else None


def _tipo_otlp(valor):
    if isinstance(valor, int):
        return TIPOS_OTLP.get(valor)
    if isinstance(valor, str):
        nombre = valor.upper().removeprefix("SPAN_KIND_").lower()
        return nombre if nombre in TIPOS else None
    return None


def leer_otlp(datos, limite=None, consulta=None):
    """OTLP JSON (``ExportTraceServiceRequest``), o varias líneas de él (exportador a archivo del colector)."""
    documentos = datos if isinstance(datos, list) else [datos]
    if not all(isinstance(d, dict) and isinstance(d.get("resourceSpans"), list) for d in documentos):
        raise _formato("se espera OTLP JSON: un objeto con «resourceSpans»")
    lectura = LecturaTrazas("otlp", [], limite=limite, consulta=consulta)
    trazas = set()
    for documento in documentos:
        for recurso in documento["resourceSpans"]:
            atributos_recurso = _atributos_otlp((recurso.get("resource") or {}).get("attributes"))
            servicio = atributos_recurso.get("service.name")
            for alcance in recurso.get("scopeSpans") or recurso.get("instrumentationLibrarySpans") or []:
                for span in alcance.get("spans") or []:
                    try:
                        inicio_ns, fin_ns = int(span.get("startTimeUnixNano")), int(span.get("endTimeUnixNano"))
                    except (TypeError, ValueError):
                        inicio_ns = fin_ns = None
                    descartados = {
                        "atributos": int(span.get("droppedAttributesCount") or 0),
                        "eventos": int(span.get("droppedEventsCount") or 0),
                        "enlaces": int(span.get("droppedLinksCount") or 0),
                    }
                    estado = span.get("status") or {}
                    codigo = estado.get("code")
                    referencias = []
                    if span.get("parentSpanId"):
                        referencias.append({"tipo": "CHILD_OF", "span": _hex(span["parentSpanId"])})
                    referencias += [{"tipo": "FOLLOWS_FROM", "span": _hex(e.get("spanId"))} for e in span.get("links") or [] if e.get("spanId")]
                    crudo = {
                        "traza": _hex(span.get("traceId")),
                        "span": _hex(span.get("spanId")),
                        "padre": _hex(span.get("parentSpanId")),
                        "referencias": referencias,
                        "servicio": servicio,
                        "tipo": _tipo_otlp(span.get("kind")),
                        "nombre": span.get("name") or "",
                        "inicio_us": None if inicio_ns is None else inicio_ns // 1000,
                        "duracion_us": None if inicio_ns is None or fin_ns < inicio_ns else (fin_ns - inicio_ns) // 1000,
                        "etiquetas": _atributos_otlp(span.get("attributes")),
                        "recurso": atributos_recurso,
                        "remoto": None,
                        "error_fuente": codigo in (2, "STATUS_CODE_ERROR"),
                        "truncado": {"origen": "otlp", "elementos": descartados, "limite": None} if any(descartados.values()) else None,
                    }
                    if crudo["traza"]:
                        trazas.add(crudo["traza"])
                    _admitir_crudo(crudo, lectura)
    lectura.trazas = len(trazas)
    lectura.truncada = limite is not None and lectura.trazas >= limite
    return lectura


# ---------------------------------------------------------------- forma común


def _admitir_crudo(crudo, lectura):
    """Descarta, con su motivo, el registro que no puede ser un span; normaliza identificadores y tipo."""
    if not crudo["traza"] or not crudo["span"]:
        lectura.descartes["sin_identificador"] += 1
        return
    if not crudo["servicio"]:
        lectura.descartes["sin_servicio"] += 1
        return
    if not isinstance(crudo["inicio_us"], int) or isinstance(crudo["inicio_us"], bool) or crudo["inicio_us"] < 0:
        lectura.descartes["sin_tiempo"] += 1
        return
    if not isinstance(crudo["duracion_us"], int) or isinstance(crudo["duracion_us"], bool) or crudo["duracion_us"] < 0:
        lectura.descartes["sin_duracion"] += 1
        return
    crudo["traza"] = str(crudo["traza"]).lower()
    crudo["span"] = str(crudo["span"]).lower()
    crudo["padre"] = str(crudo["padre"]).lower() if crudo["padre"] else None
    tipo = str(crudo["tipo"] or "").lower()
    crudo["tipo"] = tipo if tipo in TIPOS else "internal"
    propia = crudo["etiquetas"].get(CLAVE_TRUNCADO_PROPIA)
    if crudo["truncado"] is None and propia not in (None, False, "false", "0", 0, ""):
        descartados = propia if isinstance(propia, int) and not isinstance(propia, bool) else None
        crudo["truncado"] = {"origen": "instrumentacion", "elementos": {"atributos": descartados, "eventos": None, "enlaces": None}, "limite": None}
    lectura.crudos.append(crudo)


@dataclass
class ContextoNormalizacion:
    """Lo que la normalización toma del archivo de declaraciones."""

    alias_servicios: dict = field(default_factory=dict)
    servicios_rpc: dict = field(default_factory=dict)
    tamanos: dict = field(default_factory=dict)  # servicio -> (unidad, comprimido)
    huellas: dict = field(default_factory=dict)  # (proveedor, punto de acceso o None) -> forma
    plantillas: list = field(default_factory=list)  # PlantillaRuta declaradas
    # Lo observado al normalizar, para los avisos y el bloque ``trazado`` de la observación.
    resoluciones: dict = field(default_factory=lambda: defaultdict(Counter))  # servicio -> {µs: spans}
    comprimidos: Counter = field(default_factory=Counter)  # servicio -> spans con cuerpo comprimido
    sin_canonica: Counter = field(default_factory=Counter)  # (proveedor, ep) -> spans sin huella canónica

    def servicio(self, nombre):
        return self.alias_servicios.get(nombre, nombre) if nombre else nombre


def normalizar(crudos, contexto=None, avisos=None, descartes=None):
    """Registros ``Span`` (en forma JSON, sin ventana) de los crudos de una o varias lecturas, deduplicados."""
    contexto = contexto or ContextoNormalizacion()
    avisos = [] if avisos is None else avisos
    descartes = Counter() if descartes is None else descartes
    por_traza = defaultdict(list)
    for crudo in crudos:
        por_traza[crudo["traza"]].append(crudo)
    registros = {}
    sin_unidad = Counter()
    for traza in sorted(por_traza):
        grupo = por_traza[traza]
        servidores = defaultdict(list)
        for crudo in grupo:
            if crudo["tipo"] == "server":
                servidores[crudo["span"]].append(crudo)
                if crudo["padre"]:
                    servidores[("hijo", crudo["padre"])].append(crudo)
        for crudo in grupo:
            registro = _span(crudo, contexto, servidores, sin_unidad)
            identidad = (registro["traza"], registro["span"], registro["tipo"])
            anterior = registros.get(identidad)
            if anterior is None:
                registros[identidad] = registro
            elif anterior == registro:
                descartes["duplicados"] += 1
            else:
                raise ErrorDeValidacion(
                    f"identidad (traza, span, tipo) repetida con contenido distinto: {identidad}", "spans", categoria="identidad"
                )
    for servicio, n in sorted(sin_unidad.items()):
        avisos.append(f"{servicio}: {n} spans con tamaños sin unidad declarada; quedan en atributos y R4 se abstendrá")
    for servicio, n in sorted(contexto.comprimidos.items()):
        avisos.append(f"{servicio}: {n} spans con la respuesta comprimida (http.response.content_encoding); se escriben comprimido: true")
    for (proveedor, ep), n in sorted(contexto.sin_canonica.items()):
        avisos.append(f"{proveedor} {ep}: {n} spans cliente sin http.response.hash.canonico, que la declaración pide; quedan sin huella")
    return sorted(registros.values(), key=lambda r: (r["inicio_us"], r["traza"], r["span"], r["tipo"]))


def _primero(etiquetas, claves):
    for clave in claves:
        valor = etiquetas.get(clave)
        if valor not in (None, ""):
            return valor
    return None


def _entero(valor):
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor if valor >= 0 else None
    if isinstance(valor, float) and valor.is_integer() and valor >= 0:
        return int(valor)
    if isinstance(valor, str) and valor.strip().isdigit():
        return int(valor.strip())
    return None


def es_error(valor):
    """El indicador ``error`` de un span: verdadero, o un texto que no sea «false» (trazas.js guarda el mensaje)."""
    if valor is True:
        return True
    return isinstance(valor, str) and valor.strip().lower() not in ("", "false", "0")


def _span(crudo, contexto, servidores, sin_unidad):
    etiquetas, recurso = crudo["etiquetas"], crudo["recurso"]
    todas = {**recurso, **etiquetas}
    servicio = contexto.servicio(crudo["servicio"])
    codigo_http = _entero(_primero(etiquetas, CLAVES_ESTADO_HTTP))
    codigo_rpc = _primero(etiquetas, CLAVES_ESTADO_RPC)
    registro = {
        "traza": crudo["traza"],
        "span": crudo["span"],
        "padre": crudo["padre"],
    }
    if crudo["referencias"]:
        registro["referencias"] = crudo["referencias"]
    registro.update(
        {
            "servicio": servicio,
            "instancia": _texto(_primero(todas, CLAVES_INSTANCIA)),
            "tipo": crudo["tipo"],
            "nombre": str(crudo["nombre"]),
            "inicio_us": crudo["inicio_us"],
            "duracion_us": crudo["duracion_us"],
            "ventana": None,
            "estado": {
                "error": bool(crudo["error_fuente"]) or es_error(etiquetas.get("error")) or etiquetas.get("otel.status_code") in ERROR_OTEL,
                "http": codigo_http,
                "rpc": None if codigo_rpc in (None, "") else str(codigo_rpc),
            },
        }
    )
    http = _http(etiquetas)
    if http is not None:
        registro["http"] = http
    rpc = _rpc(etiquetas)
    if rpc is not None:
        registro["rpc"] = rpc
    if crudo["tipo"] == "client":
        destino = _destino(crudo, servicio, contexto, servidores)
        if destino is not None:
            registro["destino"] = destino
    peticion, respuesta = _entero(_primero(etiquetas, CLAVES_PETICION)), _entero(_primero(etiquetas, CLAVES_RESPUESTA))
    if peticion is not None or respuesta is not None:
        unidad = contexto.tamanos.get(servicio)
        if unidad is None:
            sin_unidad[servicio] += 1
        else:
            comprimido = unidad[1]
            codificacion = etiquetas.get(CLAVE_CODIFICACION)
            if codificacion is not None and str(codificacion).strip().lower() not in SIN_CODIFICACION:
                if not comprimido:
                    contexto.comprimidos[servicio] += 1
                comprimido = True
            registro["tamanos"] = {"peticion": peticion, "respuesta": respuesta, "unidad": unidad[0], "comprimido": comprimido}
    clave = _primero(etiquetas, CLAVES_CLAVE)
    if clave is not None:
        registro["clave_lectura"] = str(clave)
    huella = _huella(crudo, registro, contexto)
    if huella is not None:
        registro["huella_respuesta"] = huella
    resolucion = _entero(etiquetas.get(CLAVE_RESOLUCION))
    if resolucion:
        contexto.resoluciones[servicio][resolucion] += 1
    atributos = dict(etiquetas)
    atributos.update({f"recurso.{k}": v for k, v in recurso.items()})
    if crudo["remoto"]:
        atributos["zipkin.remoto"] = crudo["remoto"]
    if crudo["truncado"] is not None:
        atributos[MARCA_TRUNCADO] = crudo["truncado"]
    if atributos:
        registro["atributos"] = {k: atributos[k] for k in sorted(atributos)}
    return registro


def _texto(valor):
    return None if valor in (None, "") else str(valor)


def _punto_de_acceso(registro, plantillas):
    """ep de un span ya normalizado, con la misma regla que el motor (01 §1.1): método gRPC o «MÉTODO plantilla»."""
    rpc = registro.get("rpc")
    if rpc and (rpc.get("metodo") or rpc.get("servicio")):
        metodo = (rpc.get("metodo") or "").lstrip("/")
        return f"{rpc['servicio']}/{metodo}" if rpc.get("servicio") and "/" not in metodo else (metodo or None)
    http = registro.get("http")
    if not http:
        return None
    ruta = http.get("ruta")
    if ruta is None and http.get("url"):
        url = http["url"]
        ruta = urlsplit(url if "://" in url else f"//{url}").path or None
    if http.get("metodo") is None and ruta is None:
        return None
    forma = http.get("ruta_plantilla") or plantilla_de_ruta(ruta, plantillas)
    return f"{(http.get('metodo') or '?').upper()} {forma}"


def _huella(crudo, registro, contexto):
    """Huella de respuesta del span: la canónica si la declaración la pide para su destino, si no la de los bytes."""
    etiquetas = crudo["etiquetas"]
    destino = (registro.get("destino") or {}).get("servicio")
    forma = None
    if destino is not None and contexto.huellas:
        ep = _punto_de_acceso(registro, contexto.plantillas)
        forma = contexto.huellas.get((destino, ep), contexto.huellas.get((destino, None)))
    if forma == "canonica":
        canonica = _primero(etiquetas, CLAVES_HUELLA_CANONICA)
        if canonica is None:
            contexto.sin_canonica[(destino, _punto_de_acceso(registro, contexto.plantillas))] += 1
            return None
        return {"tipo": "hash", "valor": str(canonica), "forma": "canonica"}
    huella = _primero(etiquetas, CLAVES_HUELLA)
    return None if huella is None else {"tipo": "hash", "valor": str(huella)}


def resoluciones(contexto, avisos=None):
    """{servicio: µs} de la etiqueta ``trazado.resolucion_us``, cuando todos los spans que la traen coinciden."""
    salida = {}
    for servicio, valores in sorted(contexto.resoluciones.items()):
        if len(valores) == 1:
            salida[servicio] = next(iter(valores))
        elif avisos is not None:
            avisos.append(f"{servicio}: trazado.resolucion_us con valores distintos {sorted(valores)}; no se registra")
    return salida


def _http(etiquetas):
    metodo = _texto(_primero(etiquetas, CLAVES_METODO))
    url = _texto(_primero(etiquetas, CLAVES_URL))
    ruta = _texto(_primero(etiquetas, CLAVES_RUTA))
    if ruta is not None and etiquetas.get("url.query") and "?" not in ruta:
        ruta = f"{ruta}?{etiquetas['url.query']}"
    plantilla = _texto(_primero(etiquetas, CLAVES_PLANTILLA))
    if metodo is None and url is None and ruta is None:
        return None
    return {"metodo": metodo.upper() if metodo else None, "url": url, "ruta": ruta, "ruta_plantilla": plantilla}


def _rpc(etiquetas):
    servicio = _texto(etiquetas.get("rpc.service"))
    metodo = _texto(etiquetas.get("rpc.method"))
    if servicio is None and metodo is None:
        return None
    return {"sistema": _texto(_primero(etiquetas, ("rpc.system", "rpc.system.name"))), "servicio": servicio, "metodo": metodo}


def servicio_de_anfitrion(anfitrion):
    """Primera etiqueta DNS de un anfitrión; una IP literal o localhost no nombran ningún servicio (01 §1.1)."""
    if not anfitrion:
        return None
    anfitrion = str(anfitrion).strip().strip("[]")
    if anfitrion.lower() == "localhost":
        return None
    try:
        ipaddress.ip_address(anfitrion)
    except ValueError:
        return anfitrion.split(".")[0] or None
    return None


def _servicio_rpc(etiquetas, contexto):
    calificado = _texto(etiquetas.get("rpc.service"))
    if calificado is None:
        metodo = (_texto(etiquetas.get("rpc.method")) or "").lstrip("/")
        if "/" not in metodo:
            return None
        calificado = metodo.split("/")[0]
    if calificado in contexto.servicios_rpc:
        return contexto.servicios_rpc[calificado]
    return calificado.split(".")[-1].lower() or None


def _destino(crudo, u, contexto, servidores):
    """{servicio, por} de un span cliente con las estrategias de 01 §1.1 en orden, o None."""
    for hijo in servidores.get(("hijo", crudo["span"]), []) + servidores.get(crudo["span"], []):
        nombre = contexto.servicio(hijo["servicio"])
        if hijo is not crudo and nombre != u:
            return {"servicio": nombre, "por": "hijo_servidor"}
    etiquetas = crudo["etiquetas"]
    rpc = _servicio_rpc(etiquetas, contexto)
    if rpc:
        return {"servicio": contexto.servicio(rpc), "por": "rpc"}
    for clave in CLAVES_ANFITRION:
        nombre = servicio_de_anfitrion(etiquetas.get(clave))
        if nombre:
            return {"servicio": contexto.servicio(nombre), "por": "anfitrion"}
    url = _primero(etiquetas, CLAVES_URL)
    if url:
        nombre = servicio_de_anfitrion(urlsplit(url if "://" in str(url) else f"//{url}").hostname)
        if nombre:
            return {"servicio": contexto.servicio(nombre), "por": "anfitrion"}
    for candidato in (etiquetas.get("peer.service"), crudo["remoto"]):
        nombre = contexto.servicio(_texto(candidato))
        if nombre and nombre != u:
            return {"servicio": nombre, "por": "peer"}
    return None
