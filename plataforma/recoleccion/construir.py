"""Arma la observación 1.4.0 de una recolección y la escribe de forma determinista (05 §5.0, §5.2).

Junta las trazas normalizadas de todas las fuentes (deduplicadas también entre fuentes), las ventanas,
las métricas, la energía, los manifiestos y el contexto, y las declaraciones del sistema. Cada fuente
queda en ``fuentes`` con su archivo (relativo al directorio de la observación), su SHA-256, su consulta,
su límite, si se truncó y sus descartes por motivo. Cada span recibe la ventana que contiene su inicio
(01 §1.0); de una fuente atada a sus ventanas (el volcado de un censo, que cubre más que su meseta y su
silencio) se descartan, con el motivo ``fuera_de_ventana``, los spans que no caen en ninguna. La misma
entrada produce los mismos bytes: el modelo ordena las tablas y las claves.
"""

import os
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.observacion import Observacion, RegistroEnergia, MetricaServicio, Span, escribir_observacion
    from ..modelo.tipos import ErrorDeValidacion, a_json, desde_json
    from ..modelo.observacion import VERSION
else:
    from modelo import archivos
    from modelo.observacion import Observacion, RegistroEnergia, MetricaServicio, Span, escribir_observacion
    from modelo.tipos import ErrorDeValidacion, a_json, desde_json
    from modelo.observacion import VERSION

from .declaraciones import copiar_muestras, huellas_por_proveedor, tamanos_por_servicio
from .trazas import ContextoNormalizacion, normalizar, resoluciones


@dataclass
class FuenteTrazas:
    """Una fuente de trazas ya leída, con el archivo crudo del que se leyó."""

    id: str
    lectura: object  # trazas.LecturaTrazas
    archivo: Path
    solo_en_ventanas: bool = False  # descarta, con motivo, los spans que no caen en ninguna ventana
    consultas: list | None = None  # cada consulta de una fuente que funde varias (observación 1.4.0)


@dataclass
class FuenteArchivo:
    """Una fuente que no es de trazas (métricas, energía, manifiestos), con su archivo crudo."""

    id: str
    tipo: str
    archivo: Path
    consulta: str | None = None
    descartes: dict = field(default_factory=dict)


@dataclass
class Partes:
    """Todo lo que la recolección reunió para una observación."""

    trazas: list = field(default_factory=list)  # [FuenteTrazas]
    otras: list = field(default_factory=list)  # [FuenteArchivo]
    ventanas: list = field(default_factory=list)
    metricas: list = field(default_factory=list)
    energia: list = field(default_factory=list)
    conteo_externo: list = field(default_factory=list)
    protocolo: dict | None = None
    anfitrion: dict | None = None
    carga: dict | None = None
    namespace: str | None = None
    imagenes: list = field(default_factory=list)
    manifiestos: dict | None = None  # sin archivo ni huella
    manifiestos_archivo: Path | None = None
    avisos: list = field(default_factory=list)
    resoluciones: dict = field(default_factory=dict)  # servicio -> µs, de la etiqueta trazado.resolucion_us
    digests: dict = field(default_factory=dict)  # (servicio, imagen) -> {digest}, de los volcados de pods


# Versión mínima que expresa el contenido (como el informe, que solo pasa a 1.1.0 con carbono): una captura
# que no trae nada de lo que añadió 1.2.0 se escribe 1.1.0, con los mismos bytes que antes; 1.3.0 solo si
# las declaraciones traen el carbono incorporado (M); 1.4.0 solo si alguna fuente separa sus consultas o la
# carga registra el arranque del generador. Desde 1.2.0 se registra el archivo de declaraciones.
VERSION_ANTERIOR = "1.1.0"
VERSION_1_2 = "1.2.0"
VERSION_1_3 = "1.3.0"
CAMPOS_CARGA_1_4 = ("arranque_s", "viajes_arranque")
CAMPOS_ANFITRION_1_2 = ("epp", "perfil_energia", "perfil_plataforma", "smt", "cpus_en_linea", "frecuencia_min_khz", "frecuencia_max_khz", "cpuset_nodos", "afinidad_arnes")

NULOS_PROTOCOLO = dict.fromkeys(("id", "archivo", "sha256", "commit", "condicion", "nivel_carga", "repeticion", "bloque"))
NULOS_ANFITRION = dict.fromkeys(("no_turbo", "perf_event_paranoid", "nmi_watchdog", "swappiness", "gobernador", "cpuset_generador", "kernel", "modelo"))
NULOS_CARGA = {"generador": None, "modelo": None, "tasa": None, "usuarios": None, "cardinalidad_claves": {}, "semilla": None}


def relativa(ruta, base):
    return Path(os.path.relpath(Path(ruta).resolve(), Path(base).resolve())).as_posix()


def ventana_de(ventanas, instante):
    for ventana in ventanas:
        if ventana["inicio_us"] <= instante < ventana["fin_us"]:
            return ventana["id"]
    return None


def spans_de(partes, declaracion):
    """(spans normalizados con ventana, descartes por fuente) de todas las fuentes de trazas."""
    contexto = ContextoNormalizacion(
        alias_servicios=dict(declaracion.alias_servicios or {}),
        servicios_rpc=dict(declaracion.servicios_rpc or {}),
        tamanos=tamanos_por_servicio(declaracion),
        huellas=huellas_por_proveedor(declaracion),
        plantillas=list(declaracion.puntos_de_acceso.plantillas_ruta),
    )
    vistos = {}
    descartes = {}
    for fuente in partes.trazas:
        propios = Counter(fuente.lectura.descartes)
        for registro in normalizar(fuente.lectura.crudos, contexto, partes.avisos, propios):
            if fuente.solo_en_ventanas and ventana_de(partes.ventanas, registro["inicio_us"]) is None:
                propios["fuera_de_ventana"] += 1
                continue
            identidad = (registro["traza"], registro["span"], registro["tipo"])
            anterior = vistos.get(identidad)
            if anterior is None:
                vistos[identidad] = registro
            elif anterior == registro:
                propios["duplicados"] += 1
            else:
                raise ErrorDeValidacion(f"identidad (traza, span, tipo) repetida con contenido distinto entre fuentes: {identidad}", "spans", categoria="identidad")
        descartes[fuente.id] = {k: v for k, v in sorted(propios.items()) if v}
    spans = []
    for registro in vistos.values():
        registro["ventana"] = ventana_de(partes.ventanas, registro["inicio_us"])
        spans.append(registro)
    partes.resoluciones = resoluciones(contexto, partes.avisos)
    return spans, descartes


def usa_campos_1_2(documento, spans):
    """Si el documento lleva algún campo de 1.2.0 (entonces también la huella del archivo de declaraciones)."""
    anfitrion = documento["anfitrion"] or {}
    if any(anfitrion.get(c) is not None for c in CAMPOS_ANFITRION_1_2):
        return True
    if any(c.get("archivo") is not None or c.get("sha256") is not None for c in documento["unidad_funcional"]["conteo_externo"]):
        return True
    return any((s.get("huella_respuesta") or {}).get("forma") is not None for s in spans)


def usa_campos_1_4(documento):
    """Si el documento lleva algún campo de 1.4.0: consultas separadas en una fuente o el arranque de la carga."""
    if any(f.get("consultas") is not None for f in documento["fuentes"]):
        return True
    return any((documento["carga"] or {}).get(c) is not None for c in CAMPOS_CARGA_1_4)


def _conteo(conteo, destino):
    """Un conteo externo con el registro del generador nombrado relativo al directorio de la observación."""
    conteo = dict(conteo)
    if isinstance(conteo.get("archivo"), Path):
        conteo["archivo"] = relativa(conteo["archivo"], destino)
    return conteo


def estructura(spans):
    """``arbol`` si hay spans servidor y referencias al padre; si no, ``plana`` (01 §1.2.6)."""
    servidores = any(s["tipo"] == "server" for s in spans)
    padres = any(s["padre"] for s in spans)
    return "arbol" if servidores and padres else "plana"


def escribir(destino, partes, declaracion, ruta_declaraciones):
    """Escribe la observación en ``destino`` y devuelve (ObservacionLeida, avisos)."""
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    spans, descartes = spans_de(partes, declaracion)
    fuentes = []
    for fuente in partes.trazas:
        lectura = fuente.lectura
        if lectura.limite is None and not lectura.truncada:
            partes.avisos.append(f"{fuente.id}: límite de la consulta desconocido; «truncada: false» es una suposición, no un dato")
        if lectura.truncada:
            partes.avisos.append(f"{fuente.id}: la fuente alcanzó su límite ({lectura.limite}); la observación no es evaluable (01 §1.2.1)")
        fuentes.append(
            {
                "id": fuente.id,
                "tipo": lectura.formato,
                "archivo": relativa(fuente.archivo, destino),
                "sha256": archivos.sha256_de_archivo(fuente.archivo),
                "consulta": None if fuente.consultas else lectura.consulta,
                "limite": lectura.limite,
                "truncada": bool(lectura.truncada),
                "descartes": descartes[fuente.id],
                **({"consultas": list(fuente.consultas)} if fuente.consultas else {}),
            }
        )
    for fuente in partes.otras:
        fuentes.append(
            {
                "id": fuente.id,
                "tipo": fuente.tipo,
                "archivo": relativa(fuente.archivo, destino),
                "sha256": archivos.sha256_de_archivo(fuente.archivo),
                "consulta": fuente.consulta,
                "limite": None,
                "truncada": False,
                "descartes": dict(sorted(fuente.descartes.items())),
            }
        )
    trazado = None
    if partes.trazas:
        resolucion = dict(partes.resoluciones)
        for servicio, valor in declaracion.trazado.resolucion_us.items():
            if servicio in resolucion and resolucion[servicio] != valor:
                partes.avisos.append(f"{servicio}: resolución declarada {valor} µs y {resolucion[servicio]} µs en los spans; vale la declarada")
            resolucion[servicio] = valor
        trazado = {
            "muestreo": a_json(declaracion.trazado.muestreo) if declaracion.trazado.muestreo else None,
            "resolucion_us": dict(sorted(resolucion.items())),
            "estructura": estructura(spans),
        }
    uf = declaracion.unidad_funcional
    documento = {
        "esquema": "plataforma/observacion",
        "version": VERSION,
        "sistema": {"nombre": declaracion.sistema, "version": None, "namespace": partes.namespace, "imagenes": partes.imagenes},
        "protocolo": partes.protocolo or dict(NULOS_PROTOCOLO),
        "anfitrion": partes.anfitrion or dict(NULOS_ANFITRION),
        "ventanas": partes.ventanas,
        "unidad_funcional": {"nombre": uf.nombre, "operacion": a_json(uf.operacion), "criterio_exito": uf.criterio_exito, "conteo_externo": [_conteo(c, destino) for c in partes.conteo_externo]},
        "fuentes": fuentes,
        "clasificacion_servicios": a_json(declaracion.clasificacion_servicios),
        "puntos_de_acceso": a_json(declaracion.puntos_de_acceso),
        "carga": partes.carga or dict(NULOS_CARGA),
        "tablas": {},
    }
    declaraciones = copiar_muestras(declaracion, ruta_declaraciones, destino)
    if usa_campos_1_4(documento):
        documento["version"] = VERSION  # 1.4.0: consultas separadas o arranque de la carga
    elif declaraciones is not None and declaraciones.carbono_incorporado is not None:
        documento["version"] = VERSION_1_3  # la declaración de M
    elif usa_campos_1_2(documento, spans):
        documento["version"] = VERSION_1_2
    else:
        documento["version"] = VERSION_ANTERIOR
    if documento["version"] != VERSION_ANTERIOR:
        documento["archivo_declaraciones"] = {"archivo": Path(ruta_declaraciones).name, "sha256": archivos.sha256_de_archivo(ruta_declaraciones), "version": declaracion.version}
    if trazado is not None:
        documento["trazado"] = trazado
    if declaraciones is not None:
        documento["declaraciones"] = a_json(declaraciones)
    if partes.manifiestos is not None:
        documento["manifiestos"] = {
            "archivo": relativa(partes.manifiestos_archivo, destino),
            "sha256": archivos.sha256_de_archivo(partes.manifiestos_archivo),
            **partes.manifiestos,
        }
    observacion = desde_json(Observacion, documento)
    leida = escribir_observacion(
        destino,
        observacion,
        [desde_json(Span, s) for s in spans],
        [desde_json(MetricaServicio, m) for m in partes.metricas],
        [desde_json(RegistroEnergia, e) for e in partes.energia],
    )
    return leida, partes.avisos
