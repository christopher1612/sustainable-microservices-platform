"""Visor: manifiesto y huellas, determinismo, vistas, HTML autocontenido, directrices de figuras y ausencia de
datos de los casos en el código.

Los casos reales (Sock Shop y Online Boutique) y el sintético mínimo están en ``plataforma/visor/casos/``.
"""

import html.parser
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from plataforma.visor import casos, figuras, generar, graficos

ROOT = Path(__file__).resolve().parents[1]
VISOR = ROOT / "plataforma" / "visor"
CASOS = VISOR / "casos"
REALES = ("sock-shop", "online-boutique")
MINIMO = CASOS / "minimo.json"
INSTANTANEA = VISOR / "instantaneas" / "minimo.html"
VISTAS = ("resumen", "grafo", "reglas", "por-que-no", "prioridad", "antes-despues", "campanas", "sensibilidad", "trazabilidad")
NS = "{http://www.w3.org/2000/svg}"
LIMITE_BYTES = 1_000_000

_generados = {}


def pagina(nombre):
    """HTML (y Fuentes) de un caso, generado una vez por proceso de pruebas."""
    if nombre not in _generados:
        caso = casos.cargar(CASOS / f"{nombre}.json")
        _generados[nombre] = (caso, *generar.html(caso))
    return _generados[nombre]


def _svgs(texto):
    return re.findall(r"<svg\b.*?</svg>", texto, re.S)


# ---------------------------------------------------------------- manifiesto y huellas


class ManifiestoTests(unittest.TestCase):
    def test_los_manifiestos_versionados_cargan_con_sus_huellas(self):
        for nombre in REALES + ("minimo",):
            with self.subTest(caso=nombre):
                caso = casos.cargar(CASOS / f"{nombre}.json")
                self.assertTrue(caso.documentos)
                for doc in caso.documentos:
                    self.assertEqual(doc.sha256, casos.sha256(doc.ruta_absoluta))

    def test_sock_shop_trae_todos_los_tipos(self):
        caso = casos.cargar(CASOS / "sock-shop.json")
        self.assertEqual({d.tipo for d in caso.documentos}, set(casos.TIPOS))

    def _copia_minimo(self, carpeta):
        destino = Path(carpeta) / "casos"
        shutil.copytree(CASOS / "minimo", destino / "minimo")
        shutil.copy(MINIMO, destino / "minimo.json")
        return destino / "minimo.json"

    def test_una_huella_que_no_coincide_falla_con_mensaje_claro(self):
        with tempfile.TemporaryDirectory() as carpeta:
            manifiesto = self._copia_minimo(carpeta)
            sens = manifiesto.parent / "minimo" / "sensibilidad.json"
            sens.write_text(sens.read_text(encoding="utf-8") + " ", encoding="utf-8")
            with self.assertRaises(casos.ErrorDeCaso) as ctx:
                casos.cargar(manifiesto)
            mensaje = str(ctx.exception)
            self.assertIn("sensibilidad", mensaje)
            self.assertIn("huella SHA-256 no coincide", mensaje)
            self.assertEqual(casos.actualizar_huellas(manifiesto), ["sensibilidad"])
            casos.cargar(manifiesto)

    def test_documento_ausente_o_de_otro_tipo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            manifiesto = self._copia_minimo(carpeta)
            datos = json.loads(manifiesto.read_text(encoding="utf-8"))
            datos["documentos"][0]["tipo"] = "informe"
            manifiesto.write_text(json.dumps(datos), encoding="utf-8")
            with self.assertRaises(casos.ErrorDeCaso) as ctx:
                casos.cargar(manifiesto)
            self.assertIn("no es un informe de diagnóstico válido", str(ctx.exception))
            datos["documentos"][0]["tipo"] = "catalogo"
            manifiesto.write_text(json.dumps(datos), encoding="utf-8")
            (manifiesto.parent / "minimo" / "antes.json").unlink()
            with self.assertRaises(casos.ErrorDeCaso) as ctx:
                casos.cargar(manifiesto)
            self.assertIn("no existe", str(ctx.exception))

    def test_forma_del_manifiesto(self):
        base = json.loads(MINIMO.read_text(encoding="utf-8"))
        malos = {
            "tipo desconocido": lambda d: d["documentos"][0].update(tipo="hoja"),
            "identificador repetido": lambda d: d["documentos"][1].update(id="catalogo"),
            "remite a «nada»": lambda d: d["documentos"][4].update(registro="nada"),
            "es de tipo informe, no registro_campana": lambda d: d["documentos"][4].update(registro="antes"),
            "64 cifras hexadecimales": lambda d: d["documentos"][0].update(sha256="abc"),
            "campo desconocido": lambda d: d.update(extra=1),
            "no es un informe del caso": lambda d: d.update(principal="registro"),
            "rol desconocido": lambda d: d["documentos"][3]["metricas_ventana"][0].update(rol="otro"),
            "versión": lambda d: d.update(version="2.0.0"),
        }
        for esperado, cambio in malos.items():
            with self.subTest(esperado=esperado):
                datos = json.loads(json.dumps(base))
                cambio(datos)
                with self.assertRaises(casos.ErrorDeCaso) as ctx:
                    casos.comprobar_forma(datos, "m.json")
                self.assertIn(esperado, str(ctx.exception))


# ---------------------------------------------------------------- generación


class GeneracionTests(unittest.TestCase):
    def test_determinista(self):
        caso = casos.cargar(MINIMO)
        uno = generar.html(caso)[0]
        dos = generar.html(casos.cargar(MINIMO))[0]
        self.assertEqual(uno, dos)

    def test_determinista_entre_procesos(self):
        with tempfile.TemporaryDirectory() as carpeta:
            salidas = []
            for i in range(2):
                salida = Path(carpeta) / f"{i}.html"
                r = subprocess.run([sys.executable, "-m", "plataforma", "visor", str(MINIMO), "--salida", str(salida)],
                                   cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                salidas.append(salida.read_bytes())
            self.assertEqual(salidas[0], salidas[1])

    def test_instantanea_del_caso_minimo(self):
        actual = generar.html(casos.cargar(MINIMO))[0]
        self.assertEqual(INSTANTANEA.read_text(encoding="utf-8"), actual,
                         "el HTML del caso mínimo cambió: regenere plataforma/visor/instantaneas/minimo.html si el cambio es el esperado")

    def test_cada_vista_existe_y_tiene_contenido(self):
        for nombre in REALES + ("minimo",):
            texto = pagina(nombre)[1]
            for vista in VISTAS:
                with self.subTest(caso=nombre, vista=vista):
                    m = re.search(rf'<section class="vista" id="{vista}">(.*?)(?=<section class="vista"|</main>)', texto, re.S)
                    self.assertIsNotNone(m)
                    self.assertGreater(len(re.sub(r"<[^>]+>", "", m.group(1)).strip()), 40)

    def test_vistas_del_caso_minimo(self):
        texto = pagina("minimo")[1]
        for fragmento in ("Alternativas para", "1. Transformación", "2. Predicado", "3. Compromisos", "4. Alcance metrológico",
                          "Guardas (bloquean", "Requisitos (datos", "Reglas evaluadas que no se emiten", "Abstenciones: el dato que falta",
                          "Postcondición estructural", "Lazo cerrado", "Guardas de la comparación", "Veredicto",
                          "Validez de las ventanas", "Ventanas inválidas y su motivo", "swap: pswpout +700", "Potencia del paquete",
                          "Productividad", "Energía del paquete por UF", "línea base k/n", "Huella del catálogo usada"):
            with self.subTest(fragmento=fragmento):
                self.assertIn(fragmento, texto)

    def test_prioridad_energia_y_carbono_del_caso_real(self):
        texto = pagina("sock-shop")[1]
        for fragmento in ("Energía y carbono por unidad funcional", "Carbono operacional", "Sensibilidad al factor de emisión",
                          "modelada", "Clase metrológica"):
            self.assertIn(fragmento, texto)

    def test_cifras_de_los_documentos_reales(self):
        """Las cifras inscritas aparecen tal como las da el documento de comparación."""
        texto = pagina("sock-shop")[1]
        caso = pagina("sock-shop")[0]
        comp = next(d for d in caso.de_tipo("comparacion") if d.meta.get("registro"))
        principal = comp.datos["efecto"]["metrica_principal"]
        for m in comp.datos["efecto"]["metricas"]:
            if m["id"] == principal:
                self.assertIn(graficos.porcentaje(m["relativo"]), texto)

    def test_cada_cifra_enlaza_con_un_documento_del_caso(self):
        for nombre in REALES + ("minimo",):
            caso, texto, _ = pagina(nombre)
            ids = {d.id for d in caso.documentos}
            enlaces = re.findall(r'<a class="c" href="#doc-([^"]+)" title="([^"]*)">', texto)
            self.assertTrue(enlaces)
            with self.subTest(caso=nombre):
                self.assertTrue({d for d, _ in enlaces} <= ids)
                self.assertTrue(all(t.startswith("/") for _, t in enlaces))
                for id_ in {d for d, _ in enlaces}:
                    self.assertIn(f'id="doc-{id_}"', texto)

    def test_tamano_razonable(self):
        for nombre in REALES + ("minimo",):
            with self.subTest(caso=nombre):
                self.assertLess(len(pagina(nombre)[1].encode("utf-8")), LIMITE_BYTES)


# ---------------------------------------------------------------- HTML


class _Comprobador(html.parser.HTMLParser):
    VACIOS = {"meta", "br", "img", "input", "link", "hr", "col", "source", "wbr", "area", "base", "embed", "param", "track"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pila, self.errores, self.ids, self.externos = [], [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        for clave in ("src", "href", "xlink:href", "action"):
            valor = a.get(clave) or ""
            if re.match(r"^(https?:)?//", valor) or valor.startswith("data:") and clave == "src":
                self.externos.append(valor)
        if tag not in self.VACIOS:
            self.pila.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VACIOS and self.pila and self.pila[-1] == tag:
            self.pila.pop()

    def handle_endtag(self, tag):
        if tag in self.VACIOS:
            return
        if not self.pila or self.pila[-1] != tag:
            self.errores.append(f"cierre </{tag}> con la pila {self.pila[-3:]}")
            if tag in self.pila:
                while self.pila and self.pila.pop() != tag:
                    pass
            return
        self.pila.pop()


class HtmlTests(unittest.TestCase):
    def test_bien_formado_autocontenido_y_con_anclas_unicas(self):
        for nombre in REALES + ("minimo",):
            texto = pagina(nombre)[1]
            with self.subTest(caso=nombre):
                c = _Comprobador()
                c.feed(texto)
                c.close()
                self.assertEqual(c.errores, [])
                self.assertEqual(c.pila, [])
                self.assertEqual(c.externos, [])
                self.assertEqual(len(c.ids), len(set(c.ids)), [i for i in c.ids if c.ids.count(i) > 1][:5])
                self.assertIn('<html lang="es">', texto)
                self.assertNotRegex(texto, r"@import|url\(|<link\b|<script\s+src|<iframe")
                for svg in _svgs(texto):
                    ET.fromstring(svg)

    def test_legible_sin_javascript(self):
        """Sin JavaScript ninguna vista se oculta: el CSS solo oculta bajo la clase que pone el script."""
        texto = pagina("minimo")[1]
        css = re.search(r"<style>(.*?)</style>", texto, re.S).group(1)
        for regla in re.findall(r"([^{}]*)\{[^}]*display:\s*none", css):
            if "@media print" in regla:
                continue
            self.assertTrue(regla.strip().startswith(".js") or "nav.pestanas" in regla or "details" in regla, regla)


# ---------------------------------------------------------------- directrices de figuras (README §3.1)


def _figuras_de_prueba():
    """Todas las figuras de los tres casos, como SVG independiente (el del manuscrito)."""
    salida = []
    for nombre in REALES + ("minimo",):
        with tempfile.TemporaryDirectory() as carpeta:
            for ruta in generar.figuras(CASOS / f"{nombre}.json", carpeta, pdf=False):
                if ruta.suffix == ".svg":
                    salida.append((f"{nombre}/{ruta.name}", ruta.read_text(encoding="utf-8")))
    return salida


class DirectricesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.figuras = _figuras_de_prueba()

    def _arbol(self, texto):
        return ET.fromstring(texto.split("?>", 1)[1] if texto.startswith("<?xml") else texto)

    def test_hay_figuras_de_cada_familia(self):
        nombres = " ".join(n for n, _ in self.figuras)
        for familia in ("grafo", "k-estrella", "prioridad", "hotspots", "aristas", "efectos", "balance", "bloques", "validez", "ventanas",
                        "sensibilidad", "linea-base-k"):
            self.assertIn(familia, nombres)

    def test_titulo_desc_y_tamano_fisico(self):
        for nombre, texto in self.figuras:
            with self.subTest(figura=nombre):
                raiz = self._arbol(texto)
                self.assertTrue((raiz.findtext(f"{NS}title") or "").strip())
                self.assertTrue((raiz.findtext(f"{NS}desc") or "").strip())
                self.assertTrue(raiz.get("width").endswith("mm"))

    def test_tamano_minimo_de_letra(self):
        """7 pt a tamaño de impresión: font-size × (ancho en mm / ancho del viewBox) ≥ 2,47 mm."""
        for nombre, texto in self.figuras:
            raiz = self._arbol(texto)
            ancho_mm = float(raiz.get("width")[:-2])
            ancho_vb = float(raiz.get("viewBox").split()[2])
            for t in raiz.iter(f"{NS}text"):
                with self.subTest(figura=nombre, texto="".join(t.itertext())[:30]):
                    tam = float(t.get("font-size"))
                    self.assertGreaterEqual(tam * ancho_mm / ancho_vb / 0.3528, 7.0)

    def test_barras_desde_cero(self):
        for nombre, texto in self.figuras:
            raiz = self._arbol(texto)
            ceros = [float(l.get("x1")) for l in raiz.iter(f"{NS}line") if (l.get("class") or "").split()[0] == "cero"]
            for r in raiz.iter(f"{NS}rect"):
                if (r.get("class") or "").split()[0] != "barra":
                    continue
                with self.subTest(figura=nombre):
                    x, w = float(r.get("x")), float(r.get("width"))
                    self.assertTrue(any(abs(x - c) < 0.11 or abs(x + w - c) < 0.11 for c in ceros), (x, w, ceros))
                    self.assertAlmostEqual(float(r.get("data-cero")), x if abs(x - float(r.get("data-cero"))) < 0.11 else x + w, delta=0.11)

    def test_sin_leyenda_en_caja_ni_rejilla(self):
        for nombre, texto in self.figuras:
            raiz = self._arbol(texto)
            with self.subTest(figura=nombre):
                self.assertNotRegex(texto.lower(), r"leyenda|legend")
                for r in raiz.iter(f"{NS}rect"):
                    clase = (r.get("class") or "").split()
                    self.assertIn(clase[0], graficos.RECTANGULOS_PERMITIDOS)
                    self.assertIsNone(r.get("stroke"))
                for l in raiz.iter(f"{NS}line"):
                    self.assertIn((l.get("class") or "").split()[0], graficos.LINEAS_PERMITIDAS)
                # Una rejilla serían líneas paralelas a lo largo del panel sin significado: no hay clase para ellas
                # y los ejes de un panel son uno por dirección.
                ejes = [l for l in raiz.iter(f"{NS}line") if l.get("class") == "eje" and abs(float(l.get("x2")) - float(l.get("x1"))) > 200]
                self.assertLessEqual(len(ejes), 1)

    def test_ejes_rotulados_con_unidad(self):
        for nombre, texto in self.figuras:
            raiz = self._arbol(texto)
            for g in raiz.iter(f"{NS}g"):
                if g.get("class") != "eje-x":
                    continue
                titulos = ["".join(t.itertext()) for t in g.iter(f"{NS}text") if "eje-titulo" in (t.get("class") or "")]
                with self.subTest(figura=nombre):
                    self.assertTrue(titulos and re.search(r"\(.+\)", titulos[0]), titulos)

    def test_colores_de_la_paleta(self):
        permitidos = set(graficos.PALETA_CLARA.values())
        for nombre, texto in self.figuras:
            with self.subTest(figura=nombre):
                self.assertTrue(set(re.findall(r"#[0-9a-fA-F]{6}", texto)) <= permitidos)

    def test_el_visor_usa_las_mismas_figuras(self):
        """El SVG en línea del visor y el del manuscrito salen del mismo lienzo: mismo dibujo, distinto estilo."""
        caso = casos.cargar(MINIMO)
        lienzo = figuras.grafo_diagnostico(caso.por_id("antes").datos, caso.por_id("antes").etiqueta)
        en_linea, archivo = lienzo.svg(), lienzo.svg(independiente=True)
        cuerpo = lambda s: re.findall(r"<(?:text|rect|line|path|circle|polygon)\b[^>]*>", s)
        self.assertEqual([c for c in cuerpo(en_linea)], [c for c in cuerpo(archivo) if 'class="fondo"' not in c])
        self.assertIn(en_linea.split(">", 1)[1].split("</svg>")[0].strip()[:60], generar.html(caso)[0])

    def test_pdf_con_rsvg_convert(self):
        if not shutil.which("rsvg-convert"):
            self.skipTest("rsvg-convert no está instalado")
        with tempfile.TemporaryDirectory() as carpeta:
            caso = casos.cargar(MINIMO)
            escritas = graficos.escribir_svg(figuras.grafo_diagnostico(caso.por_id("antes").datos, "x"), Path(carpeta) / "g.svg")
            self.assertEqual([p.suffix for p in escritas], [".svg", ".pdf"])
            self.assertTrue(escritas[1].read_bytes().startswith(b"%PDF"))


# ---------------------------------------------------------------- sin datos de los casos en el código


def _codigo_del_visor():
    archivos = [p for p in VISOR.rglob("*") if p.is_file() and p.suffix in (".py", ".css", ".js")
                and "casos" not in p.relative_to(VISOR).parts and "__pycache__" not in p.parts]
    return {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in archivos}


def _datos_de_los_casos():
    """Nombres de servicios, operaciones y sistemas, y cifras publicadas, de todos los casos."""
    nombres, cifras = set(), set()
    for manifiesto in sorted(CASOS.glob("*.json")):
        caso = casos.cargar(manifiesto)
        nombres.update({caso.nombre, caso.sistema.get("aplicacion") or "", caso.sistema.get("espacio_de_nombres") or ""})
        for doc in caso.documentos:
            d = doc.datos
            if doc.tipo == "informe":
                for a in d.get("aristas") or []:
                    nombres.update({a["u"], a["v"]})
                nombres.update(o["id"] for o in d.get("operaciones") or [])
            if doc.tipo == "comparacion":
                for b in (d.get("efecto") or {}).get("balance") or []:
                    nombres.update(b.get("servicios") or {})
                for m in (d.get("efecto") or {}).get("metricas") or []:
                    if m.get("relativo") is not None:
                        cifras.add(f"{abs(m['relativo']) * 100:.1f}")
            if doc.tipo == "observacion":
                nombres.update(i["servicio"] for i in (d.get("sistema") or {}).get("imagenes") or [])
    nombres = {n for n in nombres if n and len(n) >= 4}
    # Cifras con dos cifras enteras: las de una cifra («1.5», «3.1») son demasiado comunes en estilos y
    # referencias de secciones para que su presencia indique un dato del caso.
    return nombres, {c for c in cifras if float(c) >= 10}


class SinDatosDeCasosTests(unittest.TestCase):
    def test_el_codigo_no_contiene_nombres_ni_cifras_de_los_casos(self):
        codigo = _codigo_del_visor()
        self.assertTrue(any(r.endswith("vistas.py") for r in codigo))
        nombres, cifras = _datos_de_los_casos()
        self.assertGreater(len(nombres), 20)
        for ruta, texto in codigo.items():
            for nombre in sorted(nombres):
                with self.subTest(archivo=ruta, nombre=nombre):
                    self.assertIsNone(re.search(rf"(?<![\w-]){re.escape(nombre)}(?![\w-])", texto, re.I), f"{nombre} en {ruta}")
            for cifra in sorted(cifras) if not ruta.endswith(".css") else ():
                with self.subTest(archivo=ruta, cifra=cifra):
                    self.assertNotRegex(texto, rf"(?<![\d.,]){re.escape(cifra)}(?![\d])")
                    self.assertNotRegex(texto, rf"(?<![\d.,]){re.escape(cifra.replace('.', ','))}(?![\d])")


# ---------------------------------------------------------------- línea de comandos


def _visor(*args):
    return subprocess.run([sys.executable, "-m", "plataforma", "visor", *args], cwd=ROOT, capture_output=True, text=True)


class VisorLineaDeComandosTests(unittest.TestCase):
    def test_manifiesto_ausente_sale_con_2(self):
        r = _visor("no-existe.json", "--salida", "no-existe.html")
        self.assertEqual(r.returncode, 2)
        self.assertIn("no-existe.json", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_sin_salida_sale_con_2(self):
        r = _visor(str(MINIMO))
        self.assertEqual(r.returncode, 2)
        self.assertIn("--salida", r.stderr)

    def test_genera_html_y_figuras(self):
        with tempfile.TemporaryDirectory() as carpeta:
            salida = Path(carpeta) / "visor.html"
            r = _visor(str(MINIMO), "--salida", str(salida), "--figuras", str(Path(carpeta) / "fig"), "--sin-pdf")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(salida.read_text(encoding="utf-8").startswith("<!DOCTYPE html>"))
            self.assertTrue(list((Path(carpeta) / "fig").glob("minimo-*.svg")))

    def test_actualizar_huellas_sin_cambios(self):
        with tempfile.TemporaryDirectory() as carpeta:
            destino = Path(carpeta) / "casos"
            shutil.copytree(CASOS / "minimo", destino / "minimo")
            shutil.copy(MINIMO, destino / "minimo.json")
            r = _visor(str(destino / "minimo.json"), "--actualizar-huellas")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Ninguna huella cambió", r.stdout)


if __name__ == "__main__":
    unittest.main()
