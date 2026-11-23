"""Observación ``plataforma/observacion`` 1.4.0 (05 §5.2 y §5.3).

Lo que la plataforma ingiere. Un documento JSON con la cabecera y las referencias, por
huella SHA-256, a las tablas grandes en JSON Lines (spans, métricas por servicio, energía).
La unidad es el span; las aristas son derivadas.

Decisiones donde la especificación no fija la forma (documentadas en f1-cierre):

- en los objetos de cabecera, cada campo es obligatorio como clave y puede valer null
  («no registrado»): así una captura antigua es válida sin inventar valores y ningún campo
  se omite en silencio;
- ``clasificacion_servicios.clases`` agrupa el mapa ``{servicio: clase}``;
- ``tablas`` referencia las tablas JSON Lines; ``manifiestos`` va en línea;
- en un span, ``atributos`` conserva todas las etiquetas originales, también las que se
  copian a campos estructurados: nada se pierde ni se reescribe;
- ``heredado`` solo lo escribe el adaptador del motor heredado (``plataforma/heredado``):
  guarda lo que la observación 1.0.0 no puede expresar y el motor actual necesita.

Versión 1.1.0 (MENOR, 05 §5.2 «Marcas de la recolección»): ``lectura`` en métricas y energía (nivel,
bordes leídos o solo la diferencia, campos no registrados) y ``asignaciones`` de pods a nodos en los
manifiestos. Todos opcionales: una observación 1.0.0 se lee igual y significa lo mismo.

Versión 1.2.0 (MENOR, recoleccion-cierre «Segunda parte»), también solo campos opcionales: en
``anfitrion``, el estado completo que el arnés registra en su cabecera (EPP, perfiles de energía, SMT,
CPU en línea, frecuencias límite, cpuset de cada nodo y afinidad del arnés); en ``conteo_externo``, el
archivo del generador del que sale el conteo y su huella; en ``huella_respuesta``, la ``forma`` del hash
(sobre los bytes o sobre la forma canónica del cuerpo); y ``archivo_declaraciones``, el archivo de
declaraciones del sistema con su huella, para que ``comparar`` pueda exigir el mismo en los dos lados.

Versión 1.3.0 (MENOR, enmienda E15): la declaración opcional ``carbono_incorporado`` (huella del equipo,
vida útil, fracción reservada y fuente), con la que el informe da el término ``M`` del SCI aparte de ``O``.

Versión 1.4.0 (MENOR, enmienda E21), solo campos opcionales: ``fuentes[].consultas``, cada consulta de una
fuente que funde varias (el censo de Online Boutique consulta Jaeger por servicio), y en ``carga`` el
arranque del generador antes de la meseta (``arranque_s``, ``viajes_arranque``).
"""

import re
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Annotated, Literal

from . import archivos
from .tipos import (
    ErrorDeValidacion,
    Json,
    Longitud,
    Nombre,
    NoNegativo,
    Positivo,
    ReglaId,
    Semver,
    Sha256,
    a_json,
    campo,
    desde_json,
    registro,
)
from .version import admitir

ESQUEMA = "plataforma/observacion"
VERSION = "1.4.0"

Tramo = Literal["meseta", "silencio", "reposo", "drenaje", "arranque"]
TipoFuente = Literal["jaeger", "otlp", "zipkin", "prometheus", "cgroup", "rapl", "perf", "manifiestos"]
ClaseServicio = Literal["aplicacion", "almacen", "intermediario", "telemetria"]
TipoSpan = Literal["server", "client", "producer", "consumer", "internal"]
Origen = Literal["operador", "analisis_estatico", "medida"]
Direccion = Literal["respuesta", "peticion"]


def _error(mensaje, ruta, nombre):
    return ErrorDeValidacion(mensaje, f"{ruta}.{nombre}" if ruta else nombre)


# ---------------------------------------------------------------- cabecera


@registro
class Imagen:
    servicio: Nombre
    imagen: Nombre
    digest: str | None


@registro
class Sistema:
    nombre: Nombre
    version: str | None
    namespace: str | None
    imagenes: list[Imagen]


@registro
class Protocolo:
    """Protocolo inscrito de la captura y la celda del diseño que esta observación ocupa."""

    id: str | None
    archivo: str | None
    sha256: Sha256 | None
    commit: str | None
    condicion: str | None
    nivel_carga: int | str | None
    repeticion: int | None
    bloque: int | str | None


@registro
class CpusetNodo:
    """CPU de un nodo del clúster: el ``cpuset.cpus`` configurado y el efectivo (1.2.0)."""

    cpus: str | None
    efectivo: str | None


@registro
class Anfitrion:
    no_turbo: bool | None
    perf_event_paranoid: int | None
    nmi_watchdog: int | None
    swappiness: int | None
    gobernador: str | None
    cpuset_generador: str | None
    kernel: str | None
    modelo: str | None
    epp: str | None = campo(opcional=True, descripcion="Preferencia de energía y rendimiento del gobernador (desde 1.2.0)")
    perfil_energia: str | None = campo(opcional=True, descripcion="powerprofilesctl get (desde 1.2.0)")
    perfil_plataforma: str | None = campo(opcional=True, descripcion="/sys/firmware/acpi/platform_profile (desde 1.2.0)")
    smt: int | None = campo(opcional=True, descripcion="Hilos simultáneos activos: 1 o 0 (desde 1.2.0)")
    cpus_en_linea: str | None = campo(opcional=True, descripcion="Desde 1.2.0")
    frecuencia_min_khz: NoNegativo | None = campo(opcional=True, descripcion="Desde 1.2.0")
    frecuencia_max_khz: NoNegativo | None = campo(opcional=True, descripcion="Desde 1.2.0")
    cpuset_nodos: dict[str, CpusetNodo] | None = campo(opcional=True, descripcion="Por nodo del clúster (desde 1.2.0)")
    afinidad_arnes: str | None = campo(opcional=True, descripcion="CPU en que corre el arnés (desde 1.2.0)")


@registro
class Ventana:
    """Intervalo semiabierto [inicio_us, fin_us) de la corrida con su tramo."""

    id: Nombre
    tramo: Tramo
    inicio_us: NoNegativo
    fin_us: NoNegativo
    trazado: bool

    def validar(self, ruta):
        if self.fin_us <= self.inicio_us:
            raise _error(f"debe ser mayor que inicio_us ({self.inicio_us}), no {self.fin_us}", ruta, "fin_us")


@registro
class OperacionUF:
    servicio_entrada: str | None
    metodo: str | None
    ruta_plantilla: str | None


@registro
class ConteoExterno:
    ventana: Nombre
    conteo: NoNegativo
    fuente: Nombre
    archivo: str | None = campo(opcional=True, descripcion="Registro del generador del que sale el conteo (desde 1.2.0)")
    sha256: Sha256 | None = campo(opcional=True, descripcion="Huella de ese registro (desde 1.2.0)")


@registro
class UnidadFuncional:
    """Operación de entrada que la observación declara como unidad de trabajo útil (01 §1.1)."""

    nombre: str | None
    operacion: OperacionUF
    criterio_exito: int | None = campo(descripcion="Código de estado HTTP que cuenta como éxito")
    conteo_externo: list[ConteoExterno]


@registro
class Fuente:
    """Un archivo crudo de una fuente, con su huella y lo que la lectura descartó por motivo."""

    id: Nombre
    tipo: TipoFuente
    archivo: Nombre
    sha256: Sha256
    consulta: str | None
    limite: NoNegativo | None
    truncada: bool
    descartes: dict[str, NoNegativo]
    consultas: list[str] | None = campo(
        opcional=True, descripcion="Cada consulta de una fuente que funde varias, por separado; entonces consulta es null (desde 1.4.0)"
    )


@registro
class Muestreo:
    politica: Literal["completo", "cabecera_uniforme", "otra"]
    tasa: float | None


@registro
class Trazado:
    """Política de muestreo (null: no declarada), resolución por servicio y estructura de las trazas."""

    muestreo: Muestreo | None
    resolucion_us: dict[str, Positivo | Literal["inferida"]]
    estructura: Literal["arbol", "plana"]


@registro
class ClasificacionServicios:
    clases: dict[str, ClaseServicio]
    servicio_entrada: str | None
    servicios_con_actividad_propia: list[Nombre]
    almacenes_de: dict[str, list[Nombre]]


@registro
class PlantillaRuta:
    regex: Nombre
    plantilla: Nombre

    def validar(self, ruta):
        try:
            re.compile(self.regex)
        except re.error as exc:
            raise _error(f"expresión regular inválida: {exc}", ruta, "regex") from None


@registro
class RecursoRelacionado:
    """Escrituras que la observación declara relacionadas con una lectura de R5 (01 §1.4.4)."""

    proveedor: Nombre
    punto_de_acceso: Nombre
    escrituras: list[Nombre]


@registro
class PuntosDeAcceso:
    plantillas_ruta: list[PlantillaRuta]
    rutas_salud: list[str]
    metodos_lectura: list[str]
    recursos_relacionados: list[RecursoRelacionado] | None = campo(opcional=True)


@registro
class Carga:
    generador: str | None
    modelo: Literal["abierto", "cerrado"] | None
    tasa: float | None
    usuarios: NoNegativo | None
    cardinalidad_claves: dict[str, NoNegativo]
    semilla: int | None
    arranque_s: float | None = campo(opcional=True, descripcion="Arranque del generador antes de la meseta, en s; no cuenta en la unidad funcional (desde 1.4.0)")
    viajes_arranque: NoNegativo | None = campo(opcional=True, descripcion="Viajes emitidos durante el arranque (desde 1.4.0)")

    def validar(self, ruta):
        if self.modelo == "abierto" and self.tasa is None:
            raise _error("una carga abierta declara su tasa", ruta, "tasa")
        if self.modelo == "cerrado" and self.usuarios is None:
            raise _error("una carga cerrada declara sus usuarios", ruta, "usuarios")


@registro
class ReferenciaTabla:
    archivo: Nombre = campo(descripcion="Ruta relativa al documento de la observación")
    sha256: Sha256
    registros: NoNegativo


@registro
class Tablas:
    spans: ReferenciaTabla | None = campo(opcional=True)
    metricas: ReferenciaTabla | None = campo(opcional=True)
    energia: ReferenciaTabla | None = campo(opcional=True)


# ---------------------------------------------------------------- manifiestos


@registro
class ObjetoAutoescalado:
    tipo: Literal["HorizontalPodAutoscaler", "ScaledObject", "VerticalPodAutoscaler"]
    nombre: Nombre
    objetivo: Nombre


Intervalo = Annotated[list[NoNegativo], Longitud(2, 2)]


@registro
class Despliegue:
    nombre: Nombre
    servicio: Nombre
    replicas_declaradas: NoNegativo | None
    replicas_por_ventana: dict[str, Intervalo]
    limites: dict[str, Json]
    volumenes_persistentes: bool

    def validar(self, ruta):
        for ventana, (minimo, maximo) in self.replicas_por_ventana.items():
            if minimo > maximo:
                raise _error(f"[min, max] con min > max: {[minimo, maximo]}", ruta, f"replicas_por_ventana.{ventana}")


@registro
class Nodo:
    nombre: Nombre
    region: str | None
    zona: str | None


@registro
class Asignacion:
    """Nodo en que corrió un pod en las ventanas en que se observó (1.1.0)."""

    pod: Nombre
    servicio: Nombre
    nodo: Nombre
    ventanas: list[Nombre]


@registro
class Manifiestos:
    archivo: Nombre
    sha256: Sha256
    objetos_autoescalado: list[ObjetoAutoescalado]
    despliegues: list[Despliegue]
    nodos: list[Nodo]
    asignaciones: list[Asignacion] | None = campo(opcional=True, descripcion="Desde 1.1.0")


# ---------------------------------------------------------------- declaraciones (05 §5.3)


@registro
class SinEstado:
    servicio: Nombre
    declarado: bool
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class ToleranciaDeclarada:
    proveedor: Nombre
    punto_de_acceso: Nombre
    tolerancia_s: float
    clave_completa: bool
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)

    def validar(self, ruta):
        if not self.tolerancia_s > 0:
            raise _error(f"debe ser mayor que cero (τ > 0), no {self.tolerancia_s!r}", ruta, "tolerancia_s")


@registro
class NoTolera:
    proveedor: Nombre
    punto_de_acceso: Nombre
    no_tolera: Literal[True]
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class ProyeccionMuestra:
    consumidor: Nombre
    proveedor: Nombre
    punto_de_acceso: Nombre
    direccion: Direccion
    campos: list[Nombre]
    muestra: Nombre
    sha256: Sha256
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class ProyeccionMedida:
    consumidor: Nombre
    proveedor: Nombre
    punto_de_acceso: Nombre
    direccion: Direccion
    bytes_usados: NoNegativo
    metodo: Nombre
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class PoliticaOperacional:
    alcance: Nombre
    etiqueta: Nombre
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class SinPoliticasOperacionales:
    sin_politicas_operacionales: Literal[True]
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class FactorEmision:
    valor_g_kwh: float
    tipo: Literal["medio", "margen_combinado", "margen_operacion", "ciclo_de_vida"]
    fuente: Nombre
    anio: int
    url: Nombre
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class Alpha:
    w_por_nucleo: float
    intervalo: Annotated[list[float], Longitud(2, 2)]
    r2: float
    ventanas_calibracion: list[Nombre]
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class CarbonoIncorporado:
    """Carbono incorporado del equipo, para el término ``M`` del SCI (05 §5.3, enmienda E15; desde 1.3.0).

    ``M`` por unidad funcional en una ventana de ``t`` segundos con ``U`` unidades:
    ``te_kgco2e · 1000 · t / (vida_util_anios · 365,25 · 86 400) · fraccion_reservada / U`` gCO₂e.
    """

    te_kgco2e: float = campo(descripcion="Huella de fabricación del equipo, kgCO2e")
    vida_util_anios: float
    fraccion_reservada: float = campo(descripcion="Fracción del equipo reservada a la carga, en (0, 1]")
    fuente: Nombre
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)

    def validar(self, ruta):
        if not self.te_kgco2e > 0:
            raise _error("la huella del equipo debe ser positiva", ruta, "te_kgco2e")
        if not self.vida_util_anios > 0:
            raise _error("la vida útil debe ser positiva", ruta, "vida_util_anios")
        if not 0 < self.fraccion_reservada <= 1:
            raise _error("la fracción reservada debe estar en (0, 1]", ruta, "fraccion_reservada")


@registro
class FirmaDeOperacion:
    secuencia: list[Nombre] = campo(descripcion="Puntos de acceso de las llamadas de la traza, en orden")
    operacion: Nombre


@registro
class OperacionPorFirma:
    """Asignación declarada de operación por la secuencia de puntos de acceso (01 §1.2.6)."""

    firmas: list[FirmaDeOperacion]
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class ActivacionUnica:
    operacion: Nombre
    servicios: list[Nombre]
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class Preferencia:
    orden: list[ReglaId]
    origen: Origen
    evidencia: list[str] | None = campo(opcional=True)


@registro
class Declaraciones:
    sin_estado: list[SinEstado] | None = campo(opcional=True)
    tolerancia_obsolescencia: list[ToleranciaDeclarada | NoTolera] | None = campo(opcional=True)
    proyecciones: list[ProyeccionMuestra | ProyeccionMedida] | None = campo(opcional=True)
    operacional: list[PoliticaOperacional] | SinPoliticasOperacionales | None = campo(opcional=True)
    factor_emision: FactorEmision | None = campo(opcional=True)
    alpha: Alpha | None = campo(opcional=True)
    operacion_por_firma: OperacionPorFirma | None = campo(opcional=True)
    activacion_unica: list[ActivacionUnica] | None = campo(opcional=True)
    preferencia: Preferencia | None = campo(opcional=True)
    carbono_incorporado: CarbonoIncorporado | None = campo(opcional=True, descripcion="Término M del SCI (desde 1.3.0)")


# ---------------------------------------------------------------- motor heredado


@registro
class AristaHeredada:
    """Una fila de ``aristas`` de la observación v0, en su orden.

    Con desde_spans, la fila se recalcula de los spans de la ventana de aristas y solo se
    guarda su identidad; sin él, la fila viene de una fuente sin spans (registro del
    front-end, grafos agregados del censo) y se guarda entera en ``resto``.
    """

    source: Nombre
    target: Nombre
    origen: str | None = campo(opcional=True)
    desde_spans: bool
    resto: dict[str, Json] | None = campo(opcional=True)

    def validar(self, ruta):
        if self.desde_spans and self.resto is not None:
            raise _error("una fila recalculada desde los spans no lleva valores guardados", ruta, "resto")
        if not self.desde_spans and self.resto is None:
            raise _error("una fila sin spans guarda sus valores", ruta, "resto")


@registro
class SilencioDerivado:
    """Parámetros con que el motor heredado calcula silencio_por_arista desde los spans."""

    ventana_meseta: Nombre
    ventana_silencio: Nombre
    duracion_meseta_s: float
    duracion_silencio_s: float


@registro
class RegistroHeredado:
    archivo: Nombre
    sha256: Sha256
    celda: dict[str, Json]


@registro
class Heredado:
    """Lo que el motor v0 necesita y la observación 1.0.0 no expresa (solo lo lee el adaptador)."""

    motor: Literal["v0"]
    registro: RegistroHeredado | None
    completo: bool | None = campo(opcional=True)
    declaraciones: dict[str, Json]
    aristas: list[AristaHeredada] | None = campo(opcional=True)
    ventana_aristas: str | None
    servicios_acotados: list[Nombre] | None
    silencio_derivado: SilencioDerivado | None = campo(opcional=True)
    silencio_por_arista: list[dict[str, Json]] | None = campo(opcional=True)

    def validar(self, ruta):
        if self.silencio_derivado is not None and self.silencio_por_arista is not None:
            raise _error("silencio derivado y guardado a la vez", ruta, "silencio_por_arista")
        if any(fila.desde_spans for fila in self.aristas or []) and self.ventana_aristas is None:
            raise _error("hay filas desde los spans y no se dice de qué ventana", ruta, "ventana_aristas")


# ---------------------------------------------------------------- documento


@registro
class ArchivoDeclaraciones:
    """Archivo de declaraciones del sistema con que se recolectó la observación (1.2.0)."""

    archivo: Nombre = campo(descripcion="Nombre del archivo (sin directorio: la huella no depende de la máquina)")
    sha256: Sha256
    version: Semver


@registro
class Observacion:
    """Observación de una corrida: cabecera, declaraciones y referencias a las tablas."""

    esquema: Literal["plataforma/observacion"]
    version: Semver
    sistema: Sistema
    protocolo: Protocolo
    anfitrion: Anfitrion
    ventanas: list[Ventana]
    unidad_funcional: UnidadFuncional
    fuentes: list[Fuente]
    trazado: Trazado | None = campo(opcional=True, descripcion="Obligatorio para los predicados por traza")
    clasificacion_servicios: ClasificacionServicios
    puntos_de_acceso: PuntosDeAcceso
    declaraciones: Declaraciones | None = campo(opcional=True)
    carga: Carga
    tablas: Tablas
    manifiestos: Manifiestos | None = campo(opcional=True)
    heredado: Heredado | None = campo(opcional=True)
    archivo_declaraciones: ArchivoDeclaraciones | None = campo(opcional=True, descripcion="Desde 1.2.0")

    def validar(self, ruta):
        ids = set()
        for i, ventana in enumerate(self.ventanas):
            if ventana.id in ids:
                raise _error(f"identificador de ventana repetido {ventana.id!r}", ruta, f"ventanas[{i}].id")
            ids.add(ventana.id)
        ordenadas = sorted(enumerate(self.ventanas), key=lambda par: par[1].inicio_us)
        for (_, anterior), (j, siguiente) in zip(ordenadas, ordenadas[1:]):
            if siguiente.inicio_us < anterior.fin_us:
                raise _error(
                    f"se solapa con la ventana {anterior.id!r} ([{anterior.inicio_us}, {anterior.fin_us}))",
                    ruta,
                    f"ventanas[{j}]",
                )
        for i, conteo in enumerate(self.unidad_funcional.conteo_externo):
            if conteo.ventana not in ids:
                raise _error(f"ventana inexistente {conteo.ventana!r}", ruta, f"unidad_funcional.conteo_externo[{i}].ventana")
        fuentes = set()
        for i, fuente in enumerate(self.fuentes):
            if fuente.id in fuentes:
                raise _error(f"identificador de fuente repetido {fuente.id!r}", ruta, f"fuentes[{i}].id")
            fuentes.add(fuente.id)
        for i, asignacion in enumerate((self.manifiestos.asignaciones or []) if self.manifiestos else []):
            for ventana in asignacion.ventanas:
                if ventana not in ids:
                    raise _error(f"ventana inexistente {ventana!r}", ruta, f"manifiestos.asignaciones[{i}].ventanas")
        for i, despliegue in enumerate(self.manifiestos.despliegues if self.manifiestos else []):
            for ventana in despliegue.replicas_por_ventana:
                if ventana not in ids:
                    raise _error(
                        f"ventana inexistente {ventana!r}", ruta, f"manifiestos.despliegues[{i}].replicas_por_ventana"
                    )
        if self.declaraciones and self.declaraciones.alpha:
            usadas = set(self.declaraciones.alpha.ventanas_calibracion)
            if not usadas:
                raise _error("α declara sus ventanas de calibración", ruta, "declaraciones.alpha.ventanas_calibracion")
        heredado = self.heredado
        if heredado is not None:
            if self.trazado is None or self.trazado.estructura != "plana":
                raise _error("una observación del adaptador heredado tiene estructura plana", ruta, "trazado")
            referidas = [heredado.ventana_aristas]
            if heredado.silencio_derivado:
                referidas += [heredado.silencio_derivado.ventana_meseta, heredado.silencio_derivado.ventana_silencio]
            for ventana in referidas:
                if ventana is not None and ventana not in ids:
                    raise _error(f"ventana inexistente {ventana!r}", ruta, "heredado")


# ---------------------------------------------------------------- tablas: spans


@registro
class Referencia:
    tipo: Literal["CHILD_OF", "FOLLOWS_FROM"]
    span: Nombre


@registro
class EstadoSpan:
    error: bool
    http: int | None
    rpc: str | None


@registro
class HttpSpan:
    metodo: str | None
    url: str | None
    ruta: str | None
    ruta_plantilla: str | None


@registro
class RpcSpan:
    sistema: str | None
    servicio: str | None
    metodo: str | None


@registro
class Destino:
    servicio: Nombre
    por: Literal["hijo_servidor", "rpc", "anfitrion", "peer"]


@registro
class Tamanos:
    peticion: NoNegativo | None
    respuesta: NoNegativo | None
    unidad: Literal["carga_util", "cable"]
    comprimido: bool


@registro
class HuellaRespuesta:
    tipo: Literal["hash", "tamano"]
    valor: Nombre
    forma: Literal["bytes", "canonica"] | None = campo(
        opcional=True, descripcion="Con tipo hash: sobre los bytes del cuerpo o sobre su forma canónica; ausente, bytes (desde 1.2.0)"
    )


@registro
class Span:
    """Un registro de spans.jsonl.gz, tras deduplicar por (traza, span, tipo)."""

    traza: Nombre
    span: Nombre
    padre: str | None = campo(descripcion="null solo si no se registró; nunca se omite")
    referencias: list[Referencia] | None = campo(opcional=True)
    servicio: Nombre
    instancia: str | None
    tipo: TipoSpan
    nombre: str
    inicio_us: NoNegativo
    duracion_us: NoNegativo
    ventana: str | None
    estado: EstadoSpan
    http: HttpSpan | None = campo(opcional=True, nulo=True)
    rpc: RpcSpan | None = campo(opcional=True, nulo=True)
    destino: Destino | None = campo(
        opcional=True, nulo=True, descripcion="En spans cliente; ausente o null si no se resolvió (motivo en descartes)"
    )
    tamanos: Tamanos | None = campo(opcional=True, nulo=True)
    clave_lectura: str | None = campo(opcional=True, nulo=True)
    huella_respuesta: HuellaRespuesta | None = campo(opcional=True, nulo=True)
    atributos: dict[str, Json] | None = campo(opcional=True)

    @property
    def identidad(self):
        return (self.traza, self.span, self.tipo)


# ---------------------------------------------------------------- tablas: métricas y energía


@registro
class Bordes:
    """Valor de un contador en el inicio y en el fin de la ventana (no solo la diferencia)."""

    inicio: NoNegativo
    fin: NoNegativo


@registro
class CpuCgroup:
    usage_usec: Bordes
    nr_periods: Bordes
    nr_throttled: Bordes
    throttled_usec: Bordes


@registro
class MemoriaCgroup:
    current_muestras: list[NoNegativo]
    pgfault: Bordes
    pgmajfault: Bordes
    workingset_refault_anon: Bordes
    workingset_refault_file: Bordes
    pswpin: Bordes
    pswpout: Bordes
    psi_some_total_us: Bordes
    psi_full_total_us: Bordes


@registro
class PerfCgroup:
    instrucciones: Bordes
    ciclos: Bordes
    ciclos_ref: Bordes
    time_enabled: Bordes
    time_running: Bordes


@registro
class RedPod:
    rx_bytes: Bordes
    tx_bytes: Bordes


@registro
class Lectura:
    """Cómo se obtuvo un registro de métricas o de energía (1.1.0). Ausente: lecturas por pod en los bordes.

    Con ``bordes: diferencia`` la fuente solo guardó la diferencia en la ventana: cada contador vale
    ``{inicio: 0, fin: Δ}``. ``no_registrados`` nombra con su ruta (``cpu.nr_periods``) los campos que la
    fuente no registró; llevan 0 de relleno y nunca se leen como cero.
    """

    nivel: Literal["pod", "servicio", "anfitrion"]
    bordes: Literal["lecturas", "diferencia"]
    no_registrados: list[Nombre]


@registro
class MetricaServicio:
    """Un registro de metricas.jsonl por (ventana, pod, contenedor)."""

    ventana: Nombre
    servicio: Nombre
    pod: Nombre
    contenedor: Nombre
    cgroup: Nombre
    cpu: CpuCgroup
    memoria: MemoriaCgroup
    perf: PerfCgroup | None
    red: RedPod | None
    limite_cpu_milinucleos: NoNegativo | None
    reiniciado: bool
    lectura: Lectura | None = campo(opcional=True, descripcion="Desde 1.1.0")


@registro
class RegistroEnergia:
    """Un registro de energia.jsonl por (ventana, dominio). core y package nunca se suman."""

    ventana: Nombre
    dominio: Literal["package", "core", "uncore", "dram", "psys"]
    energia_uj_inicio: NoNegativo
    energia_uj_fin: NoNegativo
    max_energy_range_uj: NoNegativo
    desbordes: NoNegativo
    lectura: Lectura | None = campo(opcional=True, descripcion="Desde 1.1.0")


# ---------------------------------------------------------------- lectura y escritura


@dataclass(frozen=True)
class ObservacionLeida:
    """Una observación con sus tablas cargadas y validadas."""

    documento: Observacion
    spans: tuple
    metricas: tuple
    energia: tuple
    sha256: str | None
    avisos: tuple = ()


@dataclass(frozen=True)
class Evaluabilidad:
    valor: bool
    motivos: tuple


TABLAS = (("spans", Span, "spans.jsonl.gz"), ("metricas", MetricaServicio, "metricas.jsonl.gz"), ("energia", RegistroEnergia, "energia.jsonl.gz"))


def observacion_desde_json(datos, archivo=None, avisos=None):
    """Valida un documento de observación ya decodificado."""
    return _documento(datos, archivo, [] if avisos is None else avisos)[0]


def _documento(datos, archivo, avisos):
    tolerar, propios = admitir(datos, ESQUEMA, VERSION, archivo)
    avisos.extend(propios)
    try:
        return desde_json(Observacion, datos, tolerar_desconocidos=tolerar, avisos=avisos), tolerar
    except ErrorDeValidacion as exc:
        raise exc.en(archivo=archivo) from None


def leer_observacion(ruta):
    """Lee una observación y sus tablas; comprueba huellas, tipos y referencias cruzadas."""
    ruta = Path(ruta)
    datos, sha = archivos.leer_json(ruta)
    avisos = []
    documento, tolerar = _documento(datos, ruta, avisos)
    cargadas = {}
    for nombre, tipo, _ in TABLAS:
        referencia = getattr(documento.tablas, nombre)
        if referencia is None:
            cargadas[nombre] = ()
            continue
        tabla = ruta.parent / referencia.archivo
        registros = []
        for linea, valor in archivos.leer_jsonl(tabla, referencia.sha256):
            try:
                registros.append(desde_json(tipo, valor, tolerar_desconocidos=tolerar, avisos=avisos))
            except ErrorDeValidacion as exc:
                raise exc.en(archivo=tabla, linea=linea) from None
        if len(registros) != referencia.registros:
            raise ErrorDeValidacion(
                f"tiene {len(registros)} registros y la referencia declara {referencia.registros}",
                f"tablas.{nombre}.registros",
                ruta,
            )
        cargadas[nombre] = tuple(registros)
    leida = ObservacionLeida(documento, cargadas["spans"], cargadas["metricas"], cargadas["energia"], sha, tuple(avisos))
    comprobar_referencias(leida, ruta)
    return leida


def comprobar_referencias(leida, archivo=None):
    """Comprobaciones entre el documento y sus tablas (05 §5.2, validación adicional en código)."""
    documento = leida.documento
    ventanas = {ventana.id: ventana for ventana in documento.ventanas}
    vistos = {}
    for i, span in enumerate(leida.spans):
        ruta = f"spans[{i}]"
        if span.identidad in vistos:
            raise ErrorDeValidacion(
                f"identidad (traza, span, tipo) repetida: {span.identidad}; ya en spans[{vistos[span.identidad]}]",
                ruta,
                archivo,
                categoria="identidad",
            )
        vistos[span.identidad] = i
        if span.ventana is not None:
            ventana = ventanas.get(span.ventana)
            if ventana is None:
                raise ErrorDeValidacion(f"ventana inexistente {span.ventana!r}", f"{ruta}.ventana", archivo)
            if not ventana.inicio_us <= span.inicio_us < ventana.fin_us:
                raise ErrorDeValidacion(
                    f"inicio_us {span.inicio_us} fuera de la ventana {span.ventana!r}", f"{ruta}.ventana", archivo
                )
        elif any(v.inicio_us <= span.inicio_us < v.fin_us for v in documento.ventanas):
            raise ErrorDeValidacion("el span empieza dentro de una ventana y no la nombra", f"{ruta}.ventana", archivo)
    if documento.trazado and documento.trazado.estructura == "arbol" and leida.spans:
        if not any(span.tipo == "server" for span in leida.spans):
            raise ErrorDeValidacion("estructura «arbol» sin ningún span server", "trazado.estructura", archivo)
    for nombre, registros in (("metricas", leida.metricas), ("energia", leida.energia)):
        for i, registro in enumerate(registros):
            if registro.ventana not in ventanas:
                raise ErrorDeValidacion(f"ventana inexistente {registro.ventana!r}", f"{nombre}[{i}].ventana", archivo)


def evaluabilidad(leida):
    """Si la observación es evaluable (01 §1.2.1). Una fuente truncada la deja no evaluable."""
    motivos = [f"fuente_truncada:{fuente.id}" for fuente in leida.documento.fuentes if fuente.truncada]
    return Evaluabilidad(not motivos, tuple(motivos))


def escribir_observacion(directorio, documento, spans=(), metricas=(), energia=(), nombre="observacion.json"):
    """Escribe las tablas no vacías y el documento que las referencia; devuelve la observación leída."""
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    referencias = {}
    for (campo_tabla, _, archivo), registros in zip(TABLAS, (spans, metricas, energia)):
        if not registros:
            referencias[campo_tabla] = None
            continue
        ordenados = sorted(registros, key=_clave_de_orden(campo_tabla))
        sha, cuantos = archivos.escribir_jsonl(directorio / archivo, [a_json(r) for r in ordenados])
        referencias[campo_tabla] = ReferenciaTabla(archivo=archivo, sha256=sha, registros=cuantos)
    documento = replace(documento, tablas=Tablas(**referencias))
    archivos.escribir_json(directorio / nombre, a_json(documento))
    return leer_observacion(directorio / nombre)


def _clave_de_orden(tabla):
    """Orden canónico de cada tabla: el resultado no depende del orden de captura (P5)."""
    if tabla == "spans":
        return lambda s: (s.inicio_us, s.traza, s.span, s.tipo)
    if tabla == "metricas":
        return lambda m: (m.ventana, m.servicio, m.pod, m.contenedor)
    return lambda e: (e.ventana, e.dominio)


def no_registrado(registro, campo):
    """Si la fuente no registró ``campo`` (ruta «cpu.nr_periods») de un registro de métricas o de energía."""
    lectura = getattr(registro, "lectura", None)
    return lectura is not None and campo in lectura.no_registrados
