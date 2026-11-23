"""Genera el HTML autocontenido de un caso y, si se pide, las figuras como SVG (y PDF) para el manuscrito.

    python3 -m plataforma visor MANIFIESTO --salida visor.html [--figuras DIR] [--actualizar-huellas]

El HTML lleva el CSS, el SVG y un mínimo de JavaScript en línea, sin bibliotecas ni recursos externos; se
abre como archivo local y es legible sin JavaScript. Es determinista: los mismos documentos y el mismo
manifiesto dan los mismos bytes (no lleva fecha de generación; la procedencia es la de los documentos).
"""

import re
from pathlib import Path

from . import figuras as fig
from . import graficos as g
from . import vistas
from .casos import cargar
from .marcado import Fuentes, esc

VERSION = "1.0.0"
PLANTILLAS = Path(__file__).resolve().parent / "plantillas"

PESTANAS = (
    ("resumen", "Resumen", vistas.resumen),
    ("grafo", "Grafo", vistas.grafo),
    ("reglas", "Reglas", vistas.reglas),
    ("por-que-no", "Por qué no", vistas.por_que_no),
    ("prioridad", "Prioridad", vistas.prioridad),
    ("antes-despues", "Antes y después", vistas.antes_despues),
    ("campanas", "Campañas", vistas.campanas),
    ("sensibilidad", "Sensibilidad", vistas.sensibilidad),
)


def _css():
    base = (PLANTILLAS / "visor.css").read_text(encoding="utf-8")
    claro = g.css_svg(g.PALETA_CLARA, "svg.figura ")
    oscuro = g.css_svg(g.PALETA_OSCURA, "svg.figura ")
    return base + claro + "@media (prefers-color-scheme:dark){" + oscuro + "}"


def _minimo(texto):
    """Quita los comentarios de línea y las líneas en blanco del JavaScript propio."""
    lineas = [l.rstrip() for l in texto.splitlines()]
    return "\n".join(l for l in lineas if l.strip() and not l.strip().startswith("//"))


def html(caso):
    F = Fuentes(caso)
    secciones = []
    for ancla, titulo, funcion in PESTANAS:
        secciones.append(f'<section class="vista" id="{ancla}"><h2>{esc(titulo)}</h2>{funcion(caso, F)}</section>')
    # Trazabilidad al final: necesita los campos usados por todas las demás vistas.
    secciones.append(f'<section class="vista" id="trazabilidad"><h2>Trazabilidad</h2>{vistas.trazabilidad(caso, F, VERSION)}'
                     f"<h3>Datos que una vista necesitaba y ningún documento trae</h3>{vistas.ausentes(F)}</section>")
    informes = caso.de_tipo("informe")
    selector = ""
    if len(informes) > 1:
        opciones = "".join(
            f'<option value="{esc(d.id)}"{" selected" if d.id == caso.principal else ""}>{esc(d.etiqueta)}</option>' for d in informes
        )
        selector = f'<label for="diagnostico">Diagnóstico <select id="diagnostico">{opciones}</select></label>'
    nav = "".join(f'<a href="#{a}">{esc(t)}</a>' for a, t, _ in PESTANAS) + '<a href="#trazabilidad">Trazabilidad</a>'
    cabecera = (
        f'<header class="pagina"><h1>{esc(caso.nombre)}</h1>'
        f"<p>{esc(caso.sistema.get('aplicacion'))} · {len(caso.documentos)} documentos verificados por SHA-256 · visor {VERSION}</p></header>"
    )
    js = _minimo((PLANTILLAS / "visor.js").read_text(encoding="utf-8"))
    pagina = (
        "<!DOCTYPE html>\n"
        '<html lang="es">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{esc(caso.nombre)} · visor de la plataforma</title>\n"
        f"<style>{_css()}</style>\n</head>\n<body>\n"
        f'{cabecera}\n<nav class="pestanas" aria-label="Vistas">{nav}{selector}</nav>\n<main>\n'
        + "\n".join(secciones)
        + f"\n</main>\n<script>\n{js}\n</script>\n</body>\n</html>\n"
    )
    return pagina, F


def generar(manifiesto, salida):
    caso = cargar(manifiesto)
    pagina, F = html(caso)
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_bytes(pagina.encode("utf-8"))
    return caso, len(pagina.encode("utf-8")), F


def _nombre(texto):
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")


def figuras(manifiesto, carpeta, pdf=True):
    """Escribe cada figura del caso como SVG independiente (y PDF con ``rsvg-convert``) con su pie en un .txt."""
    caso = cargar(manifiesto)
    carpeta = Path(carpeta)
    escritas = []

    def poner(nombre, lienzo):
        base = carpeta / f"{caso.id}-{_nombre(nombre)}"
        escritas.extend(g.escribir_svg(lienzo, base.with_suffix(".svg"), pdf=pdf))
        base.with_suffix(".txt").write_text(lienzo.titulo + ".\n", encoding="utf-8")
        escritas.append(base.with_suffix(".txt"))

    for doc in caso.de_tipo("informe"):
        if doc.datos.get("aristas"):
            poner(f"grafo-{doc.id}", fig.grafo_diagnostico(doc.datos, doc.etiqueta))
            poner(f"k-estrella-{doc.id}", fig.k_estrella(doc.datos, doc.etiqueta)[0])
        if (doc.datos.get("prioridad") or {}).get("estado") == "calculada":
            poner(f"prioridad-{doc.id}", fig.prioridad(doc.datos, doc.etiqueta))
            if doc.datos.get("hotspots"):
                poner(f"hotspots-{doc.id}", fig.hotspots(doc.datos, doc.etiqueta))
    for par in caso.pares:
        a, b = caso.por_id(par["antes"]), caso.por_id(par["despues"])
        poner(f"aristas-{par['antes']}-{par['despues']}", fig.aristas_antes_despues(a.datos, b.datos, a.etiqueta, b.etiqueta, par["etiqueta"]))
    for doc in caso.de_tipo("comparacion"):
        efecto = doc.datos.get("efecto") or {}
        for nivel in sorted({str(m["nivel"]) for m in efecto.get("metricas") or []}, key=float):
            poner(f"efectos-{doc.id}-{nivel}", fig.efectos(doc.datos, nivel, doc.etiqueta))
        for k, _ in enumerate(efecto.get("balance") or []):
            poner(f"balance-{doc.id}-{k}", fig.balance(doc.datos, k, doc.etiqueta))
    from .adaptadores import campana
    for reg in caso.de_tipo("registro_campana"):
        comp = next((c for c in caso.de_tipo("comparacion") if c.meta.get("registro") == reg.id), None)
        e = (comp.datos.get("entradas") or {}).get("registro") if comp else None
        datos = campana(reg, e.get("brazo_antes") if e else None, e.get("brazo_despues") if e else None)
        rotulos = reg.meta.get("brazos") or {}
        rot = (rotulos.get(datos["antes"], datos["antes"]), rotulos.get(datos["despues"], datos["despues"]))
        for metrica in reg.meta.get("metricas_bloque") or []:
            if datos["bloques"].get(metrica["clave"]):
                poner(f"bloques-{reg.id}-{metrica['clave']}", fig.bloques(datos, metrica, rot, vistas._hl_de(comp.datos, metrica) if comp else None))
        for nivel in sorted(datos["validez"]):
            poner(f"validez-{reg.id}-{nivel}", fig.validez(datos, nivel, rotulos))
        for metrica in reg.meta.get("metricas_ventana") or []:
            if datos["ventanas"].get(metrica["clave"]):
                poner(f"ventanas-{reg.id}-{metrica['clave']}", fig.ventanas(datos, metrica, rotulos))
    for doc in caso.de_tipo("sensibilidad"):
        poner(f"sensibilidad-{doc.id}", fig.sensibilidad_conteos(doc.datos, doc.etiqueta)[0])
        if (doc.datos.get("linea_base_k") or {}).get("por_k"):
            poner(f"linea-base-k-{doc.id}", fig.linea_base_k(doc.datos, doc.etiqueta))
    return escritas
