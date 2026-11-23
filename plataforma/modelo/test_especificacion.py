"""La especificación (05 §5.2–§5.3) inscribe los campos opcionales que el modelo añadió en sus versiones MENOR.

Un campo cuya descripción dice «desde X.Y.0» en ``modelo.observacion`` o ``modelo.declaraciones`` debe
aparecer, con su nombre, en la sección de 05 que define esa versión (enmienda E18 para la observación
1.2.0 y las declaraciones 1.1.0; E15 para la observación 1.3.0 y las declaraciones 1.2.0; E21 para la observación 1.4.0). Lo mismo para el
informe (05 §5.4, enmienda E20): su versión y los campos de sus bloques opcionales; y para el bloque de carbono
de la comparación (05 §5.7.1, enmienda E23).
"""

import dataclasses
import re
import unittest
from pathlib import Path

from . import declaraciones, informe, observacion

RAIZ = Path(__file__).resolve().parents[2]
MODELO = RAIZ / "documentacion" / "mejora" / "especificacion" / "05-modelo-de-datos.md"


def seccion(texto, desde, hasta):
    inicio = texto.index(desde)
    return texto[inicio : texto.index(hasta, inicio)]


def campos_desde(modulo, version):
    """{(clase, campo)} con la descripción «desde <version>» en las clases de datos del módulo."""
    salida = set()
    for nombre in dir(modulo):
        clase = getattr(modulo, nombre)
        if not (isinstance(clase, type) and dataclasses.is_dataclass(clase) and clase.__module__ == modulo.__name__):
            continue
        for f in dataclasses.fields(clase):
            if re.search(rf"desde {re.escape(version)}", f.metadata.get("descripcion", ""), re.IGNORECASE):
                salida.add((nombre, f.name))
    return salida


class EspecificacionAlDiaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = MODELO.read_text(encoding="utf-8")

    def test_observacion_1_2_0_inscrita(self):
        bloque = seccion(self.texto, "**Versión 1.2.0 (MENOR, enmienda E18).**", "### Validación adicional en código")
        campos = campos_desde(observacion, "1.2.0")
        self.assertIn(("Observacion", "archivo_declaraciones"), campos)
        self.assertIn(("HuellaRespuesta", "forma"), campos)
        for clase, nombre in sorted(campos):
            with self.subTest(clase=clase, campo=nombre):
                self.assertIn(f"`{nombre}`" if nombre != "forma" else "forma ∈ {bytes, canonica}", bloque)

    def test_observacion_1_3_0_inscrita(self):
        bloque = seccion(self.texto, "**Versión 1.3.0 (MENOR, enmienda E15).**", "### Validación adicional en código")
        self.assertEqual(campos_desde(observacion, "1.3.0"), {("Declaraciones", "carbono_incorporado")})
        self.assertIn("`declaraciones.carbono_incorporado`", bloque)
        fila = next(l for l in self.texto.splitlines() if l.startswith("| `carbono_incorporado`"))
        for nombre in (f.name for f in dataclasses.fields(observacion.CarbonoIncorporado) if f.name not in ("origen", "evidencia")):
            self.assertIn(nombre, fila)

    def test_observacion_1_4_0_inscrita(self):
        self.assertEqual(observacion.VERSION, "1.4.0")
        bloque = seccion(self.texto, "**Versión 1.4.0 (MENOR, enmienda E21).**", "### Validación adicional en código")
        self.assertEqual(campos_desde(observacion, "1.4.0"), {("Fuente", "consultas"), ("Carga", "arranque_s"), ("Carga", "viajes_arranque")})
        for nombre in ("`fuentes[].consultas`", "`carga.arranque_s`", "`carga.viajes_arranque`"):
            self.assertIn(nombre, bloque)

    def test_declaraciones_1_1_0_y_1_2_0_inscritas(self):
        self.assertEqual(declaraciones.VERSION, "1.2.0")
        bloque = seccion(self.texto, "**Archivo de declaraciones del sistema `plataforma/declaraciones` 1.2.0**", "**Declaraciones de `comparar`**")
        self.assertIn("La versión 1.2.0 (MENOR) admite en\n`declaraciones` el carbono incorporado", bloque)
        for clase, nombre in sorted(campos_desde(declaraciones, "1.1.0")):
            with self.subTest(clase=clase, campo=nombre):
                self.assertIn(f"`{nombre}`", bloque)
        for nombre in (f.name for f in dataclasses.fields(declaraciones.HuellaDeclarada)):
            self.assertIn(nombre, bloque)
        for nombre in (f.name for f in dataclasses.fields(observacion.ArchivoDeclaraciones)):
            self.assertIn(nombre, seccion(self.texto, "- `archivo_declaraciones`:", "### Validación adicional en código"))

    def test_informe_1_1_0_y_1_2_0_inscritos(self):
        """05 §5.4 describe el informe de la versión que escribe el modelo, con cada campo del bloque de carbono."""
        self.assertEqual(informe.VERSION, "1.2.0")
        self.assertIn("## 5.4 Informe `plataforma/informe` 1.2.0", self.texto)
        cabecera = seccion(self.texto, "## 5.4 Informe", "### 5.4.1")
        for nombre, f in ((f.name, f) for f in dataclasses.fields(informe.Informe)):
            with self.subTest(campo=nombre):
                self.assertIn(f"`{nombre}`", cabecera)
        self.assertIn("en_rejilla}", cabecera)
        carbono = seccion(self.texto, "### 5.4.2 Carbono (versión 1.1.0)", "### 5.4.3")
        for nombre in (f.name for f in dataclasses.fields(informe.CarbonoInforme)):
            with self.subTest(carbono=nombre):
                self.assertIn(f"`{nombre}`", carbono)
        sensibilidad = seccion(self.texto, "### 5.4.3 Sensibilidad (versión 1.2.0)", "## 5.5")
        self.assertIn("`diagnosticar --sensibilidad`", sensibilidad)
        self.assertIn("plataforma/sensibilidad", sensibilidad)


    def test_carbono_de_la_comparacion_inscrito(self):
        """05 §5.7.1 (enmienda E23) nombra cada campo del bloque de carbono del efecto de comparar, con M declarado."""
        if __package__ and "." in __package__:
            from ..comparacion import efecto
        else:
            from comparacion import efecto
        factor = {"valor_g_kwh": 161.6, "tipo": "medio", "fuente": "f", "anio": 2024, "url": "u", "origen": "operador"}
        m = {"te_kgco2e": 300.0, "vida_util_anios": 4.0, "fraccion_reservada": 0.5, "fuente": "ficha", "origen": "operador"}
        bloque = efecto._carbono_registro({10: {"antes": 2.0, "despues": 1.8, "diferencia": -0.2}}, factor, "package")
        documento = {"carbono": bloque, "metricas": [{"id": "throughput_per_s", "nivel": "10", "antes": 20.0, "despues": 21.0}]}
        efecto.agregar_incorporado(documento, m, None)
        fila = bloque["niveles"]["10"]
        self.assertIn("sci_ug_uf_antes", fila)
        texto = seccion(self.texto + "\n## ", "### 5.7.1 Bloque de carbono del efecto", "\n## ")
        for clave in sorted(set(bloque) | set(fila)):
            with self.subTest(campo=clave):
                self.assertIn(f"`{clave}`", texto)
        self.assertIn("[{" + ", ".join(fila["sensibilidad_delta_ug_uf"][0]) + "}]", texto)
        self.assertIn("{estado: abstenido, motivos}", texto)
        self.assertIn("E23", texto)


if __name__ == "__main__":
    unittest.main()
