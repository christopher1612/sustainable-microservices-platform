import json
import random
import unittest
from typing import Literal

from .tipos import (
    ErrorDeValidacion,
    Json,
    Nombre,
    NoNegativo,
    Racional,
    Sha256,
    a_json,
    campo,
    desde_json,
    esquema,
    registro,
)


@registro
class Hoja:
    nombre: Nombre
    cuenta: NoNegativo


@registro
class Forma1:
    a: int


@registro
class Forma2:
    b: Literal[True]


@registro
class Raiz:
    activo: bool
    huella: Sha256
    fraccion: Racional
    nulo_obligatorio: str | None
    hojas: list[Hoja]
    mapa: dict[str, NoNegativo]
    forma: Forma1 | Forma2
    libre: dict[str, Json] | None = campo(opcional=True)
    nota: str | None = campo(opcional=True)
    admite_null: str | None = campo(opcional=True, nulo=True)


def valido():
    return {
        "activo": True,
        "huella": "a" * 64,
        "fraccion": "17/33",
        "nulo_obligatorio": None,
        "hojas": [{"nombre": "x", "cuenta": 0}],
        "mapa": {"b": 1, "a": 2},
        "forma": {"b": True},
    }


class ConstruccionTests(unittest.TestCase):
    def _error(self, datos):
        with self.assertRaises(ErrorDeValidacion) as ctx:
            desde_json(Raiz, datos)
        return ctx.exception

    def test_un_documento_valido_se_construye(self):
        raiz = desde_json(Raiz, valido())
        self.assertEqual(raiz.hojas[0].nombre, "x")
        self.assertIsInstance(raiz.forma, Forma2)

    def test_la_cadena_false_no_es_un_booleano_y_se_nombra_el_campo(self):
        datos = valido() | {"activo": "false"}
        error = self._error(datos)
        self.assertEqual(error.campo, "activo")
        self.assertIn("verdadero o falso", error.mensaje)

    def test_un_entero_no_acepta_booleanos_ni_negativos(self):
        for cuenta in (True, -1, 1.5, "3"):
            with self.subTest(cuenta=cuenta):
                datos = valido()
                datos["hojas"][0]["cuenta"] = cuenta
                self.assertEqual(self._error(datos).campo, "hojas[0].cuenta")

    def test_campo_obligatorio_ausente(self):
        datos = valido()
        del datos["nulo_obligatorio"]
        error = self._error(datos)
        self.assertEqual((error.campo, error.mensaje), ("nulo_obligatorio", "campo obligatorio ausente"))

    def test_campo_desconocido_es_un_error_salvo_con_tolerancia(self):
        datos = valido() | {"nuevo": 1}
        self.assertEqual(self._error(datos).campo, "nuevo")
        avisos = []
        desde_json(Raiz, datos, tolerar_desconocidos=True, avisos=avisos)
        self.assertEqual(avisos, ["documento: campos desconocidos ignorados: nuevo"])

    def test_un_opcional_no_admite_null_si_no_se_declara(self):
        self.assertEqual(self._error(valido() | {"nota": None}).campo, "nota")
        self.assertIsNone(desde_json(Raiz, valido() | {"admite_null": None}).admite_null)

    def test_patrones_con_la_semantica_de_json_schema(self):
        for huella in ("A" * 64, "a" * 63, "a" * 64 + "\n"):
            with self.subTest(huella=huella):
                self.assertEqual(self._error(valido() | {"huella": huella}).campo, "huella")
        for fraccion in ("0,5", "1/0", "01/2", "0.5"):
            with self.subTest(fraccion=fraccion):
                self.assertEqual(self._error(valido() | {"fraccion": fraccion}).campo, "fraccion")

    def test_una_union_sin_coincidencia_explica_las_formas(self):
        error = self._error(valido() | {"forma": {"c": 1}})
        self.assertEqual(error.campo, "forma")
        self.assertIn("ninguna forma", error.mensaje)

    def test_json_libre_rechaza_no_finitos(self):
        self.assertEqual(self._error(valido() | {"libre": {"x": float("nan")}}).campo, "libre.x")

    def test_el_error_situado_lleva_archivo_y_linea(self):
        error = ErrorDeValidacion("debe ser un entero", "spans[0].inicio_us").en(archivo="spans.jsonl.gz", linea=7)
        self.assertEqual(str(error), "spans.jsonl.gz:7: spans[0].inicio_us: debe ser un entero")


class EscrituraTests(unittest.TestCase):
    def test_forma_canonica_omite_opcionales_y_ordena_mapas(self):
        salida = a_json(desde_json(Raiz, valido()))
        self.assertNotIn("nota", salida)
        self.assertEqual(list(salida["mapa"]), ["a", "b"])
        self.assertEqual(list(salida)[:3], ["activo", "huella", "fraccion"])

    def test_ida_y_vuelta_de_documentos_aleatorios(self):
        azar = random.Random(20261114)
        for _ in range(200):
            datos = valido()
            datos["hojas"] = [{"nombre": f"h{i}", "cuenta": azar.randrange(10)} for i in range(azar.randrange(4))]
            datos["mapa"] = {f"k{azar.randrange(50)}": azar.randrange(5) for _ in range(azar.randrange(5))}
            if azar.random() < 0.5:
                datos["nota"] = "n"
            if azar.random() < 0.5:
                datos["forma"] = {"a": azar.randrange(-5, 5)}
            canonico = a_json(desde_json(Raiz, datos))
            self.assertEqual(a_json(desde_json(Raiz, json.loads(json.dumps(canonico)))), canonico)


class EsquemaTests(unittest.TestCase):
    def test_el_esquema_refleja_obligatorios_opcionales_y_restricciones(self):
        documento = esquema(Raiz, "urn:prueba", "Raíz")
        raiz = documento["$defs"]["Raiz"]
        self.assertEqual(documento["$ref"], "#/$defs/Raiz")
        self.assertIn("nulo_obligatorio", raiz["required"])
        self.assertNotIn("nota", raiz["required"])
        self.assertEqual(raiz["properties"]["nota"], {"type": "string"})
        self.assertEqual(raiz["properties"]["admite_null"], {"anyOf": [{"type": "string"}, {"type": "null"}]})
        self.assertFalse(raiz["additionalProperties"])
        self.assertEqual(documento["$defs"]["Hoja"]["properties"]["cuenta"], {"type": "integer", "minimum": 0})


if __name__ == "__main__":
    unittest.main()
