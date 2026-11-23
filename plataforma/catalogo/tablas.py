"""Fragmentos LaTeX generados desde el catálogo: reglas, parámetros inscritos, evidencia y guardas.

Cada fragmento es un entorno ``tabular`` con las convenciones del manuscrito (booktabs, columnas
``L{}``, ``\\small`` y ``\\tabcolsep`` los pone quien lo incluye). El título, la etiqueta y la
discusión de la tabla los escriben los autores alrededor del ``\\input``: una tabla del
manuscrito declara su «entonces qué», y eso no se genera.

    python3 -m plataforma.catalogo.tablas --escribir     # regenera plataforma/catalogo/tablas/
    python3 -m plataforma.catalogo.tablas --comprobar    # 1 si algún archivo no coincide
    python3 -m plataforma.catalogo.tablas --escribir-manuscrito    # escribe tesis/tablas/
    python3 -m plataforma.catalogo.tablas --comprobar-manuscrito   # 1 si tesis/tablas/ no coincide
    python3 -m plataforma.catalogo.tablas --escribir-manuscrito --con-guardas   # también guardas.tex

La tabla de guardas solo se lleva al manuscrito con ``--con-guardas`` (también al comprobar): su
inclusión la deciden los autores del capítulo, que hoy tienen una tabla escrita a mano con otras columnas.

La variante del manuscrito es la misma tabla con dos diferencias, porque el manuscrito no nombra
archivos del repositorio: la cabecera no cita este módulo y se omiten las notas de sensibilidad que
nombran un archivo (p. ej. la de ``k``). Ningún valor, principio ni rejilla cambia.
"""

import argparse
import re
import sys
from fractions import Fraction
from pathlib import Path

from .cargador import cargar_catalogo

if __package__ and "." in __package__:
    from ..modelo.catalogo import Alguno, Constante, ExisteOperacion, RefAlcance, RefDeclaracion, RefParametro, Termino, Todos
    from ..modelo.magnitudes import VOCABULARIO
else:
    from modelo.catalogo import Alguno, Constante, ExisteOperacion, RefAlcance, RefDeclaracion, RefParametro, Termino, Todos
    from modelo.magnitudes import VOCABULARIO

DIRECTORIO = Path(__file__).resolve().parent / "tablas"
CABECERA = "% Generado desde el catálogo de la plataforma (plataforma/catalogo/tablas.py). No editar a mano.\n"
CABECERA_MANUSCRITO = "% Generado desde el catálogo de la plataforma. No editar a mano.\n"
DIRECTORIO_MANUSCRITO = Path(__file__).resolve().parents[2] / "tesis" / "tablas"
# Nombre de un archivo del repositorio dentro de un texto del catálogo («sensibilidadK.json»).
ARCHIVO = re.compile(r"[\w./-]+\.(?:json|jsonl|md|py|tex|gz)\b")

ESPECIALES = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&", "#": r"\#", "%": r"\%", "_": r"\_", "^": r"\^{}", "~": r"\~{}"}
UNICODE = {
    "−": r"\(-\)",
    "–": "--",
    "—": "---",
    "→": r"\(\rightarrow\)",
    "⇒": r"\(\Rightarrow\)",
    "∈": r"\(\in\)",
    "≤": r"\(\le\)",
    "≥": r"\(\ge\)",
    "±": r"\(\pm\)",
    "·": r"\(\cdot\)",
    "≈": r"\(\approx\)",
    "β": r"\(\beta\)",
    "δ": r"\(\delta\)",
    "ε": r"\(\varepsilon\)",
    "θ": r"\(\theta\)",
    "λ": r"\(\lambda\)",
    "τ": r"\(\tau\)",
    "φ": r"\(\varphi\)",
}
LATINAS = set("áéíóúüñÁÉÍÓÚÜÑ¿¡«»")
COMPARADORES = {">=": r"\ge", "<=": r"\le", "=": "="}
# Dónde va cada argumento en el símbolo de la magnitud (modelo.magnitudes).
ARGUMENTOS = {"m": ("; m)", "; {})"), "tau": (r"; \tau)", "; {})"), "dir": (", dir)", ", {})")}
NIVELES = {
    "efecto_propio_medido": "Efecto propio medido",
    "verificacion_estructural": "Verificación estructural",
    "ninguna": "Ninguna",
}


# Un símbolo con subíndice escrito en texto plano («f_rep», «inc_o», «ε_cal», «D_s»).
SUBINDICE = re.compile(r"(?<![\w\\])([A-Za-zα-ω]+)_([A-Za-z0-9]+)(?![\w])")
GRIEGAS = {"ε": r"\varepsilon", "φ": r"\varphi", "β": r"\beta", "δ": r"\delta", "θ": r"\theta", "λ": r"\lambda", "τ": r"\tau"}


def texto(cadena):
    """Texto plano del catálogo en LaTeX. Un carácter sin traducción conocida es un error, no un hueco."""
    partes = []
    inicio = 0
    for coincidencia in SUBINDICE.finditer(cadena):
        partes.append(_caracteres(cadena[inicio : coincidencia.start()]))
        partes.append(_subindice(*coincidencia.groups()))
        inicio = coincidencia.end()
    partes.append(_caracteres(cadena[inicio:]))
    return "".join(partes)


def _subindice(base, indice):
    if base in GRIEGAS:
        base = GRIEGAS[base]
    elif len(base) > 1:
        base = rf"\mathrm{{{base}}}"
    indice = r"\min" if indice == "min" else (indice if len(indice) == 1 else rf"\mathrm{{{indice}}}")
    return rf"\({base}_{{{indice}}}\)"


def _caracteres(cadena):
    salida = []
    for caracter in cadena:
        if caracter in ESPECIALES:
            salida.append(ESPECIALES[caracter])
        elif caracter in UNICODE:
            salida.append(UNICODE[caracter])
        elif 32 <= ord(caracter) < 127 or caracter in LATINAS:
            salida.append(caracter)
        else:
            raise ValueError(f"carácter sin traducción a LaTeX: {caracter!r} en {cadena!r}")
    return "".join(salida)


def numero(racional):
    """Racional en modo matemático: «16\\,384», «1/2»."""
    valor = Fraction(racional)
    if valor.denominator != 1:
        return f"{valor.numerator}/{valor.denominator}"
    entero = str(valor.numerator)
    if len(entero) > 4:
        grupos = []
        while entero:
            grupos.insert(0, entero[-3:])
            entero = entero[:-3]
        entero = r"\,".join(grupos)
    return entero


def _conjunto(valores):
    return r"\(\{" + r", \allowbreak ".join(numero(v) for v in valores) + r"\}\)"


class Representacion:
    def __init__(self, catalogo):
        self.catalogo = catalogo
        self.simbolos = {p.id: p.simbolo for p in catalogo.documento.parametros}

    def valor(self, referencia):
        if isinstance(referencia, RefParametro):
            return self.simbolos[referencia.parametro]
        if isinstance(referencia, Constante):
            return numero(referencia.constante)
        if isinstance(referencia, RefDeclaracion):
            return r"\tau"
        if isinstance(referencia, RefAlcance):
            return {"direccion": "dir"}.get(referencia.alcance, referencia.alcance)
        raise TypeError(referencia)

    def termino(self, termino):
        simbolo = VOCABULARIO[termino.magnitud].simbolo
        for nombre, argumento in (termino.argumentos or {}).items():
            marca, plantilla = ARGUMENTOS[nombre]
            simbolo = simbolo.replace(marca, plantilla.format(self.valor(argumento)))
        return rf"\({simbolo} {COMPARADORES[termino.comparador]} {self.valor(termino.umbral)}\)"

    def predicado(self, nodo, regla, anidado=False):
        if isinstance(nodo, Termino):
            salida = self.termino(nodo)
        elif isinstance(nodo, Todos):
            salida = " y ".join(self.predicado(hijo, regla, True) for hijo in nodo.todos)
        elif isinstance(nodo, Alguno):
            salida = " o ".join(self.predicado(hijo, regla, True) for hijo in nodo.alguno)
            salida = f"({salida})" if anidado else salida
        elif isinstance(nodo, ExisteOperacion):
            return r"existe \(o\) con " + self.predicado(nodo.existe_operacion, regla, True)
        else:
            raise TypeError(nodo)
        variante = getattr(nodo, "variante", None)
        if variante is not None:
            salida += " [" + texto(self._variante(regla, variante)) + "]"
        return salida

    @staticmethod
    def _variante(regla, id_):
        descripcion = next(v.descripcion for v in regla.transformacion.variantes if v.id == id_)
        prefijo = descripcion.split(":")[0]
        return prefijo if prefijo.startswith(regla.id) else id_


def tabla_reglas(catalogo):
    r = Representacion(catalogo)
    filas = []
    for regla in catalogo.reglas:
        guardas = ", ".join(regla.guardas) or "---"
        filas.append(
            f"    {regla.id} &\n    {texto(regla.nombre)}. &\n    {r.predicado(regla.predicado, regla)}. &\n    {guardas} \\\\"
        )
    return _tabular(
        r"L{1.1cm}L{3.6cm}L{7.9cm}L{1.6cm}",
        "Regla & Transformación & Predicado de activación & Guardas",
        filas,
    )


def tabla_parametros(catalogo, manuscrito=False):
    filas = []
    for parametro in catalogo.documento.parametros:
        if isinstance(parametro.valor, list):
            valor = _conjunto(parametro.valor)
        else:
            valor = rf"\({numero(parametro.valor)}\)"
        if parametro.unidad:
            valor += "~" + texto(parametro.unidad)
        rejilla = parametro.sensibilidad
        if rejilla is None:
            sensibilidad = "---"
        elif isinstance(rejilla, list):
            sensibilidad = _conjunto(rejilla)
        else:
            sensibilidad = rf"de \({numero(rejilla.desde)}\) a \({numero(rejilla.hasta)}\) en pasos de \({numero(rejilla.paso)}\)"
        if parametro.nota_sensibilidad and not (manuscrito and ARCHIVO.search(parametro.nota_sensibilidad)):
            sensibilidad += " " + texto(parametro.nota_sensibilidad)
        filas.append(
            f"    \\({parametro.simbolo}\\) & {valor} & {texto(', '.join(parametro.reglas))} &\n"
            f"    {texto(parametro.principio)} &\n    {sensibilidad} \\\\"
        )
    return _tabular(
        r"L{1.5cm}L{1.9cm}L{2.3cm}L{5.8cm}L{3.0cm}",
        "Símbolo & Valor & Reglas & Principio & Sensibilidad",
        filas,
    )


def tabla_evidencia(catalogo):
    filas = []
    for regla in catalogo.reglas:
        evidencia = regla.evidencia
        campanas = "; ".join(texto(c) for c in evidencia.campanas_previstas) or "---"
        filas.append(
            f"    {regla.id} & {NIVELES[evidencia.nivel]} &\n    {texto(evidencia.resumen)} &\n    {campanas} \\\\"
        )
    return _tabular(
        r"L{1.1cm}L{2.4cm}L{7.8cm}L{3.3cm}",
        "Regla & Nivel de evidencia & Evidencia propia & Campañas previstas",
        filas,
    )


AMBITOS = {"catalogo": "al cargar el catálogo", "informe": "diagnóstico", "comparar": "comparación"}
ORIGENES = {"construccion": "construcción", "evidenciada": "evidenciada", "declarada": "declarada"}


def tabla_guardas(catalogo):
    """Todas las guardas del catálogo, también las de ``comparar`` (G3 y control del anfitrión), que no aplican a ninguna regla."""
    filas = []
    for guarda in catalogo.documento.guardas:
        identificador = texto(guarda.id)
        reglas = ", ".join(guarda.aplica_a) or "---"
        origenes = ", ".join(ORIGENES[o] for o in guarda.origenes)
        filas.append(f"    {identificador} & {texto(guarda.nombre)} & {AMBITOS[guarda.ambito]} & {reglas} & {origenes} \\\\")
    return _tabular(
        r"L{1.1cm}L{4.4cm}L{3.0cm}L{2.6cm}L{3.5cm}",
        "Guarda & Nombre & Dónde decide & Reglas & Origen",
        filas,
    )


def _tabular(columnas, encabezado, filas):
    cuerpo = "\n    \\addlinespace\n".join(filas)
    return (
        f"{CABECERA}\\begin{{tabular}}{{{columnas}}}\n  \\toprule\n  {encabezado} \\\\\n  \\midrule\n"
        f"{cuerpo}\n  \\bottomrule\n\\end{{tabular}}\n"
    )


TABLAS = {"reglas": tabla_reglas, "parametros": tabla_parametros, "evidencia": tabla_evidencia, "guardas": tabla_guardas}
# Tablas que se llevan a tesis/tablas/. La de guardas solo con la opción explícita (``con_guardas``):
# su inclusión en el manuscrito la deciden los autores del capítulo.
TABLAS_MANUSCRITO = ("reglas", "parametros", "evidencia")
TABLA_GUARDAS = "guardas"


def generar(catalogo=None):
    """{nombre: texto LaTeX} de las tablas (reglas, parámetros, evidencia y guardas)."""
    catalogo = catalogo or cargar_catalogo()
    return {nombre: funcion(catalogo) for nombre, funcion in TABLAS.items()}


def generar_manuscrito(catalogo=None, con_guardas=False):
    """{nombre: texto LaTeX} de las tres tablas en la variante del manuscrito (sin nombres de archivo); con guardas si se pide."""
    catalogo = catalogo or cargar_catalogo()
    salida = {}
    for nombre in TABLAS_MANUSCRITO + ((TABLA_GUARDAS,) if con_guardas else ()):
        funcion = TABLAS[nombre]
        contenido = funcion(catalogo, manuscrito=True) if nombre == "parametros" else funcion(catalogo)
        salida[nombre] = CABECERA_MANUSCRITO + contenido[len(CABECERA):]
    return salida


def diferencias_manuscrito(catalogo=None, directorio=None, con_guardas=False):
    directorio = Path(directorio) if directorio else DIRECTORIO_MANUSCRITO
    return [
        nombre
        for nombre, contenido in generar_manuscrito(catalogo, con_guardas).items()
        if not (directorio / f"{nombre}.tex").is_file() or (directorio / f"{nombre}.tex").read_text(encoding="utf-8") != contenido
    ]


def ruta(nombre):
    return DIRECTORIO / f"{nombre}.tex"


def diferencias(catalogo=None):
    return [nombre for nombre, contenido in generar(catalogo).items() if not ruta(nombre).is_file() or ruta(nombre).read_text(encoding="utf-8") != contenido]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--escribir", action="store_true")
    modo.add_argument("--comprobar", action="store_true")
    modo.add_argument("--escribir-manuscrito", nargs="?", const=str(DIRECTORIO_MANUSCRITO), metavar="DIR")
    modo.add_argument("--comprobar-manuscrito", nargs="?", const=str(DIRECTORIO_MANUSCRITO), metavar="DIR")
    parser.add_argument("--con-guardas", action="store_true", help="Con --escribir-manuscrito o --comprobar-manuscrito, incluye también guardas.tex.")
    args = parser.parse_args(argv)
    if args.con_guardas and not (args.escribir_manuscrito or args.comprobar_manuscrito):
        parser.error("--con-guardas solo vale con --escribir-manuscrito o --comprobar-manuscrito")
    if args.escribir_manuscrito:
        directorio = Path(args.escribir_manuscrito)
        directorio.mkdir(parents=True, exist_ok=True)
        for nombre, contenido in generar_manuscrito(con_guardas=args.con_guardas).items():
            (directorio / f"{nombre}.tex").write_text(contenido, encoding="utf-8")
        return 0
    if args.comprobar_manuscrito:
        distintas = diferencias_manuscrito(directorio=args.comprobar_manuscrito, con_guardas=args.con_guardas)
        for nombre in distintas:
            print(f"difiere: {Path(args.comprobar_manuscrito) / (nombre + '.tex')}")
        return 1 if distintas else 0
    if args.escribir:
        DIRECTORIO.mkdir(exist_ok=True)
        for nombre, contenido in generar().items():
            ruta(nombre).write_text(contenido, encoding="utf-8")
        return 0
    distintas = diferencias()
    for nombre in distintas:
        print(f"difiere: {ruta(nombre)}")
    return 1 if distintas else 0


if __name__ == "__main__":
    sys.exit(main())
