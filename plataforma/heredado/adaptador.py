"""Adaptador heredado v0 (05 §5.1): de la observación actual a una observación 1.x plana, y vuelta.

Dos caminos:

- ``observacion_de_v0`` lee la observación actual (``{aristas, completo, silencio_por_arista, …}``)
  y, si los hay, los registros de spans cliente guardados (``*Spans.jsonl``) de la celda, y
  produce una observación 1.0.0 con ``estructura: plana``. Los spans pasan a la tabla de spans
  con todas sus etiquetas en ``atributos``; lo que 1.0.0 no expresa (la declaración de grafo
  completo, las declaraciones de guardas del motor actual, las aristas de fuentes sin spans y
  las duraciones con que se registraron las tasas de silencio) va en ``heredado``.
- ``observacion_v0`` reconstruye, desde esa observación, la observación actual: las filas de
  aristas y las tasas de silencio se recalculan de los spans con el mismo lector, y el resto se
  toma de ``heredado``. ``salida_heredada`` le aplica el motor actual; su salida es la misma, byte
  a byte, que la del motor sobre la observación original.

Al adaptar se comprueba que la reconstrucción coincide con la observación de partida: un
registro cuyos spans no reproducen sus aristas se rechaza, no se reescribe.
"""

import json
import tempfile
from pathlib import Path
from urllib.parse import urlparse

if __package__ and "." in __package__:
    from ..dependencias.aristas import aristas_y_descartes, destino_de_etiquetas, edges_from_jaeger, tasas_silencio
    from ..dependencias.ventanas import payload_de_filas
    from ..infraestructura import NOMBRES, es_infraestructura
    from ..informe import DECLARED_FIELDS
    from ..modelo.archivos import sha256_de_archivo
    from ..modelo.observacion import escribir_observacion
    from ..modelo.observacion import (
        Anfitrion,
        AristaHeredada,
        Carga,
        ClasificacionServicios,
        Fuente,
        Heredado,
        Observacion,
        OperacionUF,
        Protocolo,
        PuntosDeAcceso,
        RegistroHeredado,
        SilencioDerivado,
        Sistema,
        Span,
        Tablas,
        Trazado,
        UnidadFuncional,
        Ventana,
    )
    from ..modelo.tipos import ErrorDeValidacion, desde_json
    from ..motor.recomendacion import informar
else:
    from dependencias.aristas import aristas_y_descartes, destino_de_etiquetas, edges_from_jaeger, tasas_silencio
    from dependencias.ventanas import payload_de_filas
    from infraestructura import NOMBRES, es_infraestructura
    from informe import DECLARED_FIELDS
    from modelo.archivos import sha256_de_archivo
    from modelo.observacion import escribir_observacion
    from modelo.observacion import (
        Anfitrion,
        AristaHeredada,
        Carga,
        ClasificacionServicios,
        Fuente,
        Heredado,
        Observacion,
        OperacionUF,
        Protocolo,
        PuntosDeAcceso,
        RegistroHeredado,
        SilencioDerivado,
        Sistema,
        Span,
        Tablas,
        Trazado,
        UnidadFuncional,
        Ventana,
    )
    from modelo.tipos import ErrorDeValidacion, desde_json
    from motor.recomendacion import informar

CAMPOS_V0 = ("aristas", "completo", "silencio_por_arista", *DECLARED_FIELDS)
# Rutas de salud por defecto (01 §1.1); la observación heredada no declara otras.
RUTAS_SALUD = ["/health", "/healthz", "/_healthz", "/ready", "/live", "/metrics", "grpc.health.v1.Health/Check"]
# Clase de cada servicio de infraestructura del motor actual (infraestructura.py).
CLASE_DE_INFRAESTRUCTURA = {
    "rabbitmq": "intermediario",
    "queue": "intermediario",
    "queue-master": "intermediario",
    "zipkin": "telemetria",
    "jaeger": "telemetria",
    "traceservice": "telemetria",
}
TIPOS_DE_SPAN = ("server", "client", "producer", "consumer", "internal")
assert set(CLASE_DE_INFRAESTRUCTURA) == set(NOMBRES), "clase sin asignar a un servicio de infraestructura"


class ErrorDeAdaptacion(ErrorDeValidacion):
    """La observación v0 o sus spans no se pueden llevar a 1.x sin perder o inventar algo."""


def _falla(mensaje, campo=""):
    return ErrorDeAdaptacion(mensaje, campo)


# ---------------------------------------------------------------- v0 -> 1.x


def observacion_de_v0(
    v0,
    filas=None,
    *,
    tramos_us=None,
    fuente_spans=None,
    registro=None,
    sistema="sin_nombre",
    celda=None,
    servicios_acotados=None,
    duraciones_silencio=None,
    ventana_aristas="meseta",
    raiz=None,
):
    """Observación 1.0.0 plana y sus spans desde una observación v0.

    filas: registros de spans cliente de la celda (``*Spans.jsonl``), o None si las aristas
      vienen de una fuente sin spans (grafos agregados del censo, registro del front-end).
    tramos_us: ``{tramo: [inicio_us, fin_us]}`` de la celda; obligatorio con filas.
    fuente_spans: ``{"archivo", "limite", "truncada"}`` del archivo de spans; la huella se calcula.
    registro: ``{"archivo", "celda"}`` del registro de la celda; la huella se calcula.
    raiz: si se da, las rutas de archivo se guardan relativas a ella (la raíz del repositorio).
    celda: ``{"condicion", "nivel_carga", "repeticion"}`` que ocupa en el diseño, si se conoce.
    servicios_acotados: servicios del grafo acotado con que se leyeron las aristas (el grafo Java
      de Sock Shop), o None si se leyeron todas.
    duraciones_silencio: ``{"duracion_meseta_s", "duracion_silencio_s"}`` con que se calcularon las
      tasas de silencio desde los spans; sin ellas, las tasas se guardan tal cual.

    Devuelve (Observacion, [Span]). Lanza ErrorDeAdaptacion si la reconstrucción no coincide.
    """
    if not isinstance(v0, dict):
        raise _falla("la observación v0 debe ser un objeto")
    ajenos = sorted(set(v0) - set(CAMPOS_V0))
    if ajenos:
        raise _falla(f"campo de la observación v0 sin lugar en el adaptador: {', '.join(ajenos)}", ajenos[0])
    if filas is not None and (tramos_us is None or fuente_spans is None):
        raise _falla("con spans hacen falta tramos_us y fuente_spans")

    ventanas = _ventanas(tramos_us or {})
    spans, descartes = ([], {}) if filas is None else _spans(filas, ventanas)
    fuentes = []
    if filas is not None:
        fuentes.append(
            Fuente(
                id="spans",
                tipo="jaeger",
                archivo=_nombre(fuente_spans["archivo"], raiz),
                sha256=sha256_de_archivo(fuente_spans["archivo"]),
                consulta=None,
                limite=fuente_spans.get("limite"),
                truncada=bool(fuente_spans.get("truncada", False)),
                descartes=descartes,
            )
        )
    if registro is not None:
        registro = {**registro, "nombre": _nombre(registro["archivo"], raiz)}
    heredado = _heredado(v0, spans, registro, servicios_acotados, duraciones_silencio, ventana_aristas, filas is not None)
    celda = celda or {}
    documento = Observacion(
        esquema="plataforma/observacion",
        version="1.0.0",
        sistema=Sistema(nombre=sistema, version=None, namespace=None, imagenes=[]),
        protocolo=Protocolo(
            id=None,
            archivo=None,
            sha256=None,
            commit=None,
            condicion=celda.get("condicion"),
            nivel_carga=celda.get("nivel_carga"),
            repeticion=celda.get("repeticion"),
            bloque=None,
        ),
        anfitrion=Anfitrion(
            no_turbo=None,
            perf_event_paranoid=None,
            nmi_watchdog=None,
            swappiness=None,
            gobernador=None,
            cpuset_generador=None,
            kernel=None,
            modelo=None,
        ),
        ventanas=ventanas,
        unidad_funcional=UnidadFuncional(
            nombre=None,
            operacion=OperacionUF(servicio_entrada=None, metodo=None, ruta_plantilla=None),
            criterio_exito=None,
            conteo_externo=[],
        ),
        fuentes=fuentes,
        trazado=Trazado(muestreo=None, resolucion_us={}, estructura="plana"),
        clasificacion_servicios=ClasificacionServicios(
            clases=_clases(spans, v0),
            servicio_entrada=None,
            servicios_con_actividad_propia=[],
            almacenes_de={},
        ),
        puntos_de_acceso=PuntosDeAcceso(plantillas_ruta=[], rutas_salud=list(RUTAS_SALUD), metodos_lectura=[]),
        carga=Carga(generador=None, modelo=None, tasa=None, usuarios=None, cardinalidad_claves={}, semilla=None),
        tablas=Tablas(),
        heredado=heredado,
    )
    documento.validar("")
    reconstruida = observacion_v0(documento, spans)
    if _canonico(reconstruida) != _canonico(v0):
        raise _falla(_diferencia(v0, reconstruida))
    return documento, spans


def _ventanas(tramos_us):
    ventanas = []
    for nombre, (inicio, fin) in sorted(tramos_us.items(), key=lambda par: par[1][0]):
        ventanas.append(
            desde_json(
                Ventana, {"id": nombre, "tramo": nombre, "inicio_us": inicio, "fin_us": fin, "trazado": True}, f"ventanas.{nombre}"
            )
        )
    return ventanas


def _spans(filas, ventanas):
    """Spans 1.0.0 de las filas, deduplicados por (traza, span, tipo), y los descartes del lector."""
    _, descartes = aristas_y_descartes(payload_de_filas(filas))
    por_identidad = {}
    for numero, fila in enumerate(filas):
        etiquetas = fila.get("tags") or {}
        tipo = etiquetas.get("span.kind")
        if tipo not in TIPOS_DE_SPAN:
            raise _falla(f"span.kind {tipo!r} no es un tipo de span", f"filas[{numero}].tags")
        identidad = (fila.get("trace"), fila.get("span"), tipo)
        ventana = _ventana_de(fila.get("inicio_us"), ventanas)
        if fila.get("tramo") != ventana:
            raise _falla(
                f"la fila dice tramo {fila.get('tramo')!r} y su inicio cae en {ventana!r}", f"filas[{numero}].tramo"
            )
        span = _span(fila, tipo, ventana, f"filas[{numero}]")
        anterior = por_identidad.get(identidad)
        if anterior is not None and anterior != span:
            raise ErrorDeAdaptacion(
                f"identidad {identidad} repetida con contenido distinto", f"filas[{numero}]", categoria="identidad"
            )
        por_identidad[identidad] = span
    return list(por_identidad.values()), descartes


def _ventana_de(inicio, ventanas):
    for ventana in ventanas:
        if isinstance(inicio, int) and ventana.inicio_us <= inicio < ventana.fin_us:
            return ventana.id
    return None


def _span(fila, tipo, ventana, ruta):
    etiquetas = dict(fila.get("tags") or {})
    registro = {
        "traza": fila.get("trace"),
        "span": fila.get("span"),
        "padre": None,
        "servicio": fila.get("servicio"),
        "instancia": None,
        "tipo": tipo,
        "nombre": fila.get("operacion") or "",
        "inicio_us": fila.get("inicio_us"),
        "duracion_us": fila.get("duracion_us"),
        "ventana": ventana,
        "estado": {
            "error": etiquetas.get("error") in (True, "true"),
            "http": _entero(etiquetas.get("http.status_code")),
            "rpc": _texto(etiquetas.get("rpc.grpc.status_code", etiquetas.get("rpc.response.status_code"))),
        },
        "atributos": etiquetas,
    }
    if any(isinstance(clave, str) and clave.startswith("http.") for clave in etiquetas):
        url = _texto(etiquetas.get("http.url"))
        registro["http"] = {
            "metodo": _texto(etiquetas.get("http.method")),
            "url": url,
            "ruta": _texto(etiquetas.get("http.path")) or (urlparse(url).path or None if url else None),
            "ruta_plantilla": None,
        }
    metodo_rpc = _texto(etiquetas.get("rpc.method"))
    sistema_rpc = _texto(etiquetas.get("rpc.system", etiquetas.get("rpc.system.name")))
    if metodo_rpc or sistema_rpc or etiquetas.get("rpc.service"):
        registro["rpc"] = {"sistema": sistema_rpc, "servicio": _texto(etiquetas.get("rpc.service")), "metodo": metodo_rpc}
    if tipo == "client":
        destino = destino_de_etiquetas(etiquetas)
        registro["destino"] = None if destino is None else {"servicio": destino[0], "por": destino[1]}
    # Los tamaños quedan en atributos: la captura no declara si son de carga útil o de cable
    # ni si van comprimidos (05 §5.2), y R4 no puede suponerlo.
    return desde_json(Span, registro, ruta)


def _entero(valor):
    if isinstance(valor, int) and not isinstance(valor, bool):
        return valor
    if isinstance(valor, str) and valor.isdigit():
        return int(valor)
    return None


def _texto(valor):
    return None if valor in (None, "") else str(valor)


def _clases(spans, v0):
    nombres = {span.servicio for span in spans}
    nombres |= {span.destino.servicio for span in spans if span.destino is not None}
    for fila in v0.get("aristas") or []:
        if isinstance(fila, dict):
            nombres |= {fila.get("source"), fila.get("target")}
    clases = {}
    for nombre in sorted(n for n in nombres if isinstance(n, str) and es_infraestructura(n)):
        clases[nombre] = CLASE_DE_INFRAESTRUCTURA.get(nombre.lower(), "almacen")
    return clases


def _heredado(v0, spans, registro, servicios_acotados, duraciones, ventana_aristas, con_spans):
    derivadas = {}
    if con_spans:
        derivadas = {(fila["source"], fila["target"]): fila for fila in _aristas_de_spans(spans, ventana_aristas, servicios_acotados)}
    aristas = None
    if "aristas" in v0:
        if not isinstance(v0["aristas"], list):
            raise _falla("aristas debe ser una lista", "aristas")
        aristas = []
        for i, fila in enumerate(v0["aristas"]):
            if not isinstance(fila, dict) or not isinstance(fila.get("source"), str) or not isinstance(fila.get("target"), str):
                raise _falla("cada arista necesita source y target", f"aristas[{i}]")
            origen = fila.get("origen")
            desde_spans = con_spans and origen in (None, "jaeger") and (fila["source"], fila["target"]) in derivadas
            resto = None if desde_spans else {k: v for k, v in fila.items() if k not in ("source", "target", "origen")}
            if "origen" in fila and not isinstance(origen, str):
                raise _falla("origen debe ser texto", f"aristas[{i}].origen")
            aristas.append(
                AristaHeredada(source=fila["source"], target=fila["target"], origen=origen, desde_spans=desde_spans, resto=resto)
            )
    silencio_derivado = silencio_guardado = None
    if "silencio_por_arista" in v0:
        if con_spans and duraciones is not None:
            silencio_derivado = SilencioDerivado(
                ventana_meseta=ventana_aristas,
                ventana_silencio="silencio",
                duracion_meseta_s=duraciones["duracion_meseta_s"],
                duracion_silencio_s=duraciones["duracion_silencio_s"],
            )
        else:
            silencio_guardado = v0["silencio_por_arista"]
    registro_heredado = None
    if registro is not None:
        registro_heredado = RegistroHeredado(
            archivo=registro["nombre"], sha256=sha256_de_archivo(registro["archivo"]), celda=registro.get("celda") or {}
        )
    datos = {
        "motor": "v0",
        "registro": registro_heredado,
        "completo": v0.get("completo"),
        "declaraciones": {clave: v0[clave] for clave in DECLARED_FIELDS if clave in v0},
        "aristas": aristas,
        "ventana_aristas": ventana_aristas if any(a.desde_spans for a in aristas or []) or silencio_derivado else None,
        "servicios_acotados": None if servicios_acotados is None else sorted(servicios_acotados),
        "silencio_derivado": silencio_derivado,
        "silencio_por_arista": silencio_guardado,
    }
    heredado = Heredado(**datos)
    heredado.validar("heredado")
    return heredado


# ---------------------------------------------------------------- 1.x -> v0


def _filas(spans, ventana):
    """Los spans de una ventana como filas crudas del lector actual (dependencias.ventanas)."""
    return [
        {
            "trace": span.traza,
            "span": span.span,
            "inicio_us": span.inicio_us,
            "duracion_us": span.duracion_us,
            "servicio": span.servicio,
            "operacion": span.nombre,
            "tags": span.atributos or {},
        }
        for span in spans
        if span.ventana == ventana
    ]


def _aristas_de_spans(spans, ventana, servicios_acotados):
    filas = edges_from_jaeger(payload_de_filas(_filas(spans, ventana)))
    if servicios_acotados is not None:
        acotados = set(servicios_acotados)
        filas = [f for f in filas if f["source"] in acotados and f["target"] in acotados and f["calls"] > 0]
    return filas


def observacion_v0(documento, spans):
    """La observación del motor actual reconstruida desde una observación 1.x del adaptador."""
    heredado = documento.heredado
    if heredado is None:
        raise _falla("la observación no viene del adaptador heredado: no tiene «heredado»", "heredado")
    v0 = {}
    derivadas = []
    if heredado.ventana_aristas is not None:
        derivadas = _aristas_de_spans(spans, heredado.ventana_aristas, heredado.servicios_acotados)
    por_par = {(fila["source"], fila["target"]): fila for fila in derivadas}
    if heredado.aristas is not None:
        filas = []
        usados = set()
        for arista in heredado.aristas:
            par = (arista.source, arista.target)
            if arista.desde_spans:
                if par not in por_par:
                    raise _falla(f"los spans no tienen la arista {arista.source} -> {arista.target}", "heredado.aristas")
                fila = dict(por_par[par])
                usados.add(par)
            else:
                fila = {"source": arista.source, "target": arista.target, **arista.resto}
            if arista.origen is not None:
                fila["origen"] = arista.origen
            filas.append(fila)
        sobrantes = sorted(set(por_par) - usados)
        if sobrantes and any(a.desde_spans for a in heredado.aristas):
            raise _falla(f"los spans tienen aristas que la observación v0 no tenía: {sobrantes}", "heredado.aristas")
        v0["aristas"] = filas
    if heredado.completo is not None:
        v0["completo"] = heredado.completo
    v0.update(heredado.declaraciones)
    if heredado.silencio_derivado is not None:
        silencio = heredado.silencio_derivado
        v0["silencio_por_arista"] = tasas_silencio(
            derivadas,
            edges_from_jaeger(payload_de_filas(_filas(spans, silencio.ventana_silencio))),
            duracion_meseta_s=silencio.duracion_meseta_s,
            duracion_silencio_s=silencio.duracion_silencio_s,
        )
    elif heredado.silencio_por_arista is not None:
        v0["silencio_por_arista"] = heredado.silencio_por_arista
    return v0


def salida_heredada(documento, spans):
    """Salida del motor actual (``motor.recomendacion.informar``) sobre la observación 1.x."""
    return informar(observacion_v0(documento, spans))


def reproducir(v0, filas=None, **opciones):
    """Salida del motor por el camino 1.x: adapta, escribe en un directorio temporal, relee y evalúa.

    Es la comprobación que usan los guiones de recálculo: la salida debe ser la de ``informar(v0)``.
    """
    documento, spans = observacion_de_v0(v0, filas, **opciones)
    with tempfile.TemporaryDirectory() as carpeta:
        leida = escribir_observacion(carpeta, documento, spans)
    return salida_heredada(leida.documento, leida.spans)


def _canonico(valor):
    return json.dumps(valor, sort_keys=True, ensure_ascii=False)


def _diferencia(original, reconstruida):
    for clave in sorted(set(original) | set(reconstruida)):
        if _canonico(original.get(clave)) != _canonico(reconstruida.get(clave)):
            return (
                f"la reconstrucción desde los spans no coincide con la observación v0 en «{clave}»: "
                f"{_canonico(original.get(clave))[:200]} frente a {_canonico(reconstruida.get(clave))[:200]}"
            )
    return "la reconstrucción no coincide con la observación v0"


def _nombre(ruta, raiz):
    """Ruta de un archivo, relativa a la raíz del repositorio si se da: la observación no depende de la máquina."""
    if raiz is None:
        return str(ruta)
    return Path(ruta).resolve().relative_to(Path(raiz).resolve()).as_posix()
