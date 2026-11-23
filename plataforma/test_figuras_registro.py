"""Figuras desde el registro del arnés con las primitivas del visor (``visor/figuras_registro.py``).

Comprueba las directrices de figuras de ``documentacion/README.md`` §3.1 sobre el SVG, que las cifras de las
figuras de las campañas 2 y 3 son las de sus registros de resultados publicados, y que la misma vía sirve
para un registro con la forma del arnés nuevo (plan con brazos y niveles, como S4).
"""

import contextlib
import io
import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from plataforma.comparacion.apoyo_pruebas import registro_plan
from plataforma.visor import figuras_registro as fr
from plataforma.visor import graficos

RAIZ = Path(__file__).resolve().parents[1]
ESPEC = RAIZ / "plataforma" / "visor" / "casos" / "campanas-r2" / "figuras.json"
SOLUCION = RAIZ / "documentacion" / "solucion"
NS = "{http://www.w3.org/2000/svg}"
# Métrica de la especificación -> clave en campana{2,3}Resultados.json.
CLAVES = {
    "CPU de orders": "cpu_orders", "CPU de user": "cpu_user", "CPU de user-db": "cpu_user_db", "CPU de orders + user": "cpu_pair",
    "CPU del namespace": "cpu_namespace", "RAPL package": "rapl_package", "RAPL dram": "rapl_dram",
    "Latencia p50 de pedido": "order_latency_p50_s", "Latencia p95 de pedido": "order_latency_p95_s",
}


def comprobar_directrices(caso, nombre, texto):
    """Las mismas comprobaciones que ``test_visor.DirectricesTests``, sobre un SVG independiente."""
    raiz = ET.fromstring(texto.split("?>", 1)[1] if texto.startswith("<?xml") else texto)
    caso.assertTrue((raiz.findtext(f"{NS}title") or "").strip(), nombre)
    caso.assertTrue((raiz.findtext(f"{NS}desc") or "").strip(), nombre)
    caso.assertTrue(raiz.get("width").endswith("mm"))
    ancho_mm, ancho_vb = float(raiz.get("width")[:-2]), float(raiz.get("viewBox").split()[2])
    for t in raiz.iter(f"{NS}text"):
        caso.assertGreaterEqual(float(t.get("font-size")) * ancho_mm / ancho_vb / 0.3528, 7.0, (nombre, "".join(t.itertext())))
    ceros = [float(l.get("x1")) for l in raiz.iter(f"{NS}line") if (l.get("class") or "").split()[0] == "cero"]
    for r in raiz.iter(f"{NS}rect"):
        clase = (r.get("class") or "").split()
        caso.assertIn(clase[0], graficos.RECTANGULOS_PERMITIDOS)
        caso.assertIsNone(r.get("stroke"))
        if clase[0] == "barra":
            x, w = float(r.get("x")), float(r.get("width"))
            caso.assertTrue(any(abs(x - c) < 0.11 or abs(x + w - c) < 0.11 for c in ceros), (nombre, x, w, ceros))
    for l in raiz.iter(f"{NS}line"):
        caso.assertIn((l.get("class") or "").split()[0], graficos.LINEAS_PERMITIDAS)
    caso.assertNotRegex(texto.lower(), r"leyenda|legend")
    ejes = [g for g in raiz.iter(f"{NS}g") if g.get("class") == "eje-x"]
    caso.assertTrue(ejes, nombre)
    for g in ejes:
        titulos = ["".join(t.itertext()) for t in g.iter(f"{NS}text") if "eje-titulo" in (t.get("class") or "")]
        caso.assertTrue(titulos and re.search(r"\(.+\)", titulos[0]), (nombre, titulos))
    caso.assertTrue(set(re.findall(r"#[0-9a-fA-F]{6}", texto)) <= set(graficos.PALETA_CLARA.values()), nombre)


class CampanasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lienzos = fr.construir(ESPEC)
        cls.espec = json.loads(ESPEC.read_text(encoding="utf-8"))

    def test_directrices(self):
        self.assertEqual(list(self.lienzos), [f["id"] for f in self.espec["figuras"]])
        for nombre, lienzo in self.lienzos.items():
            with self.subTest(figura=nombre):
                comprobar_directrices(self, nombre, lienzo.svg(independiente=True))

    def test_las_cifras_son_las_de_los_registros_publicados(self):
        for figura in (f for f in self.espec["figuras"] if f["tipo"] == "efectos"):
            publicado = json.loads((SOLUCION / Path(figura["registro"]).name.replace(".json", "Resultados.json")).read_text(encoding="utf-8"))
            niveles = publicado["analisis"]["levels"]
            svg = self.lienzos[figura["id"]].svg(independiente=True)
            for metrica in figura["metricas"]:
                for nivel in figura["niveles"]:
                    fila = niveles[str(nivel)].get(CLAVES[metrica["etiqueta"]])
                    if fila is None:
                        continue
                    with self.subTest(figura=figura["id"], metrica=metrica["etiqueta"], nivel=nivel):
                        texto = fr.cambio({"relativo": fila["relative"], "ic95_relativo": fila["relative_ci95"]})
                        self.assertIn(f">{texto}</text>", svg)

    def test_cpu_por_pedido_con_dos_registros(self):
        svg = self.lienzos["cpu-por-pedido-r2"].svg(independiente=True)
        r3 = json.loads((SOLUCION / "campana3Resultados.json").read_text(encoding="utf-8"))["analisis"]["levels"]["10"]["cpu_pair"]
        r2 = json.loads((SOLUCION / "campana2Resultados.json").read_text(encoding="utf-8"))["analisis"]["levels"]["10"]["cpu_pair"]
        for fila in (r3, r2):
            self.assertIn(fr.cambio({"relativo": fila["relative"], "ic95_relativo": fila["relative_ci95"]}), svg)
        # Las dos referencias difieren menos que la tolerancia: una sola barra de referencia por grupo.
        self.assertEqual(len(re.findall(r'class="barra ref"', svg)), 3)
        self.assertIn("difiere a lo sumo un", svg)
        self.assertIn("baja (", self.lienzos["cpu-por-pedido-r2"].titulo)


class RegistroNuevoTests(unittest.TestCase):
    """Un registro con la forma del arnés nuevo (plan con brazos, un nivel con carga y uno sin carga)."""

    def test_las_cuatro_figuras_desde_un_registro_sintetico(self):
        plan = {"nombre": "x", "brazos": ["A", "B"], "niveles": [{"nombre": "L5", "tasa": 5}, {"nombre": "reposo", "sin_carga": True}],
                "pasos": [{"tipo": "bloques", "bloques": 6, "niveles": ["L5", "reposo"]}]}
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta = Path(carpeta)
            registro_plan(carpeta / "registro.json", plan, "A", "B", carga_despues={"seguimiento": 0.5, "envios": 0.8, "rabbitmq": 1.05})
            comun = {"registro": "registro.json", "antes": "A", "despues": "B", "etiqueta": "Tratamiento", "nombre_nivel": "(tasa)"}
            espec = {
                "esquema": fr.ESQUEMA, "version": fr.VERSION, "raiz": ".",
                "figuras": [
                    {"id": "cpu", "tipo": "cpu_por_unidad", "nivel": "L5", "brazos": [comun], "grupos": [
                        {"etiqueta": "consumidor", "servicios": ["seguimiento"]}, {"etiqueta": "par", "servicios": ["seguimiento", "envios"], "principal": True}]},
                    {"id": "efectos", "tipo": "efectos", **comun, "niveles": ["L5"], "metricas": [
                        {"etiqueta": "CPU del par", "servicios": ["seguimiento", "envios"], "principal": True}, {"etiqueta": "CPU del intermediario", "servicios": ["rabbitmq"]}]},
                    {"id": "bloques", "tipo": "bloques", **comun, "niveles": ["L5"], "metrica": {"etiqueta": "CPU del par", "servicios": ["seguimiento", "envios"]}},
                    {"id": "balance", "tipo": "balance", **comun, "nivel": "L5", "afectados": ["seguimiento", "envios"]},
                ],
            }
            (carpeta / "figuras.json").write_text(json.dumps(espec), encoding="utf-8")
            escritas = fr.escribir(carpeta / "figuras.json", carpeta / "salida", pdf=False)
            self.assertEqual(sorted(p.name for p in escritas), ["balance.svg", "bloques.svg", "cpu.svg", "efectos.svg"])
            for ruta in escritas:
                with self.subTest(figura=ruta.name):
                    comprobar_directrices(self, ruta.name, ruta.read_text(encoding="utf-8"))
            lienzos = fr.construir(carpeta / "figuras.json")
        self.assertIn("baja", lienzos["cpu"].titulo)
        self.assertIn("6 de 6 bloques bajan", lienzos["bloques"].titulo)
        self.assertIn("1 sube", lienzos["balance"].titulo)

    def test_especificacion_invalida_sale_con_2(self):
        with tempfile.TemporaryDirectory() as carpeta, contextlib.redirect_stderr(io.StringIO()):
            ruta = Path(carpeta) / "x.json"
            ruta.write_text(json.dumps({"esquema": "otro"}), encoding="utf-8")
            self.assertEqual(fr.main([str(ruta), "--salida", carpeta]), 2)
            ruta.write_text(json.dumps({"esquema": fr.ESQUEMA, "version": "1.0.0", "figuras": [{"id": "a", "tipo": "pastel"}]}), encoding="utf-8")
            self.assertEqual(fr.main([str(ruta), "--salida", carpeta]), 2)


if __name__ == "__main__":
    unittest.main()
