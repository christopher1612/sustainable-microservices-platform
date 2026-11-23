"""Exportación a Markdown del texto legible del informe y de la comparación (para pegar en documentos).

El Markdown es el mismo texto, línea por línea, con su estructura hecha explícita; no añade ni quita
ninguna cifra:

- la primera línea del texto (el resumen) va en negrita y las demás de ese primer párrafo como párrafos;
- una línea sin sangría tras una línea en blanco es un encabezado de nivel 3 si le siguen líneas con
  sangría, y un párrafo si no;
- una línea con sangría es un elemento de lista, anidado un nivel por cada sangría mayor que la de su
  línea padre (dos espacios por nivel en el Markdown); las
  marcas «- » y «N. » del texto se conservan como viñeta y como número;
- solo se escapa lo que Markdown (CommonMark) interpretaría: la barra inversa, la comilla invertida, el
  asterisco, el guion bajo al borde de una palabra, ``<`` delante de lo que parecería una etiqueta y, al
  principio de un contenido, ``#``, ``>``, ``+`` y ``N.``; así los identificadores
  (``R2|POST /orders|orders->user``, ``f_rep``) se leen tal cual.

``texto_plano`` deshace la conversión; las pruebas comprueban que devuelve el texto de partida.
"""

import re

ESPECIALES = re.compile(r"([\\`*])|(?<![0-9A-Za-zÀ-ÿ])_|_(?![0-9A-Za-zÀ-ÿ])|<(?=[A-Za-z/!?])")
AL_PRINCIPIO = re.compile(r"^([#>+]|\d+\.)")
NUMERADO = re.compile(r"^(\d+)\. (.*)$")


def escapar(texto):
    texto = ESPECIALES.sub(lambda m: "\\" + m.group(0), texto)
    return AL_PRINCIPIO.sub(lambda m: m.group(0)[:-1] + "\\" + m.group(0)[-1], texto)


def _sangria(linea):
    return len(linea) - len(linea.lstrip(" "))


def a_markdown(texto):
    """Markdown del texto legible (``informe_legible`` o ``comparacion_legible``)."""
    lineas = texto.rstrip("\n").split("\n")
    salida = []
    primer_parrafo = True
    pila = []  # sangrías de los niveles de lista abiertos
    for i, linea in enumerate(lineas):
        if not linea.strip():
            primer_parrafo = False
            if salida and salida[-1] != "":
                salida.append("")
            continue
        sangria = _sangria(linea)
        contenido = linea.strip()
        if sangria == 0:
            pila = []
            if salida and salida[-1] != "":
                salida.append("")
            if i == 0:
                salida.append(f"**{escapar(contenido)}**")
            elif primer_parrafo:
                salida.append(escapar(contenido))
            else:
                siguiente = lineas[i + 1] if i + 1 < len(lineas) else ""
                if siguiente.strip() and _sangria(siguiente) > 0:
                    salida.append(f"### {escapar(contenido)}")
                else:
                    salida.append(escapar(contenido))
            salida.append("")
            continue
        while pila and pila[-1] >= sangria:
            if pila[-1] == sangria:
                break
            pila.pop()
        if not pila or pila[-1] != sangria:
            pila.append(sangria)
        nivel = len(pila) - 1
        numerado = NUMERADO.match(contenido)
        if contenido.startswith("- "):
            item = escapar(contenido[2:])
        elif numerado:
            item = f"{numerado.group(1)}\\. {escapar(numerado.group(2))}"
        else:
            item = escapar(contenido)
        salida.append("  " * nivel + "- " + item)
    while salida and salida[-1] == "":
        salida.pop()
    return "\n".join(salida) + "\n"


def texto_plano(markdown):
    """Las líneas con contenido del Markdown, sin marcas ni escapes (para comprobar que nada se pierde)."""
    planas = []
    for linea in markdown.split("\n"):
        contenido = linea.strip()
        if not contenido:
            continue
        if contenido.startswith("### "):
            contenido = contenido[4:]
        elif contenido.startswith("- "):
            contenido = contenido[2:]
        elif contenido.startswith("**") and contenido.endswith("**"):
            contenido = contenido[2:-2]
        planas.append(re.sub(r"\\(.)", r"\1", contenido))
    return planas
