"""Figuras de una campaña con bloques pareados, desde el registro del arnés, con las primitivas del visor.

    python3 -m plataforma.visor.figuras_registro ESPECIFICACION --salida DIR [--sin-pdf]

Una sola vía para las figuras del capítulo de resultados: el registro del arnés (``{meta, steps}``, el de las
campañas 2 y 3 y el de las campañas nuevas) se lee con ``comparacion.registro.Registro`` —el mismo análisis
inscrito que usa ``comparar``, con las mismas cifras que los registros de resultados publicados— y cada
figura se dibuja con ``graficos`` (directrices de ``documentacion/README.md`` §3.1, comprobadas por las
pruebas sobre el SVG). Ningún dato de un caso vive aquí: los registros, los servicios, las métricas y los
rótulos los da una especificación JSON (``plataforma/figuras-registro`` 1.0.0), como los manifiestos del visor.

Tipos de figura:

- ``cpu_por_unidad``: CPU por unidad funcional de cada grupo de servicios (barras desde cero, mediana de los
  bloques del brazo «antes» y de cada brazo «después»), con el cambio relativo de Hodges–Lehmann y su
  intervalo junto a la barra. Con varios registros (p. ej. una variante con intermediario y otra nativa) la
  referencia es la del primero; si la de otro registro difiere más de ``tolerancia_referencia``, se dibuja
  también, junto a su tratamiento, en lugar de compartir una barra que lo representaría mal;
- ``efectos``: cambio relativo por métrica y nivel, el estimador con su intervalo alrededor de cero
  (gráfico de bosque); sin intervalo, el punto hueco y el texto lo dice;
- ``bloques``: el cambio relativo de cada bloque pareado de una métrica, por nivel, con el estimador;
- ``balance``: cambio relativo del CPU por unidad funcional de cada servicio en un nivel, barras divergentes
  con la banda de tolerancia del balance.

El título de cada figura enuncia el resultado con sus cifras (el «entonces qué»); ``desc`` lo detalla.
"""

import argparse
import json
import statistics
import sys
from pathlib import Path

from . import _importar
from . import graficos as g

ESQUEMA = "plataforma/figuras-registro"
VERSION = "1.0.0"
TIPOS = ("cpu_por_unidad", "efectos", "bloques", "balance")
TOLERANCIA_REFERENCIA = 0.005
TOLERANCIA_BALANCE = 0.01

num = g.numero


class ErrorDeEspecificacion(ValueError):
    pass


# ---------------------------------------------------------------- lectura


def _registro_cls():
    return _importar.modulo("comparacion.registro").Registro


def cargar(ruta):
    """(especificación, raíz) de un archivo ``plataforma/figuras-registro``."""
    ruta = Path(ruta)
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    if datos.get("esquema") != ESQUEMA:
        raise ErrorDeEspecificacion(f"{ruta}: se espera el esquema {ESQUEMA}")
    if str(datos.get("version", "")).split(".")[0] != VERSION.split(".")[0]:
        raise ErrorDeEspecificacion(f"{ruta}: versión {datos.get('version')!r} desconocida")
    for i, figura in enumerate(datos.get("figuras") or []):
        if figura.get("tipo") not in TIPOS:
            raise ErrorDeEspecificacion(f"{ruta}: figuras[{i}].tipo debe ser uno de {', '.join(TIPOS)}")
    return datos, (ruta.parent / datos.get("raiz", ".")).resolve()


class Fuente:
    """Un registro con sus brazos y su estimador, abierto una vez."""

    _abiertos = {}

    def __init__(self, raiz, entrada, estimador):
        clave = (str((raiz / entrada["registro"]).resolve()), entrada.get("antes", "A"), entrada.get("despues", "B"))
        if clave not in Fuente._abiertos:
            Fuente._abiertos[clave] = _registro_cls()(clave[0], clave[1], clave[2])
        self.registro = Fuente._abiertos[clave]
        self.estimador = entrada.get("estimador") or estimador

    def funcion(self, metrica):
        """Valor por ventana de una métrica de la especificación: ``{"servicios": [...]}`` o ``{"campana": clave}``."""
        if "servicios" in metrica:
            return self.registro.cpu(metrica["servicios"])
        if "campana" in metrica:
            return self.registro.de_campana(metrica["campana"])
        raise ErrorDeEspecificacion(f"métrica sin «servicios» ni «campana»: {metrica}")

    def bloques(self, metrica, nivel):
        return self.registro.diferencias(self.funcion(metrica)).get(nivel) or []

    def resumen(self, metrica, nivel):
        filas = self.bloques(metrica, nivel)
        return self.registro.resumen_pareado(filas, self.estimador) if filas else None


# ---------------------------------------------------------------- textos


def cambio(resumen):
    """«−4,2 % [−5,0; −3,4]», o «+2,7 % (sin IC)» si el intervalo no existe con tan pocos bloques."""
    if resumen is None or resumen["relativo"] is None:
        return "sin dato"
    texto = num(resumen["relativo"] * 100, 1, True) + " %"
    ic = resumen.get("ic95_relativo")
    if not ic:
        return texto + " (sin IC)"
    return f"{texto} [{num(ic[0] * 100, 1, True)}; {num(ic[1] * 100, 1, True)}]"


def _nivel(espec, nivel):
    return f"{nivel} {espec.get('nombre_nivel', '')}".strip()


def _sentido(resumen):
    """«baja», «sube» o «no cambia de forma detectable» (intervalo que excluye el cero)."""
    ic = resumen.get("ic95_relativo") if resumen else None
    if not ic or ic[0] <= 0 <= ic[1]:
        return "no cambia de forma detectable"
    return "baja" if ic[1] < 0 else "sube"


# ---------------------------------------------------------------- figuras


def cpu_por_unidad(espec, raiz):
    """Barras desde cero del CPU por unidad funcional de cada grupo, referencia y tratamientos."""
    nivel = espec["nivel"]
    escala = espec.get("factor_unidad", 1000)
    unidad = espec.get("unidad", "ms·núcleo por unidad funcional")
    fuentes = [(Fuente(raiz, b, espec.get("estimador", "razon_logaritmica")), b) for b in espec["brazos"]]
    filas, brechas, desc = [], [], []
    for k, grupo in enumerate(espec["grupos"]):
        series = []
        referencia = None
        for i, (fuente, brazo) in enumerate(fuentes):
            bloques = fuente.bloques(grupo, nivel)
            if not bloques:
                raise ErrorDeEspecificacion(f"{grupo['etiqueta']}: sin bloques completos en el nivel {nivel} de {brazo['registro']}")
            ref = statistics.median(b["a"] for b in bloques) * escala
            trat = statistics.median(b["b"] for b in bloques) * escala
            resumen = fuente.resumen(grupo, nivel)
            if i == 0:
                referencia = ref
                series.append({"valor": ref, "clase": "ref", "texto": f"{num(ref, 2)}" + (f" · {espec.get('etiqueta_referencia', 'referencia')}" if k == 0 else ""),
                               "pista": f"{espec.get('etiqueta_referencia', 'referencia')}: mediana de {len(bloques)} bloques"})
            else:
                brecha = abs(ref - referencia) / referencia
                brechas.append(brecha)
                if brecha > espec.get("tolerancia_referencia", TOLERANCIA_REFERENCIA):
                    series.append({"valor": ref, "clase": "ref", "texto": f"{num(ref, 2)}" + (f" · referencia de {brazo['etiqueta']}" if k == 0 else "")})
            etiqueta = brazo["etiqueta"]
            texto = f"{num(trat, 2)} · " + (f"{etiqueta}: " if k == 0 else "") + cambio(resumen)
            series.append({"valor": trat, "clase": brazo.get("clase", "trat"), "texto": texto,
                           "pista": f"{etiqueta}: mediana de {len(bloques)} bloques; cambio frente a su referencia {cambio(resumen)}"})
            desc.append(f"{grupo['etiqueta']}, {etiqueta}: {cambio(resumen)}")
        filas.append({"etiqueta": grupo["etiqueta"], "series": series, "negrita": bool(grupo.get("principal"))})
    principal = next((gr for gr in espec["grupos"] if gr.get("principal")), espec["grupos"][-1])
    fuente0, brazo0 = fuentes[0]
    r0 = fuente0.resumen(principal, nivel)
    titulo = (f"{brazo0['etiqueta']}: el CPU por {espec.get('unidad_funcional', 'unidad funcional')} de {principal['etiqueta']} "
              f"{_sentido(r0)} ({cambio(r0)}) a {_nivel(espec, nivel)}")
    nota = None
    if brechas:
        nota = (f"Referencia de {brazo0['etiqueta']}; la de los demás registros difiere a lo sumo un "
                f"{num(max(brechas) * 100, 1)} %")
    lienzo = g.barras(titulo, "Mediana de los bloques pareados de cada brazo; cambio relativo de Hodges–Lehmann con su IC 95 % frente a la referencia de su propio registro. "
                      + "; ".join(desc) + ".", filas, unidad, formato=lambda v: num(v, 2), x_etiquetas=200, ancho_valor=380, nota=nota)
    return lienzo


def efectos(espec, raiz):
    """Bosque del cambio relativo por métrica y nivel."""
    fuente = Fuente(raiz, espec, espec.get("estimador", "razon_logaritmica"))
    filas, resumenes = [], {}
    for metrica in espec["metricas"]:
        for nivel in espec["niveles"]:
            r = fuente.resumen(metrica, nivel)
            if r is None:
                continue
            resumenes[(metrica["etiqueta"], nivel)] = r
            ic = tuple(r["ic95_relativo"]) if r.get("ic95_relativo") else None
            filas.append({
                "etiqueta": f"{metrica['etiqueta']}, {nivel} {espec.get('nivel_corto', '')}".strip(),
                "valor": r["relativo"], "ic": ic, "clase": "trat" if r["relativo"] < 0 else "sube",
                "texto": cambio(r), "negrita": bool(metrica.get("principal")),
                "pista": f"{metrica['etiqueta']} a {_nivel(espec, nivel)}: {r['n']} bloques, p = {num(r['p'], 4) if r.get('p') is not None else '—'}",
            })
    if not filas:
        raise ErrorDeEspecificacion(f"{espec['id']}: ninguna métrica con bloques completos")
    principal = next((m for m in espec["metricas"] if m.get("principal")), espec["metricas"][0])
    partes = [f"{cambio(resumenes[(principal['etiqueta'], n)])} a {_nivel(espec, n)}" for n in espec["niveles"] if (principal["etiqueta"], n) in resumenes]
    titulo = f"{espec.get('etiqueta', 'Tratamiento')}: {principal['etiqueta']} cambia {' y '.join(partes)}"
    desc = ("Estimador de Hodges–Lehmann del cambio relativo después − antes por métrica y nivel, con su IC 95 %; "
            "verde, baja; ámbar, sube; punto hueco, sin intervalo (pocos bloques).")
    return g.bosque(titulo, desc, filas, "cambio relativo, %", x_etiquetas=330, ancho_valor=250)


def bloques(espec, raiz):
    """Cambio relativo de cada bloque pareado de una métrica, por nivel, con el estimador."""
    fuente = Fuente(raiz, espec, espec.get("estimador", "razon_logaritmica"))
    metrica = espec["metrica"]
    grupos, textos = [], []
    for nivel in espec["niveles"]:
        filas = fuente.bloques(metrica, nivel)
        if not filas:
            continue
        r = fuente.resumen(metrica, nivel)
        puntos = [{"valor": (f["b"] / f["a"] - 1) * 100, "clase": "trat" if f["b"] < f["a"] else "sube", "pista": f"bloque {f['block']}"} for f in filas]
        grupos.append({"etiqueta": _nivel(espec, nivel), "puntos": puntos, "marca": r["relativo"] * 100 if r else None})
        bajan = sum(1 for f in filas if f["b"] < f["a"])
        textos.append(f"{bajan} de {len(filas)} bloques bajan a {_nivel(espec, nivel)}")
    if not grupos:
        raise ErrorDeEspecificacion(f"{espec['id']}: sin bloques completos")
    titulo = f"{espec.get('etiqueta', 'Tratamiento')}, {metrica['etiqueta']}: {'; '.join(textos)}"
    desc = "Un punto por bloque pareado: cambio relativo después/antes − 1; la raya es el estimador de Hodges–Lehmann del nivel."
    return g.puntos_por_grupo(titulo, desc, grupos, "cambio relativo por bloque, %", referencia="HL", x_etiquetas=190)


def balance(espec, raiz):
    """Cambio relativo del CPU por unidad funcional de cada servicio en un nivel (barras divergentes)."""
    fuente = Fuente(raiz, espec, espec.get("estimador", "razon_logaritmica"))
    nivel = espec["nivel"]
    tolerancia = espec.get("tolerancia", TOLERANCIA_BALANCE)
    afectados = set(espec.get("afectados") or [])
    filas = []
    for servicio in fuente.registro.servicios():
        datos = fuente.registro.diferencias(fuente.registro.cpu([servicio])).get(nivel)
        r = fuente.registro.resumen_pareado(datos, "diferencia") if datos else None
        valor = None if r is None else r["relativo"]
        clase = "ref" if valor is None or abs(valor) <= tolerancia else ("trat" if valor < 0 else "sube")
        filas.append({"etiqueta": servicio, "valor": valor, "clase": clase, "negrita": servicio in afectados})
    filas.sort(key=lambda f: (f["valor"] is None, f["valor"] if f["valor"] is not None else 0))
    fuera = [f for f in filas if f["valor"] is not None and abs(f["valor"]) > tolerancia]
    bajan = [f["etiqueta"] for f in fuera if f["valor"] < 0]
    suben = [f["etiqueta"] for f in fuera if f["valor"] > 0]
    titulo = (f"{espec.get('etiqueta', 'Tratamiento')} a {_nivel(espec, nivel)}: {len(bajan)} servicio{'s' if len(bajan) != 1 else ''} "
              f"baja{'n' if len(bajan) != 1 else ''} y {len(suben)} sube{'n' if len(suben) != 1 else ''} más de un {num(tolerancia * 100, 0)} %")
    desc = ("Cambio relativo de Hodges–Lehmann del CPU por unidad funcional de cada servicio (diferencias por bloque); "
            f"banda: tolerancia del balance (±{num(tolerancia * 100, 0)} %), dentro de ella en gris; en negrita, los servicios afectados.")
    return g.divergentes(titulo, desc, filas, "cambio relativo, %", tolerancia=tolerancia)


CONSTRUCTORES = {"cpu_por_unidad": cpu_por_unidad, "efectos": efectos, "bloques": bloques, "balance": balance}


def construir(ruta):
    """{id: Lienzo} de todas las figuras de una especificación, en su orden."""
    espec, raiz = cargar(ruta)
    return {f["id"]: CONSTRUCTORES[f["tipo"]](f, raiz) for f in espec["figuras"]}


def escribir(ruta, destino, pdf=True):
    """Escribe cada figura como SVG (y PDF si ``rsvg-convert`` está instalado); devuelve las rutas."""
    escritas = []
    for nombre, lienzo in construir(ruta).items():
        escritas += g.escribir_svg(lienzo, Path(destino) / f"{nombre}.svg", pdf=pdf)
    return escritas


def main(argv=None):
    parser = argparse.ArgumentParser(prog="plataforma.visor.figuras_registro", description=__doc__.splitlines()[0])
    parser.add_argument("especificacion", help="Especificación plataforma/figuras-registro (JSON).")
    parser.add_argument("--salida", required=True, help="Carpeta en la que se escriben las figuras.")
    parser.add_argument("--sin-pdf", action="store_true", help="No convierte a PDF.")
    args = parser.parse_args(argv)
    try:
        escritas = escribir(args.especificacion, args.salida, pdf=not args.sin_pdf)
    except (ErrorDeEspecificacion, OSError, ValueError) as exc:
        print(f"Entrada rechazada: {exc}", file=sys.stderr)
        return 2
    for ruta in escritas:
        print(ruta)
    return 0


if __name__ == "__main__":
    sys.exit(main())
