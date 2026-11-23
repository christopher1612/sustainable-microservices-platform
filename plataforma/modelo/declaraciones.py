"""Archivo de declaraciones de un sistema ``plataforma/declaraciones`` 1.2.0.

Lo que la telemetría no dice y la observación necesita (01 §1.1, 05 §5.2–§5.3), versionado junto al plan
de campaña: la clasificación de servicios, las plantillas de ruta, las rutas de salud y los métodos de
lectura, la unidad funcional, la política de muestreo, la unidad y la compresión de los tamaños por
servicio emisor, los nombres con que la telemetría llama a los servicios y las declaraciones del
protocolo con la forma de 05 §5.3. Toda declaración lleva su origen y su evidencia; lo que no consta
queda ausente y el motor se abstiene con el requisito que falta. La recolección lo lee
(``recoleccion/declaraciones.py``) y su esquema JSON se publica en ``modelo/esquemas/``.

Versión 1.1.0 (MENOR): ``huellas_respuesta``, la forma de la huella de respuesta que vale para un
proveedor (y, si se nombra, solo para uno de sus puntos de acceso). Con ``forma: canonica`` la
recolección toma como huella el hash de la forma canónica del cuerpo (``http.response.hash.canonico``:
claves ordenadas y listas de valores simples ordenadas) en lugar del hash de los bytes; un span cliente
hacia ese punto de acceso que no la trae queda sin huella (y R5 se abstiene), nunca con la de los bytes.

Versión 1.2.0 (MENOR): ``declaraciones`` admite ``carbono_incorporado`` (observación 1.3.0, enmienda E15).
"""

from typing import Literal

from .observacion import ClasificacionServicios, Declaraciones, Muestreo, OperacionUF, Origen, PuntosDeAcceso
from .tipos import Nombre, Positivo, campo, registro

ESQUEMA = "plataforma/declaraciones"
VERSION = "1.2.0"


@registro
class UnidadFuncionalDeclarada:
    nombre: str | None
    operacion: OperacionUF
    criterio_exito: int | None


@registro
class TrazadoDeclarado:
    muestreo: Muestreo | None
    origen_muestreo: Origen | None = campo(opcional=True)
    evidencia_muestreo: list[str] | None = campo(opcional=True)
    resolucion_us: dict[str, Positivo]


@registro
class TamanosDeclarados:
    """Unidad y compresión de los tamaños que emiten estos servicios (05 §5.2, ``tamanos``)."""

    servicios: list[Nombre]
    unidad: Literal["carga_util", "cable"]
    comprimido: bool
    origen: Origen
    evidencia: list[str]


@registro
class HuellaDeclarada:
    """Forma de la huella de respuesta de un proveedor o de uno de sus puntos de acceso (1.1.0)."""

    proveedor: Nombre
    punto_de_acceso: str | None = campo(descripcion="«MÉTODO plantilla» o método gRPC; null: todos los del proveedor")
    forma: Literal["bytes", "canonica"]
    origen: Origen
    evidencia: list[str]


@registro
class DeclaracionesSistema:
    esquema: Literal["plataforma/declaraciones"]
    version: str
    sistema: Nombre
    descripcion: str | None = campo(opcional=True)
    clasificacion_servicios: ClasificacionServicios
    evidencia_clasificacion: list[str] | None = campo(opcional=True)
    alias_servicios: dict[str, Nombre] | None = campo(opcional=True, descripcion="Nombre en la telemetría -> servicio")
    servicios_rpc: dict[str, Nombre] | None = campo(opcional=True, descripcion="Servicio gRPC calificado -> servicio")
    puntos_de_acceso: PuntosDeAcceso
    evidencia_puntos_de_acceso: list[str] | None = campo(opcional=True)
    unidad_funcional: UnidadFuncionalDeclarada
    trazado: TrazadoDeclarado
    tamanos: list[TamanosDeclarados] | None = campo(opcional=True)
    huellas_respuesta: list[HuellaDeclarada] | None = campo(opcional=True, descripcion="Desde 1.1.0")
    declaraciones: Declaraciones | None = campo(opcional=True)
    pendientes: list[str] | None = campo(opcional=True, descripcion="Lo que no consta y queda ausente a propósito")
