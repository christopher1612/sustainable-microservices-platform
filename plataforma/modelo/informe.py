"""Informe ``plataforma/informe`` 1.2.0 (05 §5.4).

Lo que la plataforma emite. Incluye todos los candidatos con su estado (01 §1.5), las
entradas con sus huellas y el conjunto completo de parámetros efectivos, marcando los que
se apartan del valor inscrito. Los valores que deciden van como racionales exactos en
cadena («17/33»); los que solo se muestran pueden ir redondeados aparte.

Decisiones donde la especificación no fija la forma (documentadas en f1-cierre):

- ``entradas.parametros`` da por parámetro el valor efectivo, el inscrito y si se desvía;
- ``calidad.trazas`` agrupa los conteos de trazas;
- un término lleva ``verdad`` verdadera, falsa o null (desconocida: evaluación trivalente,
  enmienda E2) y, si se quiere mostrar, ``valor_redondeado``;
- con ``evaluable`` falso no hay resultados; con verdadero son obligatorios ``calidad``,
  ``operaciones``, ``aristas``, ``linea_base`` y ``resultados`` (pueden estar vacíos: una
  observación sin candidatos lo declara con sus conteos, P9). ``prioridad`` y ``hotspots``
  son opcionales: la capa de prioridad es posterior al motor.

Versión 1.1.0 (MENOR): ``carbono``, opcional, con la energía medida del paquete por unidad funcional
en las ventanas de diagnóstico, su potencia y su productividad, el carbono operacional modelado con
el factor declarado, SCI con R = unidad funcional (sin el término incorporado si no se declara) y la
sensibilidad al factor (04 §4.3–§4.4). ``diagnosticar`` escribe 1.1.0 solo cuando lo incluye; un
informe sin energía sigue saliendo como 1.0.0, que significa lo mismo.

Versión 1.2.0 (MENOR): ``sensibilidad``, opcional, la rejilla de sensibilidad del catálogo sobre la misma
observación (el resultado de ``plataforma sensibilidad``, 02 §2.9), cuando se pide con ``diagnosticar
--sensibilidad``. Solo entonces el informe sale 1.2.0; el informe por defecto no cambia.
"""

from fractions import Fraction
from typing import Literal

from . import archivos
from .tipos import (
    ErrorDeValidacion,
    Json,
    Nombre,
    NoNegativo,
    Racional,
    ReglaId,
    Semver,
    Sha256,
    ValorExacto,
    a_json,
    campo,
    desde_json,
    registro,
)
from .version import admitir

ESQUEMA = "plataforma/informe"
VERSION = "1.2.0"

Estado = Literal["emitida", "no_emitida", "abstenida", "bloqueada"]
GuardaId = Literal["G1a", "G1b", "G3", "G4", "G5"]
OrigenGuarda = Literal["declarada", "evidenciada", "ambas", "catalogo"]


def _error(mensaje, ruta, nombre):
    return ErrorDeValidacion(mensaje, f"{ruta}.{nombre}" if ruta else nombre)


def valor_racional(texto):
    """Fraction de un ValorExacto; «+inf» no es racional y devuelve None."""
    return None if texto == "+inf" else Fraction(texto)


@registro
class VersionHuella:
    version: Semver
    sha256: Sha256


@registro
class Plataforma:
    version: Nombre
    commit: str | None


@registro
class ParametroEfectivo:
    """Valor con que se evaluó, valor inscrito (02 §2.9) y si difieren."""

    valor: Racional | list[Racional]
    inscrito: Racional | list[Racional]
    desviado: bool
    en_rejilla: bool | None = campo(descripcion="Si el valor efectivo está en la rejilla de sensibilidad inscrita")

    def validar(self, ruta):
        if self.desviado != (_normal(self.valor) != _normal(self.inscrito)):
            raise _error("no concuerda con valor e inscrito", ruta, "desviado")


def _normal(valor):
    if isinstance(valor, list):
        return tuple(Fraction(v) for v in valor)
    return Fraction(valor)


@registro
class Entradas:
    observacion_sha256: Sha256
    catalogo: VersionHuella
    plataforma: Plataforma
    parametros: dict[str, ParametroEfectivo]
    enmiendas_aplicadas: list[Nombre]


@registro
class Evaluable:
    valor: bool
    motivos: list[Nombre]

    def validar(self, ruta):
        if not self.valor and not self.motivos:
            raise _error("una observación no evaluable dice por qué", ruta, "motivos")


@registro
class ConteoTrazas:
    leidas: NoNegativo
    admitidas: NoNegativo
    ambiguas: NoNegativo
    huerfanas: NoNegativo
    incompletas: NoNegativo
    no_nominales: NoNegativo


@registro
class OrfArista:
    u: Nombre
    v: Nombre
    valor: Racional


@registro
class Calidad:
    trazas: ConteoTrazas
    spans_leidos: NoNegativo
    raices_extra_hoja: NoNegativo
    descartes: dict[str, NoNegativo]
    inc_W: Racional | None
    orf: list[OrfArista]
    resolucion_us: dict[str, NoNegativo]


@registro
class OperacionInforme:
    id: Nombre
    N_o: NoNegativo
    inc_o: Racional | None
    w: Racional | None
    nu: Racional | None


@registro
class AristaInforme:
    u: Nombre
    v: Nombre
    llamadas: NoNegativo
    cob_v: Racional | None
    ex: Racional | None
    consumidores_v: list[Nombre]
    k_estrella: Racional
    k_superados: list[Racional]


@registro
class LineaBaseKN:
    u: Nombre
    v: Nombre
    magnitud: Literal["llamadas", "bytes"]
    p: Racional
    k_superados: list[Racional]


@registro
class ParArista:
    u: Nombre
    v: Nombre


@registro
class Ingenua:
    elige: list[ParArista]
    eleccion_unica: bool


@registro
class LineaBase:
    k_n: list[LineaBaseKN]
    ingenua: Ingenua


@registro
class GuardaInforme:
    id: GuardaId
    estado: Literal["activa", "inactiva", "satisfecha_por_construccion", "no_aplicable", "no_evaluada"]
    origen: OrigenGuarda
    conflicto: bool
    evidencia: list[str]


@registro
class Alcance:
    operacion: str | None
    u: str | None
    v: str | None
    punto_de_acceso: str | None
    direccion: Literal["respuesta", "peticion"] | None


@registro
class Termino:
    nombre: Nombre
    valor: ValorExacto | None = campo(descripcion="null si el dato falta (término desconocido)")
    umbral: ValorExacto
    margen: ValorExacto | None = campo(opcional=True, nulo=True)
    verdad: bool | None = campo(descripcion="null: desconocido (evaluación trivalente, enmienda E2)")
    valor_redondeado: float | None = campo(opcional=True)


@registro
class GuardaResultado:
    id: GuardaId
    origen: OrigenGuarda
    evidencia: list[str]


@registro
class Postcondicion:
    magnitud: Nombre
    comparador: Literal[">=", "<=", "="]
    valor: float | Racional
    en_toda_transaccion: bool | None = campo(opcional=True)


@registro
class Ficha:
    transformacion: str
    compromisos: list[str]
    alcance_metrologico: str
    evidencia: str


@registro
class Resultado:
    """Un candidato (01 §1.5) con su estado; el informe incluye todos, no solo los emitidos."""

    id: Nombre
    regla: ReglaId
    alcance: Alcance
    estado: Estado
    terminos: list[Termino]
    estadisticos: dict[str, Json]
    calificadores: dict[str, Json]
    requisitos_faltantes: list[Nombre]
    guarda: GuardaResultado | None
    postcondicion: Postcondicion | None
    ficha: Ficha

    def validar(self, ruta):
        if self.estado == "no_emitida":
            falsos = [t for t in self.terminos if t.verdad is False]
            if not falsos:
                raise _error("un resultado no emitido lleva el término que falla (verdad falsa)", ruta, "terminos")
            if not any(t.margen is not None and t.margen != "+inf" and Fraction(t.margen) < 0 for t in falsos):
                raise _error("el término que falla lleva su margen negativo", ruta, "terminos")
        if self.estado == "abstenida" and not self.requisitos_faltantes:
            raise _error("un resultado abstenido nombra el requisito que falta", ruta, "requisitos_faltantes")
        if self.estado == "bloqueada" and self.guarda is None:
            raise _error("un resultado bloqueado nombra la guarda, su origen y su evidencia", ruta, "guarda")
        if self.estado != "bloqueada" and self.guarda is not None:
            raise _error(f"solo un resultado bloqueado lleva guarda, no uno {self.estado}", ruta, "guarda")


@registro
class Intervalo:
    mediana: float
    min: float
    max: float


@registro
class OrdenPrioridad:
    resultado_id: Nombre
    rango: NoNegativo
    grupo_empate: NoNegativo
    W: Intervalo | None
    componentes: dict[str, Json]
    energia_j_uf: float | None
    carbono_ug_uf: float | None
    instrucciones_uf: float | None
    criterio_desempate: str | None


@registro
class Prioridad:
    estado: Literal["calculada", "abstenida"]
    motivos: list[Nombre]
    ventanas_diagnostico: list[Nombre]
    orden: list[OrdenPrioridad]


@registro
class Hotspot:
    servicio: Nombre
    cuota: Intervalo
    en_H: bool
    recomendaciones: list[Nombre]
    etiqueta: Literal["tocado", "cobertura_incompleta", "sin_causa_comunicacional"]


@registro
class CarbonoInforme:
    """Carbono operacional por unidad funcional en las ventanas de diagnóstico (04 §4.3–§4.4; 1.1.0)."""

    ventanas: list[Nombre]
    dominios: list[Literal["package", "dram"]]
    clase_energia: Literal["medida"]
    energia_j_uf: Intervalo | None
    potencia_w: Intervalo | None
    productividad_uf_s: Intervalo | None
    factor: dict[str, Json] | None
    clase_carbono: Literal["modelada"]
    operacional_ug_uf: Intervalo | None
    incorporado_ug_uf: float | None
    sci_ug_uf: Intervalo | None
    sensibilidad_factor: list[dict[str, Json]]
    frontera: str
    motivos: list[str]

    def validar(self, ruta):
        if self.operacional_ug_uf is not None and self.factor is None:
            raise _error("el carbono operacional exige el factor declarado", ruta, "factor")


@registro
class Informe:
    esquema: Literal["plataforma/informe"]
    version: Semver
    entradas: Entradas
    evaluable: Evaluable
    calidad: Calidad | None = campo(opcional=True)
    operaciones: list[OperacionInforme] | None = campo(opcional=True)
    aristas: list[AristaInforme] | None = campo(opcional=True)
    linea_base: LineaBase | None = campo(opcional=True)
    guardas: list[GuardaInforme]
    resultados: list[Resultado] | None = campo(opcional=True)
    prioridad: Prioridad | None = campo(opcional=True)
    hotspots: list[Hotspot] | None = campo(opcional=True)
    carbono: CarbonoInforme | None = campo(opcional=True, descripcion="Desde 1.1.0")
    sensibilidad: dict[str, Json] | None = campo(opcional=True, descripcion="Rejilla de sensibilidad del catálogo sobre la misma observación (desde 1.2.0)")
    advertencias: list[str]

    def validar(self, ruta):
        if self.sensibilidad is not None:
            if self.sensibilidad.get("tipo") != "plataforma/sensibilidad":
                raise _error("se espera el resultado de la sensibilidad (tipo plataforma/sensibilidad)", ruta, "sensibilidad")
            if self.sensibilidad.get("observacion_sha256") != self.entradas.observacion_sha256:
                raise _error("la sensibilidad es de otra observación", ruta, "sensibilidad.observacion_sha256")
            if (self.sensibilidad.get("catalogo") or {}).get("sha256") != self.entradas.catalogo.sha256:
                raise _error("la sensibilidad es de otro catálogo", ruta, "sensibilidad.catalogo")
        if not self.evaluable.valor:
            if self.resultados is not None:
                raise _error("una observación no evaluable no lleva resultados", ruta, "resultados")
            return
        for nombre in ("calidad", "operaciones", "aristas", "linea_base", "resultados"):
            if getattr(self, nombre) is None:
                raise _error("obligatorio en una observación evaluable (puede estar vacío)", ruta, nombre)
        ids = set()
        for i, resultado in enumerate(self.resultados):
            if resultado.id in ids:
                raise _error(f"identificador repetido {resultado.id!r}", ruta, f"resultados[{i}].id")
            ids.add(resultado.id)
        for i, fila in enumerate(self.prioridad.orden if self.prioridad else []):
            if fila.resultado_id not in ids:
                raise _error(f"resultado inexistente {fila.resultado_id!r}", ruta, f"prioridad.orden[{i}].resultado_id")


def informe_desde_json(datos, archivo=None, avisos=None):
    avisos = [] if avisos is None else avisos
    tolerar, propios = admitir(datos, ESQUEMA, VERSION, archivo)
    avisos.extend(propios)
    try:
        return desde_json(Informe, datos, tolerar_desconocidos=tolerar, avisos=avisos)
    except ErrorDeValidacion as exc:
        raise exc.en(archivo=archivo) from None


def leer_informe(ruta, avisos=None):
    datos, _ = archivos.leer_json(ruta)
    return informe_desde_json(datos, ruta, avisos)


def escribir_informe(ruta, informe):
    """Valida el informe (también las comprobaciones entre campos) y lo escribe; devuelve su SHA-256."""
    datos = a_json(informe)
    informe_desde_json(datos)
    return archivos.escribir_json(ruta, datos)
