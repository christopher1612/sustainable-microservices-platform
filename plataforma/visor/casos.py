"""Manifiesto de un caso del visor: qué documentos lo forman, de qué tipo son y con qué huella.

Un manifiesto (``plataforma/visor-caso`` 1.0.0) es un JSON escrito a mano y versionado junto a los casos,
fuera del código. Enumera los documentos del caso con su ruta, su tipo y su SHA-256. Al cargarlo se
comprueba la forma del manifiesto, que cada archivo existe, que su huella coincide y que el documento es
del tipo declarado (con el modelo de la plataforma cuando lo hay). Cualquier discrepancia es un
``ErrorDeCaso`` con un mensaje que nombra el manifiesto, el documento y el campo.

Forma::

    {
      "esquema": "plataforma/visor-caso", "version": "1.0.0",
      "id": "...", "nombre": "...", "descripcion": "...",
      "sistema": {"aplicacion": "...", "espacio_de_nombres": "..." | null, "nota": "..." | null},
      "raiz": "ruta relativa a la carpeta del manifiesto desde la que se leen las rutas",
      "principal": "id de un informe (el que abre el visor)",
      "documentos": [
        {"id": "...", "tipo": "informe" | "observacion" | "comparacion" | "sensibilidad"
                              | "registro_campana" | "catalogo",
         "ruta": "...", "sha256": "...", "etiqueta": "...", "nota": "..." (opcional),
         ... campos propios del tipo (ver CAMPOS)}
      ],
      "pares": [{"antes": "id de informe", "despues": "id de informe", "etiqueta": "..."}]
    }
"""

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ESQUEMA = "plataforma/visor-caso"
VERSION = "1.0.0"
TIPOS = ("observacion", "informe", "comparacion", "sensibilidad", "registro_campana", "catalogo")
NOMBRE_TIPO = {
    "observacion": "observación",
    "informe": "informe de diagnóstico",
    "comparacion": "comparación antes y después",
    "sensibilidad": "sensibilidad",
    "registro_campana": "registro de campaña",
    "catalogo": "catálogo",
}
# Campos opcionales de cada tipo: nombre -> (tipo Python, referencia a otro documento de este tipo o None).
CAMPOS = {
    "observacion": {"condicion": (str, None), "nivel": (str, None)},
    "informe": {"observacion": (str, "observacion"), "condicion": (str, None), "nivel": (str, None)},
    "comparacion": {"registro": (str, "registro_campana"), "antes": (str, "informe"), "despues": (str, "informe")},
    "sensibilidad": {"informe": (str, "informe")},
    "registro_campana": {"brazos": (dict, None), "metricas_bloque": (list, None), "metricas_ventana": (list, None)},
    "catalogo": {},
}
COMUNES = {"id", "tipo", "ruta", "sha256", "etiqueta", "nota"}
ROLES_VENTANA = ("potencia", "productividad", "energia_uf")
_HEX = re.compile(r"^[0-9a-f]{64}$")
_ID = re.compile(r"^[a-z0-9][a-z0-9._-]*$")


class ErrorDeCaso(Exception):
    """Un manifiesto o un documento del caso que no es lo que dice ser."""


@dataclass
class Documento:
    id: str
    tipo: str
    ruta: str
    ruta_absoluta: Path
    sha256: str
    bytes: int
    etiqueta: str
    nota: str | None
    meta: dict
    datos: object = None
    version: str | None = None
    avisos: list = field(default_factory=list)


@dataclass
class Caso:
    manifiesto: Path
    sha256_manifiesto: str
    id: str
    nombre: str
    descripcion: str | None
    sistema: dict
    principal: str | None
    documentos: list
    pares: list

    def por_id(self, id_):
        for documento in self.documentos:
            if documento.id == id_:
                return documento
        raise KeyError(id_)

    def de_tipo(self, tipo):
        return [d for d in self.documentos if d.tipo == tipo]


def sha256(ruta):
    digest = hashlib.sha256()
    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(1 << 20), b""):
            digest.update(bloque)
    return digest.hexdigest()


def _falla(manifiesto, mensaje, campo=None):
    donde = f"{manifiesto}" + (f", campo «{campo}»" if campo else "")
    raise ErrorDeCaso(f"Manifiesto inválido ({donde}): {mensaje}")


def leer_manifiesto(ruta):
    """El JSON del manifiesto con su forma comprobada (sin abrir los documentos)."""
    ruta = Path(ruta)
    if not ruta.is_file():
        raise ErrorDeCaso(f"No se puede leer el manifiesto {ruta}: no existe")
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ErrorDeCaso(f"Manifiesto inválido ({ruta}): no es JSON: {exc}") from None
    comprobar_forma(datos, ruta)
    return datos


def comprobar_forma(datos, ruta="manifiesto"):
    if not isinstance(datos, dict):
        _falla(ruta, "se espera un objeto JSON")
    if datos.get("esquema") != ESQUEMA:
        _falla(ruta, f"se espera «{ESQUEMA}», no {datos.get('esquema')!r}", "esquema")
    version = datos.get("version")
    if not isinstance(version, str) or version.split(".")[0] != VERSION.split(".")[0]:
        _falla(ruta, f"versión {version!r} no admitida: este visor lee {ESQUEMA} {VERSION.split('.')[0]}.x", "version")
    conocidas = {"esquema", "version", "id", "nombre", "descripcion", "sistema", "raiz", "principal", "documentos", "pares"}
    for clave in datos:
        if clave not in conocidas:
            _falla(ruta, f"campo desconocido «{clave}»", clave)
    for clave in ("id", "nombre", "raiz"):
        if not isinstance(datos.get(clave), str) or not datos[clave]:
            _falla(ruta, "se espera un texto no vacío", clave)
    if not _ID.match(datos["id"]):
        _falla(ruta, "solo minúsculas, cifras, punto, guion y guion bajo", "id")
    sistema = datos.get("sistema")
    if not isinstance(sistema, dict) or not isinstance(sistema.get("aplicacion"), str):
        _falla(ruta, "se espera un objeto con «aplicacion»", "sistema")
    documentos = datos.get("documentos")
    if not isinstance(documentos, list) or not documentos:
        _falla(ruta, "se espera una lista no vacía", "documentos")
    tipos = {}
    for i, doc in enumerate(documentos):
        campo = f"documentos[{i}]"
        if not isinstance(doc, dict):
            _falla(ruta, "se espera un objeto", campo)
        for clave in ("id", "tipo", "ruta", "sha256", "etiqueta"):
            if not isinstance(doc.get(clave), str) or not doc[clave]:
                _falla(ruta, "se espera un texto no vacío", f"{campo}.{clave}")
        if not _ID.match(doc["id"]):
            _falla(ruta, "solo minúsculas, cifras, punto, guion y guion bajo", f"{campo}.id")
        if doc["id"] in tipos:
            _falla(ruta, f"identificador repetido «{doc['id']}»", f"{campo}.id")
        if doc["tipo"] not in TIPOS:
            _falla(ruta, f"tipo desconocido {doc['tipo']!r}; se espera uno de {', '.join(TIPOS)}", f"{campo}.tipo")
        if not _HEX.match(doc["sha256"]):
            _falla(ruta, "se esperan 64 cifras hexadecimales en minúscula", f"{campo}.sha256")
        if Path(doc["ruta"]).is_absolute():
            _falla(ruta, "la ruta debe ser relativa a «raiz»", f"{campo}.ruta")
        tipos[doc["id"]] = doc["tipo"]
        propios = CAMPOS[doc["tipo"]]
        for clave, valor in doc.items():
            if clave in COMUNES:
                continue
            if clave not in propios:
                _falla(ruta, f"campo «{clave}» no admitido en un documento de tipo {doc['tipo']}", f"{campo}.{clave}")
            esperado, _ = propios[clave]
            if not isinstance(valor, esperado):
                _falla(ruta, f"se espera {esperado.__name__}", f"{campo}.{clave}")
        if doc["tipo"] == "registro_campana":
            _forma_registro(doc, ruta, campo)
    for i, doc in enumerate(documentos):
        for clave, (_, ref) in CAMPOS[doc["tipo"]].items():
            if ref and clave in doc:
                if doc[clave] not in tipos:
                    _falla(ruta, f"remite a «{doc[clave]}», que no está en el caso", f"documentos[{i}].{clave}")
                if tipos[doc[clave]] != ref:
                    _falla(ruta, f"«{doc[clave]}» es de tipo {tipos[doc[clave]]}, no {ref}", f"documentos[{i}].{clave}")
    principal = datos.get("principal")
    if principal is not None and tipos.get(principal) != "informe":
        _falla(ruta, f"«{principal}» no es un informe del caso", "principal")
    pares = datos.get("pares", [])
    if not isinstance(pares, list):
        _falla(ruta, "se espera una lista", "pares")
    for i, par in enumerate(pares):
        if not isinstance(par, dict) or not isinstance(par.get("etiqueta"), str):
            _falla(ruta, "se espera un objeto con «antes», «despues» y «etiqueta»", f"pares[{i}]")
        for lado in ("antes", "despues"):
            if tipos.get(par.get(lado)) != "informe":
                _falla(ruta, f"{par.get(lado)!r} no es un informe del caso", f"pares[{i}].{lado}")
    return datos


def _forma_registro(doc, ruta, campo):
    brazos = doc.get("brazos", {})
    if not all(isinstance(k, str) and isinstance(v, str) for k, v in brazos.items()):
        _falla(ruta, "se espera {brazo: rótulo}", f"{campo}.brazos")
    for i, metrica in enumerate(doc.get("metricas_bloque", [])):
        if not isinstance(metrica, dict) or not all(isinstance(metrica.get(k), str) for k in ("clave", "etiqueta", "unidad")):
            _falla(ruta, "se espera {clave, etiqueta, unidad, escala?, metrica?}", f"{campo}.metricas_bloque[{i}]")
        if not isinstance(metrica.get("metrica", ""), str):
            _falla(ruta, "se espera el id de una métrica de la comparación", f"{campo}.metricas_bloque[{i}].metrica")
        if not isinstance(metrica.get("escala", 1), (int, float)):
            _falla(ruta, "se espera un número", f"{campo}.metricas_bloque[{i}].escala")
    for i, metrica in enumerate(doc.get("metricas_ventana", [])):
        if not isinstance(metrica, dict) or not all(isinstance(metrica.get(k), str) for k in ("clave", "etiqueta", "unidad", "rol")):
            _falla(ruta, "se espera {clave, etiqueta, unidad, rol}", f"{campo}.metricas_ventana[{i}]")
        if metrica["rol"] not in ROLES_VENTANA:
            _falla(ruta, f"rol desconocido; se espera uno de {', '.join(ROLES_VENTANA)}", f"{campo}.metricas_ventana[{i}].rol")


def raiz_de(manifiesto, datos):
    return (Path(manifiesto).resolve().parent / datos["raiz"]).resolve()


def cargar(manifiesto):
    """Lee el manifiesto, verifica las huellas y valida cada documento según su tipo."""
    manifiesto = Path(manifiesto)
    datos = leer_manifiesto(manifiesto)
    raiz = raiz_de(manifiesto, datos)
    documentos = []
    for entrada in datos["documentos"]:
        ruta = raiz / entrada["ruta"]
        nombre = f"documento «{entrada['id']}» ({entrada['ruta']})"
        if not ruta.is_file():
            raise ErrorDeCaso(f"{manifiesto}: {nombre}: el archivo no existe en {ruta}")
        huella = sha256(ruta)
        if huella != entrada["sha256"]:
            raise ErrorDeCaso(
                f"{manifiesto}: {nombre}: la huella SHA-256 no coincide: el manifiesto inscribe "
                f"{entrada['sha256']} y el archivo tiene {huella}. El documento cambió después de inscribirlo; "
                f"revíselo y, si el cambio es el esperado, actualice la huella (plataforma visor --actualizar-huellas)."
            )
        documento = Documento(
            id=entrada["id"],
            tipo=entrada["tipo"],
            ruta=entrada["ruta"],
            ruta_absoluta=ruta,
            sha256=huella,
            bytes=ruta.stat().st_size,
            etiqueta=entrada["etiqueta"],
            nota=entrada.get("nota"),
            meta={k: v for k, v in entrada.items() if k not in COMUNES},
        )
        _validar(documento, manifiesto)
        documentos.append(documento)
    principal = datos.get("principal") or next((d.id for d in documentos if d.tipo == "informe"), None)
    return Caso(
        manifiesto=manifiesto,
        sha256_manifiesto=sha256(manifiesto),
        id=datos["id"],
        nombre=datos["nombre"],
        descripcion=datos.get("descripcion"),
        sistema=datos["sistema"],
        principal=principal,
        documentos=documentos,
        pares=datos.get("pares", []),
    )


def actualizar_huellas(manifiesto):
    """Reescribe las huellas del manifiesto con las de los archivos actuales; devuelve los ids cambiados."""
    manifiesto = Path(manifiesto)
    datos = leer_manifiesto(manifiesto)
    raiz = raiz_de(manifiesto, datos)
    cambiados = []
    for entrada in datos["documentos"]:
        ruta = raiz / entrada["ruta"]
        if not ruta.is_file():
            raise ErrorDeCaso(f"{manifiesto}: documento «{entrada['id']}» ({entrada['ruta']}): el archivo no existe en {ruta}")
        huella = sha256(ruta)
        if huella != entrada["sha256"]:
            entrada["sha256"] = huella
            cambiados.append(entrada["id"])
    if cambiados:
        manifiesto.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return cambiados


# ---------------------------------------------------------------- validación por tipo


def _validar(documento, manifiesto):
    nombre = f"{manifiesto}: documento «{documento.id}» ({documento.ruta})"
    try:
        datos = json.loads(documento.ruta_absoluta.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ErrorDeCaso(f"{nombre}: no es JSON: {exc}") from None
    documento.datos = datos
    from ._importar import modulo

    ErrorDeValidacion = modulo("modelo.tipos").ErrorDeValidacion
    try:
        if documento.tipo == "informe":
            modulo("modelo.informe").informe_desde_json(datos, str(documento.ruta_absoluta), documento.avisos)
        elif documento.tipo == "comparacion":
            modulo("modelo.comparacion").comparacion_desde_json(datos, str(documento.ruta_absoluta), documento.avisos)
        elif documento.tipo == "observacion":
            modulo("modelo.observacion").observacion_desde_json(datos, str(documento.ruta_absoluta), documento.avisos)
        elif documento.tipo == "catalogo":
            modulo("catalogo.cargador").cargar_catalogo_sin_cache(documento.ruta_absoluta)
        elif documento.tipo == "sensibilidad":
            _validar_sensibilidad(datos, nombre)
        elif documento.tipo == "registro_campana":
            _validar_registro(datos, nombre)
    except ErrorDeValidacion as exc:
        raise ErrorDeCaso(f"{nombre}: no es un {NOMBRE_TIPO[documento.tipo]} válido: {exc}") from None
    documento.version = datos.get("version") if isinstance(datos, dict) else None


def _validar_sensibilidad(datos, nombre):
    if not isinstance(datos, dict) or datos.get("tipo") != "plataforma/sensibilidad":
        raise ErrorDeCaso(f"{nombre}: se espera un documento con «tipo»: «plataforma/sensibilidad»")
    for clave, tipo in (("parametros", list), ("inscrito", dict), ("linea_base_k", dict), ("catalogo", dict)):
        if not isinstance(datos.get(clave), tipo):
            raise ErrorDeCaso(f"{nombre}: falta «{clave}» o no es {tipo.__name__}")
    for i, parametro in enumerate(datos["parametros"]):
        if not isinstance(parametro, dict) or not isinstance(parametro.get("valores"), list) or "id" not in parametro:
            raise ErrorDeCaso(f"{nombre}: «parametros[{i}]» debe tener «id» y «valores»")


def _validar_registro(datos, nombre):
    if not isinstance(datos, dict) or not isinstance(datos.get("steps"), dict) or not isinstance(datos.get("meta"), dict):
        raise ErrorDeCaso(f"{nombre}: se espera un registro del arnés con «meta» y «steps»")
    ventanas = [s for s in datos["steps"].values() if isinstance(s, dict) and s.get("type") == "window" and s.get("attempts")]
    if not ventanas:
        raise ErrorDeCaso(f"{nombre}: el registro no tiene ventanas")
    for paso in ventanas:
        for intento in paso["attempts"]:
            if not isinstance(intento, dict) or "valid" not in intento:
                raise ErrorDeCaso(f"{nombre}: una ventana sin «valid» en sus intentos")
