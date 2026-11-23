import unittest

if __package__:
    from .evaluar import evaluar
    from .recomendacion import informar
else:
    from evaluar import evaluar
    from recomendacion import informar


class RecommendationTests(unittest.TestCase):
    def test_silence_is_a_record_with_reason_and_hole(self):
        result = informar(
            {
                "aristas": [
                    {"source": "orders", "target": "carts", "calls": 1, "bytes": None, "origen": "jaeger"}
                ],
                "completo": False,
            }
        )
        self.assertEqual(result["recomendaciones"], [])
        self.assertTrue(result["silencio"])
        self.assertIn("grafo_incompleto", [item["motivo"] for item in result["silencio"]])
        self.assertTrue(all(item["hueco"] == "no_se_emite_regla" for item in result["silencio"]))
        self.assertTrue(all(item["k_elegido"] is None for item in result["silencio"]))

    def test_r1_and_r2_stay_alternatives(self):
        others = [
            {"source": "a", "target": "b", "calls": 1, "bytes": None, "origen": "jaeger"},
            {"source": "a", "target": "c", "calls": 1, "bytes": None, "origen": "jaeger"},
            {"source": "a", "target": "d", "calls": 1, "bytes": None, "origen": "jaeger"},
        ]
        result = informar(
            {
                "aristas": [
                    {"source": "orders", "target": "carts", "calls": 6, "bytes": None, "origen": "jaeger"},
                    *others,
                ],
                "completo": True,
            }
        )
        rules = [item["regla"] for item in result["recomendaciones"]]
        self.assertEqual(rules, ["R1", "R2"])
        self.assertTrue(all(item["alternativa_de"] == "R1-R2" for item in result["recomendaciones"]))
        self.assertNotIn("R1+R2", rules)
        self.assertTrue(all("joules" not in item for item in result["recomendaciones"]))
        r1 = result["recomendaciones"][0]
        self.assertEqual(
            r1["cambio"],
            "Dos servicios que se llaman de forma síncrona y repetida para el mismo trabajo pasan a ser uno.",
        )
        self.assertIn("despliegue independiente", r1["tradeoff"])
        self.assertEqual(r1["estado"], "provisional")

    def test_formatter_uses_the_engine(self):
        observacion = {"aristas": [], "completo": True, "operacional": "keda"}
        self.assertEqual(informar(observacion)["silencio"][0]["guarda"], evaluar(observacion)["silencio"][0]["guarda"])

    def test_r3_reports_every_q_and_picks_none(self):
        others = [
            {"source": "a", "target": "b", "calls": 1, "bytes": None, "origen": "jaeger"},
            {"source": "a", "target": "c", "calls": 1, "bytes": None, "origen": "jaeger"},
            {"source": "a", "target": "d", "calls": 1, "bytes": None, "origen": "jaeger"},
        ]
        result = informar(
            {
                "aristas": [
                    {"source": "orders", "target": "carts", "calls": 1, "bytes": None, "origen": "jaeger"},
                    *others,
                ],
                "completo": True,
                "silencio_por_arista": [
                    {
                        "source": "orders",
                        "target": "carts",
                        "llamadas_silencio": 60,
                        "llamadas_meseta": 60,
                        "duracion_silencio_s": 60,
                        "duracion_meseta_s": 60,
                    }
                ],
            }
        )
        r3 = [item for item in result["recomendaciones"] if item["regla"] == "R3"]
        self.assertEqual(len(r3), 1)
        self.assertEqual(r3[0]["q_informados"], [0.25, 0.5, 1.0])
        self.assertEqual(r3[0]["q_superados"], [0.25, 0.5, 1.0])
        self.assertIsNone(r3[0]["q_elegido"])
        self.assertEqual(r3[0]["efecto"], "no_medido")


class ValidationStateTests(unittest.TestCase):
    """The state of each rule comes from its recorded evidence, not from a fixed word."""

    OBS = {
        "completo": True,
        "aristas": [
            {"source": "a", "target": "b", "calls": 6, "bytes": 90},
            {"source": "a", "target": "c", "calls": 1, "bytes": 5},
            {"source": "a", "target": "d", "calls": 1, "bytes": 5},
            {"source": "a", "target": "e", "calls": 1, "bytes": 5},
        ],
    }

    def _by_rule(self):
        return {item["regla"]: item for item in informar(self.OBS)["recomendaciones"]}

    def test_r2_is_verified_under_its_realization_condition(self):
        r2 = self._by_rule()["R2"]
        self.assertEqual(r2["estado"], "verificada")
        self.assertIn("condición de realización", r2["evidencia"])
        self.assertIn("almacén de datos", r2["condicion_de_realizacion"])
        self.assertIn("fallos parciales", r2["tradeoff"])
        self.assertEqual(r2["efecto"], "no_medido")

    def test_the_other_rules_stay_provisional_and_carry_no_condition(self):
        rules = self._by_rule()
        self.assertEqual(rules["R1"]["estado"], "provisional")
        self.assertEqual(rules["R4"]["estado"], "provisional_en_energia")
        self.assertIsNone(rules["R1"]["condicion_de_realizacion"])

    def test_only_r1_and_r2_are_alternatives(self):
        rules = self._by_rule()
        self.assertEqual(rules["R1"]["tipo"], "alternativa")
        self.assertEqual(rules["R4"]["tipo"], "recomendacion")


if __name__ == "__main__":
    unittest.main()
