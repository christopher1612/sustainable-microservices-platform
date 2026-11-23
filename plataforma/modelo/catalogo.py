"""Documento ``plataforma/catalogo`` 1.1.0: reglas, guardas, parámetros y líneas base como datos.

Versión 1.1.0 (MENOR): el control del anfitrión, guarda de ``comparar`` definida en 02 §2.8 (enmienda
E13), entra en la lista de guardas con el identificador ``anfitrion`` que ya usa el documento de
comparación. No aplica a ninguna regla y no cambia ningún valor inscrito.

La especificación 05 solo nombra el esquema; su contenido sale de 02 (estructura común de una
regla, guardas, parámetros inscritos, enmiendas) y de 01 §1.4.7 (línea base k/n y regla
ingenua). Un predicado es un árbol de datos sobre el vocabulario cerrado de magnitudes
(``modelo.magnitudes``): términos ``magnitud comparador umbral`` combinados con «todos»
(conjunción de Kleene), «alguno» (disyunción) y «existe_operacion» (R1: existe una operación
que lo cumple). No hay expresiones en texto que interpretar.

Las comprobaciones que dependen de todo el catálogo (G1a, delimitación, referencias, huella)
las hace el cargador, ``plataforma/catalogo``.
"""

from typing import Literal

from .magnitudes import IDENTIFICADORES
from .tipos import Nombre, Racional, ReglaId, Semver, campo, registro

ESQUEMA = "plataforma/catalogo"
VERSION = "1.1.0"

MagnitudId = Literal[IDENTIFICADORES]
Comparador = Literal[">=", "<=", "="]
CampoAlcance = Literal["operacion", "u", "v", "punto_de_acceso", "direccion"]
GuardaId = Literal["G1a", "G1b", "G3", "G4", "anfitrion", "G5"]


@registro
class RefParametro:
    parametro: Nombre


@registro
class Constante:
    constante: Racional


@registro
class RefDeclaracion:
    """Un valor que aporta una declaración de la observación (τ de G5, 05 §5.3)."""

    declaracion: Nombre


@registro
class RefAlcance:
    """Un argumento que toma el valor de un campo del alcance del candidato (la dirección de R4)."""

    alcance: CampoAlcance


Umbral = RefParametro | Constante
Argumento = RefParametro | Constante | RefDeclaracion | RefAlcance


@registro
class Termino:
    magnitud: MagnitudId
    argumentos: dict[str, Argumento] | None = campo(opcional=True)
    comparador: Comparador
    umbral: Umbral
    variante: Nombre | None = campo(opcional=True)


@registro
class Todos:
    todos: list["Nodo"]
    variante: Nombre | None = campo(opcional=True)


@registro
class Alguno:
    alguno: list["Nodo"]


@registro
class ExisteOperacion:
    existe_operacion: "Nodo"


Nodo = Termino | Todos | Alguno | ExisteOperacion


@registro
class Variante:
    id: Nombre
    descripcion: Nombre


@registro
class Transformacion:
    descripcion: Nombre
    variantes: list[Variante]
    no_es: str | None = campo(opcional=True)
    condicion_de_realizacion: str | None = campo(opcional=True)


@registro
class AlcanceRegla:
    unidad: Literal["arista", "operacion_arista", "punto_de_acceso", "punto_de_acceso_direccion"]
    campos: list[CampoAlcance]
    descripcion: Nombre
    candidato: Nombre


@registro
class Requisito:
    """Dato o declaración sin el que la magnitud no se calcula: si falta, «abstenida» con este id."""

    id: Nombre
    descripcion: Nombre
    terminos: list[Termino] | None = campo(opcional=True)
    parametros: list[Nombre] | None = campo(opcional=True, descripcion="Parámetros que nombra sin un término")
    declaracion: Nombre | None = campo(opcional=True)
    efecto: Literal["abstencion", "no_evaluable"] | None = campo(opcional=True)


@registro
class Calificador:
    id: Nombre
    descripcion: Nombre


@registro
class PostcondicionRegla:
    descripcion: Nombre
    magnitudes: list[MagnitudId]
    parametros: list[Nombre]
    declarados: list[Nombre] = campo(descripcion="Valores que declara la intervención (m_desp)")


@registro
class Relacion:
    con: ReglaId
    tipo: Literal["alternativa", "complementaria", "interaccion", "exclusion", "precedencia", "independiente"]
    criterio: Nombre


@registro
class Ancla:
    cita: Nombre
    afirmacion: Nombre
    procedencia: Nombre
    verificada: bool


@registro
class PatronGSF:
    patron: str | None
    correspondencia: Literal["directa", "indirecta", "analoga", "ausente"]


@registro
class Evidencia:
    nivel: Literal["efecto_propio_medido", "verificacion_estructural", "ninguna"]
    resumen: Nombre
    registros: list[Nombre]
    campanas_previstas: list[Nombre]


@registro
class Regla:
    id: ReglaId
    nombre: Nombre
    clase: Literal["granularidad", "comunicacion", "datos", "cambio_de_estilo"]
    transformacion: Transformacion
    predicado: Nodo
    compromisos: list[Nombre]
    alcance_metrologico: Nombre
    alcance: AlcanceRegla
    requisitos: list[Requisito]
    guardas: list[GuardaId]
    calificadores: list[Calificador]
    postcondicion: PostcondicionRegla
    relaciones: list[Relacion]
    anclas: list[Ancla]
    gsf: PatronGSF
    evidencia: Evidencia


@registro
class Guarda:
    id: GuardaId
    nombre: Nombre
    ambito: Literal["catalogo", "informe", "comparar"]
    aplica_a: list[ReglaId]
    origenes: list[Literal["construccion", "evidenciada", "declarada"]]
    condicion: Nodo | None
    requisito_si_falta: Nombre | None
    no_aplicable: str | None
    descripcion: Nombre


@registro
class Rejilla:
    desde: Racional
    hasta: Racional
    paso: Racional


@registro
class Parametro:
    id: Nombre
    simbolo: Nombre = campo(descripcion="Símbolo en LaTeX")
    valor: Racional | list[Racional]
    unidad: str | None
    reglas: list[Nombre]
    principio: Nombre
    sensibilidad: list[Racional] | Rejilla | None
    nota_sensibilidad: str | None = campo(opcional=True)


@registro
class ParametroPresentacion:
    id: Nombre
    descripcion: Nombre
    valor: Racional
    unidad: str | None


@registro
class Enmienda:
    id: Nombre
    fecha: Nombre
    que_cambia: Nombre
    cuando_y_por_que: Nombre
    efecto: Nombre


@registro
class LineaBase:
    id: Literal["k_n", "ingenua", "r3_por_arista"]
    nombre: Nombre
    descripcion: Nombre
    predicado: Nodo | None
    parametros: list[Nombre]
    nunca_se_abstiene: bool
    seccion: Nombre


@registro
class FichaHeredada:
    cambio: Nombre
    tradeoff: Nombre
    limite: Nombre
    condicion: str | None


@registro
class ValidacionHeredada:
    estado: Nombre
    evidencia: Nombre


@registro
class MotorHeredado:
    """Textos y estado de validación con que el motor actual (línea base) redacta su salida.

    Son los de las reglas R1 a R4 en su forma anterior (predicados k/n y q por arista); se
    conservan tal cual porque respaldan registros y cifras publicados.
    """

    descripcion: Nombre
    lineas_base: list[Literal["k_n", "ingenua", "r3_por_arista"]]
    fichas: dict[str, FichaHeredada]
    estado_de_validacion: dict[str, ValidacionHeredada]


@registro
class Delimitacion:
    """Sustituye a G2 (02 §2.8): ninguna regla de clase «cambio_de_estilo»."""

    clase_excluida: Literal["cambio_de_estilo"]
    excluidas: list[Nombre]
    candidatas_sin_evidencia: list[Nombre]
    descripcion: Nombre


@registro
class Preferencia:
    grupos: list[list[ReglaId]]
    descripcion: Nombre


@registro
class Inscripcion:
    commit: Nombre
    documento: Nombre
    fecha: Nombre


@registro
class Especificacion:
    version: Nombre
    documentos: list[Nombre]


@registro
class DocumentoCatalogo:
    esquema: Literal["plataforma/catalogo"]
    version: Semver
    especificacion: Especificacion
    inscripcion: Inscripcion
    parametros: list[Parametro]
    parametros_presentacion: list[ParametroPresentacion]
    requisitos_comunes: list[Requisito]
    guardas: list[Guarda]
    reglas: list[Regla]
    preferencia: Preferencia
    delimitacion: Delimitacion
    lineas_base: list[LineaBase]
    motor_heredado: MotorHeredado
    enmiendas: list[Enmienda]
