"""Marcado HTML y procedencia de cada cifra.

``Fuentes`` resuelve un valor por su documento y su ruta dentro del JSON, lo formatea y lo devuelve como un
enlace a la fila del documento en la vista de trazabilidad, con el puntero JSON (RFC 6901) y la huella en el
texto emergente. Lleva la cuenta de los punteros usados por documento y de los datos que una vista necesitaba
y el documento no trae, para que la trazabilidad los liste.
"""

import html
from fractions import Fraction

from .graficos import numero


def esc(texto):
    return html.escape("" if texto is None else str(texto), quote=True)


def puntero(*ruta):
    partes = [str(p).replace("~", "~0").replace("/", "~1") for p in ruta]
    return "/" + "/".join(partes) if partes else ""


AUSENTE = object()


def obtener(datos, *ruta):
    actual = datos
    for paso in ruta:
        if isinstance(actual, dict) and paso in actual:
            actual = actual[paso]
        elif isinstance(actual, list) and isinstance(paso, int) and -len(actual) <= paso < len(actual):
            actual = actual[paso]
        else:
            return AUSENTE
    return actual


def racional(texto):
    """Fraction de un texto racional del modelo («1/2», «3», «-1/20»), o None."""
    if isinstance(texto, bool) or texto is None:
        return None
    try:
        return Fraction(str(texto))
    except (ValueError, ZeroDivisionError):
        return None


def fmt_racional(texto):
    """«1/2 (0,500)»; un entero queda tal cual; ∞ y textos no numéricos se devuelven escapados."""
    if texto is None:
        return "—"
    valor = racional(texto)
    if valor is None:
        return str(texto).replace("inf", "∞")
    if valor.denominator == 1:
        return numero(valor.numerator, 0)
    return f"{str(texto).replace('-', '−')} ({numero(float(valor), 3)})"


def fmt(valor, decimales=None):
    """Formato por defecto de un valor del documento."""
    if valor is None:
        return "—"
    if isinstance(valor, bool):
        return "sí" if valor else "no"
    if isinstance(valor, int):
        return numero(valor, 0)
    if isinstance(valor, float):
        if decimales is None:
            magnitud = abs(valor)
            decimales = 0 if magnitud >= 1000 else 1 if magnitud >= 100 else 2 if magnitud >= 1 else 4 if magnitud >= 0.001 else 6
        return numero(valor, decimales)
    if isinstance(valor, str):
        return fmt_racional(valor) if racional(valor) is not None else valor
    if isinstance(valor, list):
        return ", ".join(fmt(v) for v in valor) if valor else "ninguno"
    return str(valor)


class Fuentes:
    def __init__(self, caso):
        self.caso = caso
        self.docs = {d.id: d for d in caso.documentos}
        self.usados = {d.id: set() for d in caso.documentos}
        self.ausentes = []  # (vista, documento, campo, qué se necesitaba)

    def datos(self, doc_id):
        return self.docs[doc_id].datos

    def get(self, doc_id, *ruta):
        """Valor en la ruta, o None si no está (sin enlace)."""
        valor = obtener(self.docs[doc_id].datos, *ruta)
        return None if valor is AUSENTE else valor

    def enlace(self, texto_html, doc_id, *ruta):
        doc = self.docs[doc_id]
        ptr = puntero(*ruta)
        self.usados[doc_id].add(ptr)
        return f'<a class="c" href="#doc-{esc(doc_id)}" title="{esc(ptr)}">{texto_html}</a>'

    def opcional(self, doc_id, *ruta, f=None):
        """Como ``v``, pero un campo que el modelo permite omitir (un margen desconocido) se escribe «—»."""
        valor = obtener(self.docs[doc_id].datos, *ruta)
        if valor is AUSENTE or valor is None:
            return '<span class="tenue">—</span>'
        return self.enlace(esc((f or fmt)(valor)), doc_id, *ruta)

    def v(self, doc_id, *ruta, f=None, vista=None, necesidad=None):
        """El valor de la ruta formateado y enlazado; si falta, «ausente» y se anota."""
        valor = obtener(self.docs[doc_id].datos, *ruta)
        if valor is AUSENTE:
            self.falta(vista or "—", doc_id, puntero(*ruta), necesidad or "campo")
            return '<span class="ausente">ausente</span>'
        texto = (f or fmt)(valor)
        return self.enlace(esc(texto), doc_id, *ruta)

    def falta(self, vista, doc_id, campo, necesidad):
        entrada = (vista, doc_id, campo, necesidad)
        if entrada not in self.ausentes:
            self.ausentes.append(entrada)
        return '<span class="ausente">ausente</span>'


# ---------------------------------------------------------------- piezas


def tabla(cabecera, filas, clase=None, leyenda=None, numericas=()):
    """Tabla HTML; las celdas ya vienen como HTML. ``numericas``: índices alineados a la derecha."""
    atributo = f' class="{clase}"' if clase else ""
    partes = [f'<div class="tabla"><table{atributo}>']
    if leyenda:
        partes.append(f"<caption>{leyenda}</caption>")

    def celda(etiqueta, i, contenido):
        alineada = ' class="n"' if i in numericas else ""
        extra = ' scope="col"' if etiqueta == "th" else ""
        return f"<{etiqueta}{extra}{alineada}>{contenido}</{etiqueta}>"

    partes.append("<thead><tr>" + "".join(celda("th", i, c) for i, c in enumerate(cabecera)) + "</tr></thead>")
    partes.append("<tbody>")
    for fila in filas:
        partes.append("<tr>" + "".join(celda("td", i, c) for i, c in enumerate(fila)) + "</tr>")
    partes.append("</tbody></table></div>")
    return "".join(partes)


def figura(lienzo, pie, tabla_html=None, fuente_html=None):
    """Una figura del visor: el SVG, el pie (el «entonces qué») y la tabla equivalente plegada."""
    partes = ['<figure class="fig">', lienzo.svg(), f"<figcaption>{pie}"]
    if fuente_html:
        partes.append(f' <span class="fuente">Fuente: {fuente_html}.</span>')
    partes.append("</figcaption>")
    if tabla_html:
        partes.append(f"<details><summary>Datos de la figura</summary>{tabla_html}</details>")
    partes.append("</figure>")
    return "".join(partes)


def estado(texto, tipo=None):
    clase = {
        "emitida": "e-si", "cumplida": "e-si", "verificada": "e-si", "corroborado": "e-si", "optimizacion_neta": "e-si",
        "bloqueada": "e-aviso", "abstenida": "e-aviso", "no_evaluable": "e-aviso", "no_atribuible": "e-aviso",
        "no_evaluada": "e-aviso", "sin_datos": "e-aviso", "descriptivo": "e-aviso", "no_verificada": "e-no",
        "contrario": "e-no", "incumplida": "e-no", "activa": "e-no", "desplazamiento_hacia_el_proveedor": "e-no",
        "desplazamiento_hacia_terceros": "e-no", "desplazamiento_entre_servicios": "e-no", "empeoramiento_neto": "e-no",
    }.get(tipo or texto, "e-neutro")
    return f'<span class="estado {clase}">{esc(str(texto).replace("_", " "))}</span>'


def lista(elementos, vacia="ninguno"):
    elementos = list(elementos)
    if not elementos:
        return f'<span class="tenue">{esc(vacia)}</span>'
    return "<ul>" + "".join(f"<li>{e}</li>" for e in elementos) + "</ul>"
