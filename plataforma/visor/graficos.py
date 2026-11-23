"""Primitivas gráficas SVG compartidas por el visor y las figuras del manuscrito.

Las mismas funciones dibujan una figura dentro del HTML del visor (clases CSS que siguen el tema claro
u oscuro) y como archivo SVG independiente para LaTeX (estilo fijo en claro, ancho físico en milímetros).
Siguen las directrices de figuras de ``documentacion/README.md`` §3.1, que las pruebas comprueban sobre el
SVG generado:

- las barras parten de cero: toda barra toca la línea del cero de su panel (``line.cero``);
- sin leyenda en caja: el etiquetado es directo, en el color de la serie, y no hay rectángulos con borde;
- sin rejilla: las únicas líneas son ejes, el cero, umbrales con significado, bigotes de intervalos y aristas;
- ejes con solo los hitos que tienen significado (cero, valores alcanzados y umbrales), sin marcas automáticas;
- texto de 16 px o más en un lienzo de 920 unidades impreso a 159 mm (7,8 pt o más; 18 px = 8,8 pt);
- cada eje lleva un título con su unidad entre paréntesis; cada SVG lleva ``<title>`` y ``<desc>``.

Ningún dato de un caso vive aquí: las funciones reciben filas ya preparadas.
"""

import math
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ANCHO = 920
ANCHO_MM = 159
TEXTO = 18
TEXTO_MIN = 16
FUENTE = '"Liberation Sans", Helvetica, Arial, sans-serif'

# Paleta del manuscrito (figuras_campana2.py): gris pizarra para la referencia, verde esmeralda para la
# variante intervenida, ámbar solo para «empeora». En claro y en oscuro.
PALETA_CLARA = {
    "tinta": "#0f172a",
    "tenue": "#475569",
    "eje": "#94a3b8",
    "ref": "#a3adba",
    "trat": "#047857",
    "sube": "#b45309",
    "banda": "#e2e8f0",
    "fondo": "#ffffff",
}
PALETA_OSCURA = {
    "tinta": "#e2e8f0",
    "tenue": "#a8b3c4",
    "eje": "#64748b",
    "ref": "#7b8696",
    "trat": "#34d399",
    "sube": "#fbbf24",
    "banda": "#1e293b",
    "fondo": "#0f172a",
}
LINEAS_PERMITIDAS = {"eje", "cero", "umbral", "bigote", "arista", "separador"}
RECTANGULOS_PERMITIDOS = {"barra", "banda", "fondo", "nodo", "celda"}


def css_svg(paleta, prefijo=""):
    """Reglas de estilo de las clases que emiten las primitivas, para una paleta dada."""
    p = paleta
    return (
        f"{prefijo}text{{font-family:{FUENTE};fill:{p['tinta']}}}"
        f"{prefijo}.tenue{{fill:{p['tenue']}}}"
        f"{prefijo}.negrita{{font-weight:700}}"
        f"{prefijo}text.t-trat{{fill:{p['trat']}}}{prefijo}text.t-sube{{fill:{p['sube']}}}"
        f"{prefijo}.eje,{prefijo}.separador{{stroke:{p['eje']};stroke-width:1}}"
        f"{prefijo}.cero{{stroke:{p['tinta']};stroke-width:1.5}}"
        f"{prefijo}.umbral{{stroke:{p['tenue']};stroke-width:1.5;stroke-dasharray:6 4}}"
        f"{prefijo}.bigote{{stroke:{p['tinta']};stroke-width:2}}"
        f"{prefijo}.arista{{stroke:{p['eje']};stroke-width:2;fill:none}}"
        f"{prefijo}.arista.marcada{{stroke:{p['trat']};stroke-width:4}}"
        f"{prefijo}.arista.atenuada{{stroke-dasharray:4 4}}"
        f"{prefijo}.punta{{fill:{p['eje']}}}{prefijo}.punta.marcada{{fill:{p['trat']}}}"
        f"{prefijo}.barra.ref,{prefijo}.punto.ref{{fill:{p['ref']}}}"
        f"{prefijo}.barra.trat,{prefijo}.punto.trat{{fill:{p['trat']}}}"
        f"{prefijo}.barra.sube,{prefijo}.punto.sube{{fill:{p['sube']}}}"
        f"{prefijo}.punto.hueco{{fill:{p['fondo']};stroke:{p['tinta']};stroke-width:2}}"
        f"{prefijo}.banda{{fill:{p['banda']}}}"
        f"{prefijo}.fondo{{fill:{p['fondo']}}}"
        f"{prefijo}.nodo{{fill:{p['fondo']};stroke:{p['tinta']};stroke-width:1.5}}"
        f"{prefijo}.nodo.marcado{{stroke:{p['trat']};stroke-width:3}}"
        f"{prefijo}.celda.si{{fill:{p['trat']}}}{prefijo}.celda.no{{fill:{p['sube']}}}"
        f"{prefijo}.celda.nada{{fill:{p['banda']}}}"
        f"{prefijo}text.fondo-texto{{fill:{p['fondo']};font-weight:700}}"
    )


# ---------------------------------------------------------------- números


def numero(valor, decimales=1, signo=False):
    """Coma decimal y signo menos tipográfico."""
    if valor is None:
        return "—"
    if isinstance(valor, float) and (math.isnan(valor) or math.isinf(valor)):
        return "∞" if valor > 0 else ("−∞" if valor < 0 else "—")
    texto = f"{valor:+.{decimales}f}" if signo else f"{valor:.{decimales}f}"
    return texto.replace("-", "−").replace(".", ",")


def porcentaje(fraccion, decimales=1, signo=True):
    return "—" if fraccion is None else f"{numero(fraccion * 100, decimales, signo)} %"


def decimales_para(valores):
    """Decimales suficientes para distinguir la magnitud de unos valores (3 cifras significativas)."""
    finitos = [abs(v) for v in valores if v not in (None, 0) and math.isfinite(v)]
    if not finitos:
        return 0
    menor = min(finitos)
    return max(0, min(6, 2 - math.floor(math.log10(menor))))


# ---------------------------------------------------------------- lienzo


class Lienzo:
    """Un SVG en construcción, en unidades de un lienzo de ``ANCHO`` de ancho."""

    def __init__(self, alto, titulo, desc, ancho=ANCHO, ancho_mm=ANCHO_MM):
        self.ancho, self.alto, self.ancho_mm = ancho, alto, ancho_mm
        self.titulo, self.desc = titulo, desc
        self.partes = []

    def _attrs(self, **pares):
        salida = []
        for clave, valor in pares.items():
            if valor is None:
                continue
            nombre = clave.rstrip("_").replace("_", "-")
            if isinstance(valor, float):
                valor = f"{valor:.1f}"
            salida.append(f"{nombre}={quoteattr(str(valor))}")
        return " ".join(salida)

    def texto(self, x, y, contenido, clase=None, anclaje=None, tam=TEXTO, pista=None):
        cuerpo = escape(str(contenido))
        if pista:
            cuerpo = f"<title>{escape(pista)}</title>{cuerpo}"
        self.partes.append(
            f"<text {self._attrs(x=float(x), y=float(y), class_=clase, text_anchor=anclaje, font_size=tam)}>{cuerpo}</text>"
        )

    def rotulo(self, x, y, contenido, ancho_max, clase=None, anclaje="end", tam=TEXTO):
        """Texto que cabe en ``ancho_max``: baja a 16 px y, si aún no cabe, se parte en dos líneas."""
        contenido = str(contenido)
        if ancho_texto(contenido, tam) <= ancho_max:
            return self.texto(x, y, contenido, clase, anclaje, tam)
        tam = TEXTO_MIN
        if ancho_texto(contenido, tam) <= ancho_max:
            return self.texto(x, y, contenido, clase, anclaje, tam)
        palabras, primera = contenido.split(), ""
        while palabras and ancho_texto((primera + " " + palabras[0]).strip(), tam) <= ancho_max:
            primera = (primera + " " + palabras.pop(0)).strip()
        segunda = " ".join(palabras)
        if ancho_texto(segunda, tam) > ancho_max:
            caracteres = max(4, int(ancho_max / (tam * 0.55)) - 1)
            segunda = segunda[:caracteres] + "…"
        lineas = [primera, segunda] if primera else [segunda]
        atributos = self._attrs(x=float(x), y=float(y - (len(lineas) - 1) * 9), class_=clase, text_anchor=anclaje, font_size=tam)
        cuerpo = "".join(f'<tspan x="{x:.1f}" dy="{0 if k == 0 else 18}">{escape(l)}</tspan>' for k, l in enumerate(lineas))
        self.partes.append(f"<text {atributos}>{cuerpo}</text>")

    def linea(self, x1, y1, x2, y2, clase):
        assert clase.split()[0] in LINEAS_PERMITIDAS, clase
        self.partes.append(f"<line {self._attrs(x1=float(x1), y1=float(y1), x2=float(x2), y2=float(y2), class_=clase)}/>")

    def rect(self, x, y, ancho, alto, clase, pista=None, cero=None):
        assert clase.split()[0] in RECTANGULOS_PERMITIDOS, clase
        attrs = self._attrs(x=float(x), y=float(y), width=float(max(ancho, 0.0)), height=float(alto), class_=clase, data_cero=cero)
        if pista:
            self.partes.append(f"<rect {attrs}><title>{escape(pista)}</title></rect>")
        else:
            self.partes.append(f"<rect {attrs}/>")

    def circulo(self, cx, cy, r, clase, pista=None):
        attrs = self._attrs(cx=float(cx), cy=float(cy), r=float(r), class_=clase)
        self.partes.append(f"<circle {attrs}><title>{escape(pista)}</title></circle>" if pista else f"<circle {attrs}/>")

    def ruta(self, d, clase, pista=None):
        attrs = self._attrs(d=d, class_=clase)
        self.partes.append(f"<path {attrs}><title>{escape(pista)}</title></path>" if pista else f"<path {attrs}/>")

    def poligono(self, puntos, clase):
        texto = " ".join(f"{x:.1f},{y:.1f}" for x, y in puntos)
        self.partes.append(f"<polygon {self._attrs(points=texto, class_=clase)}/>")

    def abrir(self, clase):
        self.partes.append(f"<g {self._attrs(class_=clase)}>")

    def cerrar(self):
        self.partes.append("</g>")

    def svg(self, independiente=False):
        """El SVG en línea (para el visor) o como archivo (para el manuscrito, estilo fijo en claro)."""
        cabecera = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.ancho} {self.alto}" role="img"'
            f' aria-labelledby="t d"'
        )
        if independiente:
            alto_mm = self.ancho_mm * self.alto / self.ancho
            cabecera += f' width="{self.ancho_mm}mm" height="{alto_mm:.1f}mm"'
        else:
            cabecera += ' class="figura" preserveAspectRatio="xMinYMin meet"'
        cuerpo = [cabecera + ">", f"<title>{escape(self.titulo)}</title>", f"<desc>{escape(self.desc)}</desc>"]
        if independiente:
            cuerpo.append(f"<style>{css_svg(PALETA_CLARA)}</style>")
            cuerpo.append(f'<rect class="fondo" x="0" y="0" width="{self.ancho}" height="{self.alto}"/>')
        cuerpo.extend(self.partes)
        cuerpo.append("</svg>")
        texto = "\n".join(cuerpo)
        if independiente:
            return '<?xml version="1.0" encoding="UTF-8"?>\n' + texto + "\n"
        # Los identificadores de title/desc deben ser únicos dentro del HTML: se omiten (aria por texto).
        return texto.replace(' aria-labelledby="t d"', f" aria-label={quoteattr(self.titulo)}")


def ancho_texto(texto, tam=TEXTO):
    """Estimación del ancho de un texto en una fuente sin serifa (0,55 em por carácter)."""
    return len(str(texto)) * tam * 0.55


# ---------------------------------------------------------------- escalas e hitos


class Escala:
    def __init__(self, minimo, maximo, x0, x1):
        if maximo == minimo:
            maximo = minimo + 1
        self.minimo, self.maximo, self.x0, self.x1 = minimo, maximo, x0, x1

    def __call__(self, valor):
        return self.x0 + (valor - self.minimo) * (self.x1 - self.x0) / (self.maximo - self.minimo)


def hitos(valores, escala, separacion=60):
    """Hitos con significado (en el orden dado: el primero tiene preferencia), sin solaparse."""
    elegidos = []
    for valor in valores:
        if valor is None or not math.isfinite(valor):
            continue
        x = escala(valor)
        if all(abs(x - escala(v)) >= separacion for v in elegidos):
            elegidos.append(valor)
    return elegidos


def eje_horizontal(lienzo, escala, y, valores_hito, formato, titulo, y_titulo=None):
    """Eje x con solo los hitos dados (cero, valores alcanzados y umbrales) y su título con unidad."""
    lienzo.abrir("eje-x")
    lienzo.linea(escala.x0, y, escala.x1, y, "eje")
    for valor in hitos(valores_hito, escala):
        x = escala(valor)
        lienzo.linea(x, y, x, y + 6, "eje")
        lienzo.texto(x, y + 26, "0" if valor == 0 else formato(valor), "tenue", "middle", TEXTO_MIN)
    lienzo.texto((escala.x0 + escala.x1) / 2, y_titulo or (y + 52), titulo, "tenue eje-titulo", "middle", TEXTO_MIN)
    lienzo.cerrar()


# ---------------------------------------------------------------- figuras genéricas


def barras(titulo, desc, filas, unidad, formato=None, x_etiquetas=250, ancho_valor=170, nota=None, umbrales=()):
    """Barras horizontales desde cero, en grupos.

    ``filas``: ``[{"etiqueta", "series": [{"valor", "clase", "texto"?, "pista"?}], "negrita"?}]``. Una serie con
    ``valor`` ``None`` se escribe como «sin dato» sin barra. ``umbrales``: ``[(valor, rótulo)]`` dibujados como
    líneas discontinuas con su rótulo arriba. Los valores negativos crecen hacia la izquierda
    del mismo cero. Etiquetado directo: el valor (y, en el primer grupo, el nombre de la serie) junto a la barra.
    """
    formato = formato or (lambda v: numero(v, decimales_para([v])))
    valores = [s["valor"] for f in filas for s in f["series"] if s["valor"] is not None]
    minimo, maximo = min([0.0] + valores), max([0.0] + valores + [u for u, _ in umbrales])
    x1 = ANCHO - ancho_valor
    escala = Escala(minimo, maximo, x_etiquetas + (40 if minimo < 0 else 0), x1)
    barra, hueco, grupo = 26, 4, 22
    y = 40 if nota else 20
    alto = y + sum(len(f["series"]) * (barra + hueco) + grupo for f in filas) + 70 + (24 if umbrales else 0)
    lienzo = Lienzo(alto, titulo, desc)
    if nota:
        lienzo.texto(x_etiquetas, 24, nota, "tenue", None, TEXTO_MIN)
    lienzo.abrir("panel")
    cero = escala(0)
    for fila in filas:
        alto_grupo = len(fila["series"]) * (barra + hueco)
        lienzo.rotulo(x_etiquetas - 12, y + alto_grupo / 2 + 6, fila["etiqueta"], x_etiquetas - 20, "negrita" if fila.get("negrita") else None)
        for serie in fila["series"]:
            valor = serie["valor"]
            if valor is None:
                lienzo.texto(cero + 8, y + barra - 7, serie.get("texto") or "sin dato", "tenue", None, TEXTO_MIN)
            else:
                xa, xb = sorted((cero, escala(valor)))
                lienzo.rect(xa, y, xb - xa, barra, f"barra {serie['clase']}", serie.get("pista"), cero=f"{cero:.1f}")
                texto = serie.get("texto") or formato(valor)
                clase = f"t-{serie['clase']}" if serie["clase"] != "ref" else None
                if valor >= 0:
                    lienzo.rotulo(xb + 8, y + barra - 7, texto, ANCHO - xb - 12, clase, "start")
                else:
                    lienzo.rotulo(xa - 8, y + barra - 7, texto, xa - x_etiquetas - 8, clase, "end")
            y += barra + hueco
        y += grupo
    lienzo.linea(cero, 10 if not nota else 32, cero, y - grupo + 4, "cero")
    arriba = 10 if not nota else 32
    for valor, rotulo in umbrales:
        x = escala(valor)
        lienzo.linea(x, arriba, x, y - grupo + 4, "umbral")
        lienzo.texto(x + 4, y - grupo + 20, rotulo, "tenue", None, TEXTO_MIN)
    lienzo.cerrar()
    marcas = [0.0] + [u for u, _ in umbrales] + sorted(set(valores), key=lambda v: -abs(v))
    if umbrales:
        y += 24
    eje_horizontal(lienzo, escala, y, marcas, formato, f"({unidad})" if not unidad.startswith("(") else unidad)
    return lienzo


def bosque(titulo, desc, filas, unidad, x_etiquetas=300, ancho_valor=300, formato=None):
    """Efectos con su intervalo alrededor de cero (gráfico de bosque).

    ``filas``: ``[{"etiqueta", "valor", "ic": (bajo, alto) | None, "clase", "texto", "negrita"?, "pista"?}]``.
    Sin intervalo se dibuja el punto hueco y el texto lo dice.
    """
    formato = formato or (lambda v: numero(v * 100, 1, True))
    extremos = [0.0]
    for f in filas:
        if f["valor"] is not None:
            extremos.append(f["valor"])
        if f.get("ic"):
            extremos.extend(f["ic"])
    minimo, maximo = min(extremos), max(extremos)
    margen = (maximo - minimo) * 0.08 or 0.01
    escala = Escala(minimo - margen, maximo + margen, x_etiquetas, ANCHO - ancho_valor)
    paso = 40
    alto = 30 + paso * len(filas) + 70
    lienzo = Lienzo(alto, titulo, desc)
    lienzo.abrir("panel")
    y = 30
    for fila in filas:
        centro = y + paso / 2
        lienzo.rotulo(x_etiquetas - 14, centro + 6, fila["etiqueta"], x_etiquetas - 20, "negrita" if fila.get("negrita") else None)
        if fila["valor"] is not None:
            if fila.get("ic"):
                lienzo.linea(escala(fila["ic"][0]), centro, escala(fila["ic"][1]), centro, "bigote")
                for extremo in fila["ic"]:
                    lienzo.linea(escala(extremo), centro - 7, escala(extremo), centro + 7, "bigote")
            lienzo.circulo(escala(fila["valor"]), centro, 8, f"punto {fila['clase']}" if fila.get("ic") else "punto hueco", fila.get("pista"))
        lienzo.rotulo(escala.x1 + 16, centro + 6, fila["texto"], ANCHO - escala.x1 - 20, f"t-{fila['clase']}" if fila["clase"] in ("trat", "sube") else "tenue", "start", TEXTO_MIN)
        y += paso
    lienzo.linea(escala(0), 18, escala(0), y + 4, "cero")
    lienzo.cerrar()
    puntos = sorted({f["valor"] for f in filas if f["valor"] is not None}, key=lambda v: -abs(v))
    eje_horizontal(lienzo, escala, y + 6, [0.0] + puntos, formato, f"({unidad})")
    return lienzo


def divergentes(titulo, desc, filas, unidad, tolerancia=None, x_etiquetas=230, formato=None):
    """Barras divergentes desde cero con una banda de tolerancia (balance por servicio).

    ``filas``: ``[{"etiqueta", "valor", "clase", "negrita"?}]``; ``valor`` es un cambio relativo.
    """
    formato = formato or (lambda v: numero(v * 100, 1, True))
    valores = [f["valor"] for f in filas if f["valor"] is not None]
    limite = max([abs(v) for v in valores] + [tolerancia or 0, 0.01]) * 1.05
    escala = Escala(-limite, limite, x_etiquetas + 90, ANCHO - 110)
    paso = 30
    alto = 30 + paso * len(filas) + 76
    lienzo = Lienzo(alto, titulo, desc)
    cero = escala(0)
    lienzo.abrir("panel")
    y = 30
    if tolerancia:
        lienzo.rect(escala(-tolerancia), y - 4, escala(tolerancia) - escala(-tolerancia), paso * len(filas) + 8, "banda",
                    f"banda de tolerancia ±{numero(tolerancia * 100, 1)} %")
    for fila in filas:
        lienzo.rotulo(x_etiquetas, y + paso / 2 + 6, fila["etiqueta"], x_etiquetas - 10, "negrita" if fila.get("negrita") else None, tam=TEXTO_MIN)
        if fila["valor"] is None:
            lienzo.texto(cero + 8, y + paso / 2 + 6, "sin dato", "tenue", None, TEXTO_MIN)
        else:
            xa, xb = sorted((cero, escala(fila["valor"])))
            lienzo.rect(xa, y + 4, xb - xa, paso - 8, f"barra {fila['clase']}", None, cero=f"{cero:.1f}")
            if fila["valor"] >= 0:
                lienzo.texto(xb + 6, y + paso / 2 + 6, formato(fila["valor"]), None, None, TEXTO_MIN)
            else:
                lienzo.texto(xa - 6, y + paso / 2 + 6, formato(fila["valor"]), None, "end", TEXTO_MIN)
        y += paso
    lienzo.linea(cero, 22, cero, y + 4, "cero")
    lienzo.cerrar()
    marcas = [0.0] + ([tolerancia, -tolerancia] if tolerancia else []) + sorted(valores, key=lambda v: -abs(v))[:2]
    eje_horizontal(lienzo, escala, y + 8, marcas, formato, f"({unidad})")
    return lienzo


def puntos_por_grupo(titulo, desc, grupos, unidad, referencia=None, x_etiquetas=170, formato=None):
    """Una fila de puntos por grupo alrededor de cero (diferencias por bloque).

    ``grupos``: ``[{"etiqueta", "puntos": [{"valor", "clase", "pista"}], "marca": valor | None}]``; ``marca`` es el
    estimador del grupo (una raya vertical corta con su valor).
    """
    formato = formato or (lambda v: numero(v, decimales_para([v]), True))
    valores = [p["valor"] for g in grupos for p in g["puntos"]] + [g["marca"] for g in grupos if g.get("marca") is not None]
    minimo, maximo = min([0.0] + valores), max([0.0] + valores)
    margen = (maximo - minimo) * 0.08 or 1.0
    escala = Escala(minimo - margen, maximo + margen, x_etiquetas, ANCHO - 170)
    paso = 54
    alto = 30 + paso * len(grupos) + 74
    lienzo = Lienzo(alto, titulo, desc)
    lienzo.abrir("panel")
    y = 30
    for grupo in grupos:
        centro = y + paso / 2
        lienzo.texto(x_etiquetas - 14, centro + 6, grupo["etiqueta"], None, "end")
        for punto in grupo["puntos"]:
            lienzo.circulo(escala(punto["valor"]), centro, 7, f"punto {punto['clase']}", punto.get("pista"))
        if grupo.get("marca") is not None:
            x = escala(grupo["marca"])
            lienzo.linea(x, centro - 16, x, centro + 16, "bigote")
            lienzo.texto(ANCHO - 8, centro + 6, f"{referencia or 'estimador'} {formato(grupo['marca'])}", "tenue", "end", TEXTO_MIN)
        y += paso
    lienzo.linea(escala(0), 18, escala(0), y + 4, "cero")
    lienzo.cerrar()
    eje_horizontal(lienzo, escala, y + 6, [0.0] + [g["marca"] for g in grupos if g.get("marca") is not None] + [minimo, maximo], formato, f"({unidad})")
    return lienzo


def matriz(titulo, desc, filas, columnas, x_etiquetas=260, tam_celda=None, nota_columnas=None):
    """Matriz de marcas: una celda por fila y columna (validez de ventanas, disparo por umbral).

    ``filas``: ``[{"etiqueta", "celdas": [{"estado": "si"|"no"|"nada", "texto"?, "pista"?}], "resumen"?}]``;
    ``columnas``: rótulos. El estado lleva además un signo («✓», «✗») para no depender del color.
    """
    n = max(len(columnas), 1)
    disponible = ANCHO - x_etiquetas - 150
    lado = tam_celda or max(14, min(40, disponible / n - 4))
    paso_x = lado + 4
    paso_y = max(lado + 6, 30)
    alto = 70 + paso_y * len(filas) + 30
    lienzo = Lienzo(alto, titulo, desc)
    lienzo.abrir("panel")
    for i, rotulo in enumerate(columnas):
        if len(columnas) <= 20 or i % max(1, len(columnas) // 10) == 0:
            lienzo.texto(x_etiquetas + i * paso_x + lado / 2, 48, rotulo, "tenue", "middle", TEXTO_MIN)
    if nota_columnas:
        lienzo.texto(x_etiquetas, 22, nota_columnas, "tenue eje-titulo", None, TEXTO_MIN)
    y = 64
    for fila in filas:
        lienzo.rotulo(x_etiquetas - 12, y + lado / 2 + 6, fila["etiqueta"], x_etiquetas - 20, tam=TEXTO_MIN)
        for i, celda in enumerate(fila["celdas"]):
            x = x_etiquetas + i * paso_x
            lienzo.rect(x, y, lado, lado, f"celda {celda['estado']}", celda.get("pista"))
            signo = celda.get("texto")
            if signo and lado >= 18:
                lienzo.texto(x + lado / 2, y + lado / 2 + 6, signo, "fondo-texto", "middle", TEXTO_MIN)
        if fila.get("resumen"):
            lienzo.texto(ANCHO - 8, y + lado / 2 + 6, fila["resumen"], "tenue", "end", TEXTO_MIN)
        y += paso_y
    lienzo.cerrar()
    return lienzo


# ---------------------------------------------------------------- grafo de dependencias


def capas(nodos, aristas):
    """Capa de cada nodo por el camino más largo desde las fuentes; los ciclos se rompen en orden estable."""
    entrantes = {n: [] for n in nodos}
    for u, v in aristas:
        if u != v:
            entrantes[v].append(u)
    capa, visitando = {}, set()

    def profundidad(n):
        if n in capa:
            return capa[n]
        if n in visitando:
            return 0
        visitando.add(n)
        capa[n] = 1 + max((profundidad(u) for u in entrantes[n]), default=-1)
        visitando.discard(n)
        return capa[n]

    for n in nodos:
        profundidad(n)
    return capa


def disposicion(nodos, aristas, ancho=ANCHO, alto_capa=120, margen_x=30):
    """Posiciones deterministas por capas con orden por baricentro (dos pasadas)."""
    capa = capas(nodos, aristas)
    por_capa = {}
    for n in sorted(nodos):
        por_capa.setdefault(capa[n], []).append(n)
    niveles = sorted(por_capa)
    orden = {n: i for c in niveles for i, n in enumerate(por_capa[c])}
    vecinos = {n: [] for n in nodos}
    for u, v in aristas:
        vecinos[u].append(v)
        vecinos[v].append(u)
    for _ in range(2):
        for c in niveles[1:] + niveles[::-1][1:]:
            def baricentro(n):
                vs = [orden[m] for m in vecinos[n] if capa[m] != capa[n]]
                return (sum(vs) / len(vs) if vs else orden[n], n)
            por_capa[c].sort(key=baricentro)
            for i, n in enumerate(por_capa[c]):
                orden[n] = i
    posiciones = {}
    for c in niveles:
        fila = por_capa[c]
        paso = (ancho - 2 * margen_x) / len(fila)
        for i, n in enumerate(fila):
            posiciones[n] = (margen_x + paso * (i + 0.5), 50 + alto_capa * niveles.index(c))
    return posiciones, len(niveles)


def grafo(titulo, desc, nodos, aristas, etiqueta_arista=None, nodos_marcados=(), alto_capa=130):
    """Grafo dirigido por capas. ``aristas``: ``[{"u", "v", "marcada", "etiqueta"?, "pista"?, "grosor"?}]``.

    Solo las aristas marcadas llevan etiqueta sobre el lienzo (bajo el destino); las demás la llevan en su
    ``<title>`` y en la tabla del visor, para que un abanico denso no se superponga.
    """
    posiciones, n_capas = disposicion(nodos, [(a["u"], a["v"]) for a in aristas], alto_capa=alto_capa)
    alto = 50 + alto_capa * (n_capas - 1) + 90
    lienzo = Lienzo(alto, titulo, desc)
    medio_alto = 17
    ancho_nodo = {n: max(70, ancho_texto(n, TEXTO_MIN) + 18) for n in nodos}
    por_destino = {}
    for arista in sorted(aristas, key=lambda a: (not a.get("marcada"), a["u"], a["v"])):
        (x1, y1), (x2, y2) = posiciones[arista["u"]], posiciones[arista["v"]]
        clase = "arista marcada" if arista.get("marcada") else ("arista atenuada" if arista.get("atenuada") else "arista")
        if y2 > y1:
            ya, yb = y1 + medio_alto, y2 - medio_alto - 8
        elif y2 < y1:
            ya, yb = y1 - medio_alto, y2 + medio_alto + 8
        else:
            ya, yb = y1, y2
            x1 += math.copysign(ancho_nodo[arista["u"]] / 2, x2 - x1)
            x2 -= math.copysign(ancho_nodo[arista["v"]] / 2 + 8, x2 - x1)
        if y2 != y1:
            control = (ya + yb) / 2
            d = f"M{x1:.1f},{ya:.1f} C{x1:.1f},{control:.1f} {x2:.1f},{control:.1f} {x2:.1f},{yb:.1f}"
        else:
            d = f"M{x1:.1f},{ya:.1f} L{x2:.1f},{yb:.1f}"
        lienzo.ruta(d, clase, arista.get("pista"))
        direccion = 1 if yb >= ya else -1
        if y2 != y1:
            punta = [(x2 - 6, yb), (x2 + 6, yb), (x2, yb + 8 * direccion)]
        else:
            s = 1 if x2 > x1 else -1
            punta = [(x2, yb - 6), (x2, yb + 6), (x2 + 8 * s, yb)]
        lienzo.poligono(punta, "punta marcada" if arista.get("marcada") else "punta")
        if arista.get("marcada") and arista.get("etiqueta"):
            por_destino.setdefault(arista["v"], []).append(arista["etiqueta"])
    for n in nodos:
        x, y = posiciones[n]
        w = ancho_nodo[n]
        lienzo.rect(x - w / 2, y - medio_alto, w, 2 * medio_alto, "nodo marcado" if n in nodos_marcados else "nodo")
        lienzo.texto(x, y + 6, n, "negrita" if n in nodos_marcados else None, "middle", TEXTO_MIN)
        for i, etiqueta in enumerate(por_destino.get(n, [])):
            lienzo.texto(x, y + medio_alto + 22 + 20 * i, etiqueta, "t-trat", "middle", TEXTO_MIN)
    return lienzo


# ---------------------------------------------------------------- exportación


def escribir_svg(lienzo, ruta, pdf=True):
    """Escribe el SVG independiente y, si ``rsvg-convert`` está instalado, el PDF vectorial al lado.

    Devuelve la lista de rutas escritas. Sin ``rsvg-convert`` solo queda el SVG.
    """
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(lienzo.svg(independiente=True), encoding="utf-8")
    escritas = [ruta]
    conversor = shutil.which("rsvg-convert")
    if pdf and conversor:
        destino = ruta.with_suffix(".pdf")
        subprocess.run([conversor, "-f", "pdf", "-o", str(destino), str(ruta)], check=True, capture_output=True)
        escritas.append(destino)
    return escritas
