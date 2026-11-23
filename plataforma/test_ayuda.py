"""La ayuda de la línea de comandos describe lo que cada subcomando hace hoy."""

import argparse
import unittest

if __package__:
    from .cli import construir_parser
    from .modelo import declaraciones, observacion
else:
    from cli import construir_parser
    from modelo import declaraciones, observacion


def subanalizadores(parser, ruta=()):
    """[(ruta, analizador)] de todos los subcomandos, también los anidados (recolectar archivos…)."""
    salida = [(ruta, parser)]
    for accion in parser._actions:
        if isinstance(accion, argparse._SubParsersAction):
            for nombre, hijo in accion.choices.items():
                salida += subanalizadores(hijo, ruta + (nombre,))
    return salida


class AyudaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analizadores = dict(subanalizadores(construir_parser()))

    def ayuda(self, *ruta):
        return self.analizadores[ruta].format_help()

    def test_cada_opcion_tiene_su_ayuda(self):
        for ruta, parser in self.analizadores.items():
            for accion in parser._actions:
                if isinstance(accion, (argparse._HelpAction, argparse._SubParsersAction)):
                    continue
                with self.subTest(subcomando=" ".join(ruta), opcion=accion.dest):
                    self.assertTrue(accion.help, f"{' '.join(ruta)} {accion.option_strings or accion.dest} sin ayuda")

    def test_subcomandos_con_los_codigos_de_salida(self):
        for nombre in ("informe", "visor", "validar", "diagnosticar", "recolectar", "comparar", "sensibilidad"):
            with self.subTest(subcomando=nombre):
                self.assertIn("Códigos de salida", self.ayuda(nombre))

    def test_versiones_al_dia(self):
        recolectar = self.ayuda("recolectar")
        self.assertIn(observacion.VERSION, recolectar)
        self.assertNotIn("1.1.0 determinista", recolectar)
        self.assertIn(observacion.VERSION, self.ayuda("diagnosticar"))
        self.assertNotIn("observación 1.0.0", self.ayuda("diagnosticar"))
        self.assertEqual(declaraciones.VERSION, "1.2.0")

    def test_el_censo_no_necesita_trazas(self):
        arnes = " ".join(self.ayuda("recolectar", "arnes").split())
        self.assertNotIn("va en --trazas", arnes)
        self.assertNotIn("el registro no guarda las trazas", arnes)
        self.assertIn("archivo_trazas", arnes)
        self.assertIn("meta.precondiciones_archivo", arnes)

    def test_comparar_y_el_motor_heredado(self):
        comparar = " ".join(self.ayuda("comparar").split())
        self.assertIn("mismo archivo de declaraciones", comparar)
        self.assertIn("R1", comparar)
        self.assertIn("Motor heredado", self.ayuda("informe"))


if __name__ == "__main__":
    unittest.main()
