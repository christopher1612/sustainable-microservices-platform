"""Comparación ``plataforma/comparacion`` 1.1.0: antes y después de una intervención.

La especificación 05 solo nombra el esquema y el contrato de salida (05 §5.5: unas observaciones no
comparables son una entrada rechazada con su categoría). La versión 1.0.0 fijó lo que ya estaba
definido: las entradas con sus huellas, si son comparables y por qué no, la comprobación de cada
postcondición estructural (02 §2.0) y el resumen de las guardas de ``comparar`` (G3 y G4, 02 §2.8).

Versión 1.1.0 (MENOR, campos opcionales; un documento 1.0.0 sigue siendo válido y significa lo mismo):

- ``entradas.registro``: el registro de campaña con bloques pareados del que sale el efecto, con sus
  brazos y las ventanas usadas de cada uno; ``entradas.parametros``, ``entradas.tratadas`` y
  ``entradas.intervencion`` (multiplicidad esperada, efectos laterales y declaraciones de control);
- ``Lado.intervalos``: inicio y fin de cada ventana. Dos observaciones distintas pueden usar el mismo
  identificador de ventana («meseta»); con los intervalos de los dos lados se comprueba que son ventanas
  distintas y que no se solapan;
- ``postcondiciones[].terminos``: cada término de la postcondición con su valor, umbral y margen;
- ``lazo``: el rediagnóstico de la observación posterior (qué deja de emitirse, qué sigue, qué aparece);
- ``controles``: G3, G4 y el control del anfitrión, aspecto por aspecto, con su origen y lo que bloquean;
- ``efecto``: métricas por unidad funcional con su clase metrológica y su rol (04 §4.3), balance por
  servicio del espacio de nombres y carbono operacional;
- ``veredictos``: por recomendación tratada, transformación verificada o no y veredicto de efecto.
"""

from typing import Literal

from . import archivos
from .informe import ParametroEfectivo, Plataforma, VersionHuella
from .tipos import (
    ErrorDeValidacion,
    Json,
    Nombre,
    NoNegativo,
    ReglaId,
    Semver,
    Sha256,
    a_json,
    campo,
    desde_json,
    registro,
)
from .version import admitir

ESQUEMA = "plataforma/comparacion"
VERSION = "1.1.0"

Estado = Literal["emitida", "no_emitida", "abstenida", "bloqueada"]
VEREDICTOS_EFECTO = ("corroborado", "no_detectado", "contrario", "no_atribuible", "descriptivo", "sin_datos")


def _campo(ruta, nombre):
    return f"{ruta}.{nombre}" if ruta else nombre


@registro
class IntervaloVentana:
    """Una ventana de una observación con sus bordes (1.1.0)."""

    id: Nombre
    inicio_us: NoNegativo
    fin_us: NoNegativo

    def validar(self, ruta):
        if self.fin_us <= self.inicio_us:
            raise ErrorDeValidacion("fin_us debe ser mayor que inicio_us", _campo(ruta, "fin_us"))


@registro
class Lado:
    observacion_sha256: Sha256
    informe_sha256: Sha256 | None
    ventanas: list[Nombre]
    intervalos: list[IntervaloVentana] | None = campo(opcional=True, descripcion="Desde 1.1.0")


@registro
class RegistroCampana:
    """Registro de campaña con bloques pareados del que sale el efecto (1.1.0)."""

    archivo: Nombre
    sha256: Sha256
    brazo_antes: Nombre
    brazo_despues: Nombre
    ventanas_antes: list[Nombre]
    ventanas_despues: list[Nombre]

    def validar(self, ruta):
        if self.brazo_antes == self.brazo_despues:
            raise ErrorDeValidacion("los dos brazos deben ser distintos", _campo(ruta, "brazo_despues"))
        repetidas = sorted(set(self.ventanas_antes) & set(self.ventanas_despues))
        if repetidas:
            raise ErrorDeValidacion(f"ventanas en los dos brazos: {repetidas}", _campo(ruta, "ventanas_despues"))


@registro
class EntradasComparacion:
    antes: Lado
    despues: Lado
    catalogo: VersionHuella
    plataforma: Plataforma
    registro: RegistroCampana | None = campo(opcional=True, descripcion="Desde 1.1.0")
    parametros: dict[str, ParametroEfectivo] | None = campo(opcional=True, descripcion="Desde 1.1.0")
    tratadas: list[Nombre] | None = campo(opcional=True, descripcion="Desde 1.1.0")
    intervencion: dict[str, Json] | None = campo(opcional=True, descripcion="Desde 1.1.0")


@registro
class Comparable:
    valor: bool
    motivos: list[Nombre]

    def validar(self, ruta):
        if not self.valor and not self.motivos:
            raise ErrorDeValidacion("unas observaciones no comparables dicen por qué", _campo(ruta, "motivos"))


@registro
class TerminoPostcondicion:
    """Un término de la postcondición evaluado en la observación posterior (1.1.0)."""

    nombre: Nombre
    comparador: Literal[">=", "<=", "="]
    valor: str | None = campo(descripcion="null si no es evaluable en la observación posterior")
    umbral: str | None
    margen: str | None
    cumple: bool | None
    detalle: str | None = campo(opcional=True)

    def validar(self, ruta):
        if self.cumple is not None and self.valor is None:
            raise ErrorDeValidacion("un término decidido lleva su valor", _campo(ruta, "valor"))


@registro
class PostcondicionComprobada:
    resultado_id: Nombre
    regla: ReglaId
    descripcion: Nombre
    cumplida: bool | None
    detalle: list[str]
    terminos: list[TerminoPostcondicion] | None = campo(opcional=True, descripcion="Desde 1.1.0")

    def validar(self, ruta):
        if self.terminos is None:
            return
        verdades = [t.cumple for t in self.terminos]
        esperada = False if False in verdades else (None if None in verdades or not verdades else True)
        if self.cumplida != esperada:
            raise ErrorDeValidacion("no concuerda con sus términos (falso decide; si no, desconocido)", _campo(ruta, "cumplida"))


@registro
class GuardaComparacion:
    id: Literal["G3", "G4"]
    estado: Literal["activa", "inactiva", "no_evaluada"]
    evidencia: list[str]


@registro
class Control:
    """Un aspecto de G3, G4 o del control del anfitrión, comparado entre antes y después (1.1.0)."""

    id: Literal["G3", "G4", "anfitrion"]
    aspecto: Nombre
    estado: Literal["activa", "inactiva", "no_evaluada"]
    origen: Literal["evidenciada", "declarada", "ambas"] | None
    antes: Json
    despues: Json
    bloquea: list[Literal["efecto", "carbono"]]
    evidencia: list[str]

    def validar(self, ruta):
        if self.estado == "inactiva" and self.origen is None:
            raise ErrorDeValidacion("un control inactivo dice si lo evidencia la medida o una declaración", _campo(ruta, "origen"))


@registro
class Transicion:
    id: Nombre
    antes: Estado | None
    despues: Estado | None


@registro
class Lazo:
    """Rediagnóstico de la observación posterior (1.1.0)."""

    informe_despues_sha256: Sha256
    deja_de_emitirse: list[Nombre]
    sigue: list[Nombre]
    aparece: list[Nombre]
    transiciones: list[Transicion]


@registro
class MetricaEfecto:
    """Una métrica por unidad funcional, antes y después, en un nivel de carga (1.1.0)."""

    id: Nombre
    descripcion: str
    clase: Literal["medida", "estimada", "modelada"]
    rol: Literal["efecto", "compromiso", "contexto", "validez"]
    nivel: str | None
    unidad: str
    n: NoNegativo = campo(descripcion="Bloques pareados completos, o ventanas por lado si no hay bloques")
    antes: float | None
    despues: float | None
    diferencia: float | None
    relativo: float | None
    ic95_relativo: list[float] | None
    p: float | None
    p_holm: float | None
    sentido: Literal["baja", "sube", "sin_cambio_detectado", "descriptivo", "sin_datos"]
    equivalencia: Literal["equivalente", "no_equivalente", "no_evaluable"] | None = campo(opcional=True)
    detalle: dict[str, Json] | None = campo(opcional=True)


@registro
class BalanceEfecto:
    """Balance por servicio de todo el espacio de nombres, por nivel (04 §4.5; 1.1.0)."""

    nivel: str | None
    tolerancia: float
    afectados: list[Nombre]
    servicios: dict[str, float | None]
    afectados_relativo: float | None
    terceros_relativo: float | None
    namespace_relativo: float | None
    clasificacion: Literal["optimizacion_neta", "desplazamiento", "empeoramiento_neto", "sin_efecto", "indeterminado"]
    detalle: str | None


@registro
class Efecto:
    fuente: Literal["observaciones", "registro", "ninguna"]
    estimador: Literal["diferencia", "razon_logaritmica", "descriptivo"] | None
    marcas: list[Nombre]
    metrica_principal: Nombre
    metricas: list[MetricaEfecto]
    balance: list[BalanceEfecto]
    carbono: dict[str, Json] | None
    motivos: list[str]

    def validar(self, ruta):
        if self.fuente == "observaciones" and "sin_replicas" not in self.marcas:
            raise ErrorDeValidacion("con una sola pareja de observaciones el efecto lleva la marca sin_replicas", _campo(ruta, "marcas"))


@registro
class Veredicto:
    resultado_id: Nombre
    regla: ReglaId
    transformacion: Literal["verificada", "no_verificada", "no_evaluable"]
    efecto: Literal["corroborado", "no_detectado", "contrario", "no_atribuible", "descriptivo", "sin_datos"]
    impedido_por: list[Nombre]
    balance: list[str]
    explicacion: list[str]

    def validar(self, ruta):
        if (self.efecto == "no_atribuible") != bool(self.impedido_por):
            raise ErrorDeValidacion("no_atribuible y solo él nombra lo que impide atribuir el efecto", _campo(ruta, "impedido_por"))


@registro
class Comparacion:
    esquema: Literal["plataforma/comparacion"]
    version: Semver
    entradas: EntradasComparacion
    comparable: Comparable
    postcondiciones: list[PostcondicionComprobada]
    guardas: list[GuardaComparacion]
    advertencias: list[str]
    lazo: Lazo | None = campo(opcional=True, descripcion="Desde 1.1.0")
    controles: list[Control] | None = campo(opcional=True, descripcion="Desde 1.1.0")
    efecto: Efecto | None = campo(opcional=True, descripcion="Desde 1.1.0")
    veredictos: list[Veredicto] | None = campo(opcional=True, descripcion="Desde 1.1.0")

    def validar(self, ruta):
        if not self.comparable.valor:
            if self.postcondiciones:
                raise ErrorDeValidacion(
                    "unas observaciones no comparables no comprueban postcondiciones", _campo(ruta, "postcondiciones")
                )
            for nombre in ("lazo", "efecto", "veredictos"):
                if getattr(self, nombre) is not None:
                    raise ErrorDeValidacion(f"unas observaciones no comparables no llevan {nombre}", _campo(ruta, nombre))
            # Un rechazo puede deberse justamente a ventanas solapadas: se documenta, no se valida.
            return
        self._ventanas(ruta)
        if self.veredictos:
            fuente = self.efecto.fuente if self.efecto is not None else "ninguna"
            for i, veredicto in enumerate(self.veredictos):
                if veredicto.efecto in ("corroborado", "contrario", "no_detectado") and fuente != "registro":
                    raise ErrorDeValidacion(
                        "sin bloques pareados no hay veredicto de efecto: con una sola pareja es descriptivo",
                        _campo(ruta, f"veredictos[{i}].efecto"),
                    )

    def _ventanas(self, ruta):
        antes, despues = self.entradas.antes, self.entradas.despues
        repetidas = sorted(set(antes.ventanas) & set(despues.ventanas))
        if antes.intervalos is not None and despues.intervalos is not None:
            bordes_a = {i.id: (i.inicio_us, i.fin_us) for i in antes.intervalos}
            bordes_d = {i.id: (i.inicio_us, i.fin_us) for i in despues.intervalos}
            for a_id, (a0, a1) in sorted(bordes_a.items()):
                for d_id, (d0, d1) in sorted(bordes_d.items()):
                    if a0 < d1 and d0 < a1:
                        raise ErrorDeValidacion(
                            f"la ventana {a_id!r} de antes se solapa con la ventana {d_id!r} de después",
                            _campo(ruta, "entradas.despues.intervalos"),
                        )
            # Mismo identificador en dos observaciones distintas, con intervalos disjuntos: son ventanas distintas.
            repetidas = [v for v in repetidas if v not in bordes_a or v not in bordes_d]
        if repetidas:
            raise ErrorDeValidacion(f"ventanas en los dos lados: {repetidas}", _campo(ruta, "entradas.despues.ventanas"))


def comparacion_desde_json(datos, archivo=None, avisos=None):
    avisos = [] if avisos is None else avisos
    tolerar, propios = admitir(datos, ESQUEMA, VERSION, archivo)
    avisos.extend(propios)
    try:
        return desde_json(Comparacion, datos, tolerar_desconocidos=tolerar, avisos=avisos)
    except ErrorDeValidacion as exc:
        raise exc.en(archivo=archivo) from None


def leer_comparacion(ruta, avisos=None):
    datos, _ = archivos.leer_json(ruta)
    return comparacion_desde_json(datos, ruta, avisos)


def escribir_comparacion(ruta, comparacion):
    """Valida la comparación y la escribe; devuelve su SHA-256."""
    datos = a_json(comparacion)
    comparacion_desde_json(datos)
    return archivos.escribir_json(ruta, datos)
