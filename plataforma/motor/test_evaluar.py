import unittest

if __package__:
    from . import evaluar as motor
    from .evaluar import evaluar
else:
    import evaluar as motor
    from evaluar import evaluar


def edge(source, target, calls, origen="jaeger", nbytes=None):
    return {
        "source": source,
        "target": target,
        "calls": calls,
        "bytes": nbytes,
        "origen": origen,
    }


class EngineTests(unittest.TestCase):
    def test_partial_graph_stays_silent(self):
        result = evaluar({"aristas": [edge("orders", "carts", 3)], "completo": False})
        self.assertEqual(result["recomendaciones"], [])
        self.assertIn("grafo_incompleto", [item["motivo"] for item in result["silencio"]])

    def test_mixed_sources_are_not_one_graph(self):
        result = evaluar(
            {
                "aristas": [
                    edge("orders", "carts", 1, "jaeger"),
                    edge("front-end", "carts", 4, "registro-front"),
                ],
                "completo": True,
            }
        )
        self.assertEqual(result["recomendaciones"], [])
        self.assertIn("fuentes_distintas", [item["motivo"] for item in result["silencio"]])

    def test_incomplete_and_mixed_sources_are_both_named(self):
        result = evaluar(
            {
                "aristas": [
                    edge("orders", "carts", 1, "jaeger"),
                    edge("front-end", "carts", 1, "registro-front"),
                ],
                "completo": False,
            }
        )
        motivos = [item["motivo"] for item in result["silencio"]]
        self.assertIn("grafo_incompleto", motivos)
        self.assertIn("fuentes_distintas", motivos)
        self.assertEqual(result["recomendaciones"], [])

    def test_cpu_or_joules_do_not_split_or_merge(self):
        result = evaluar(
            {
                "aristas": [],
                "completo": True,
                "senal_principal": "cpu_millicores",
                "joules": [{"zone": "package", "joules_total": 40}],
            }
        )
        self.assertEqual(result["recomendaciones"], [])
        self.assertIn("G1", [item.get("guarda") for item in result["silencio"]])

    def test_pod_bytes_do_not_fire_r4(self):
        result = evaluar(
            {
                "aristas": [edge("orders", "payment", 1, nbytes=None)],
                "completo": True,
                "red_pod_bytes_por_s": 400,
            }
        )
        names = [item["regla"] for item in result["recomendaciones"]]
        self.assertNotIn("R4", names)

    def test_share_equal_to_k_over_n_is_included(self):
        # n=4, one edge has 3 of 6 calls. Share 0.5 meets k=2 and not k=4 or k=8.
        others = [edge("orders", "carts", 1), edge("orders", "payment", 1), edge("orders", "shipping", 1)]
        result = evaluar({"aristas": [edge("orders", "user", 3), *others], "completo": True})
        rules = {item["regla"] for item in result["recomendaciones"]}
        self.assertEqual(rules, {"R1", "R2"})
        self.assertTrue(all(item["k_superados"] == [2] for item in result["recomendaciones"]))
        self.assertTrue(all(item["k_elegido"] is None for item in result["recomendaciones"]))

    def test_complete_graph_reports_every_k_and_does_not_pick_one(self):
        # n=4 edges with calls. One has 6 of 9. Share 0.667 exceeds only k=2.
        others = [edge("a", "b", 1), edge("a", "c", 1), edge("a", "d", 1)]
        result = evaluar(
            {
                "aristas": [edge("orders", "carts", 6), *others],
                "completo": True,
            }
        )
        self.assertEqual({item["regla"] for item in result["recomendaciones"]}, {"R1", "R2"})
        self.assertTrue(all(item["k_informados"] == [2, 4, 8] for item in result["recomendaciones"]))
        self.assertTrue(all(item["k_superados"] == [2] for item in result["recomendaciones"]))
        self.assertTrue(all(item["k_elegido"] is None for item in result["recomendaciones"]))
        self.assertTrue(all(item["efecto"] == "no_medido" for item in result["recomendaciones"]))

    def test_operational_pattern_is_labeled_and_not_recommended(self):
        result = evaluar({"aristas": [], "completo": True, "operacional": "keda"})
        self.assertEqual(result["recomendaciones"], [])
        self.assertIn("G4", [item.get("guarda") for item in result["silencio"]])

    def test_a_firing_guard_blocks_every_rule_on_a_graph_that_would_fire(self):
        # The same graph fires R1 and R2 without a guard (see test_share_equal_to_k_over_n_is_included).
        others = [edge("orders", "carts", 1), edge("orders", "payment", 1), edge("orders", "shipping", 1)]
        base = {"aristas": [edge("orders", "user", 3), *others], "completo": True}
        guards = {
            "G1": {"senal_principal": "cpu_millicores"},
            "G3": {"factor_red_cambio": True},
            "G4": {"operacional": "keda"},
        }
        for guard, extra in guards.items():
            with self.subTest(guard=guard):
                result = evaluar({**base, **extra})
                self.assertEqual(result["recomendaciones"], [])
                self.assertIn(guard, [item.get("guarda") for item in result["silencio"]])

    def _complete(self, extra):
        others = [edge("orders", "carts", 1), edge("orders", "payment", 1), edge("orders", "shipping", 1)]
        observacion = {
            "aristas": [edge("orders", "user", 3), *others],
            "completo": True,
        }
        observacion.update(extra)
        return evaluar(observacion)

    def test_r3_fires_on_inclusive_q_boundary_and_reports_every_q(self):
        result = self._complete(
            {
                "silencio_por_arista": [
                    {
                        "source": "orders",
                        "target": "carts",
                        "llamadas_silencio": 60,
                        "llamadas_meseta": 60,
                        "duracion_silencio_s": 60,
                        "duracion_meseta_s": 60,
                    }
                ]
            }
        )
        r3 = [item for item in result["recomendaciones"] if item["regla"] == "R3"]
        self.assertEqual(len(r3), 1)
        self.assertEqual(r3[0]["q_informados"], [0.25, 0.5, 1.0])
        self.assertEqual(r3[0]["q_superados"], [0.25, 0.5, 1.0])
        self.assertIsNone(r3[0]["q_elegido"])
        self.assertNotIn("r3_sin_ventana_de_silencio", [item["motivo"] for item in result["silencio"]])

    def test_r3_stays_silent_with_fewer_than_two_silence_calls(self):
        result = self._complete(
            {
                "silencio_por_arista": [
                    {
                        "source": "orders",
                        "target": "carts",
                        "llamadas_silencio": 1,
                        "llamadas_meseta": 60,
                        "duracion_silencio_s": 60,
                        "duracion_meseta_s": 60,
                    }
                ]
            }
        )
        self.assertNotIn("R3", [item["regla"] for item in result["recomendaciones"]])

    def test_r3_ignores_queue_master_even_if_it_polls(self):
        result = self._complete(
            {
                "silencio_por_arista": [
                    {
                        "source": "orders",
                        "target": "queue-master",
                        "llamadas_silencio": 60,
                        "llamadas_meseta": 60,
                        "duracion_silencio_s": 60,
                        "duracion_meseta_s": 60,
                    }
                ]
            }
        )
        self.assertNotIn("R3", [item["regla"] for item in result["recomendaciones"]])

    def test_r3_needs_plateau_calls_to_form_a_ratio(self):
        result = self._complete(
            {
                "silencio_por_arista": [
                    {
                        "source": "orders",
                        "target": "carts",
                        "llamadas_silencio": 10,
                        "llamadas_meseta": 0,
                        "duracion_silencio_s": 60,
                        "duracion_meseta_s": 60,
                    }
                ]
            }
        )
        self.assertNotIn("R3", [item["regla"] for item in result["recomendaciones"]])



class PredicateInputTests(unittest.TestCase):
    """Former synthetic sensitivity inputs. They pin the predicates; they are not evidence."""

    def _bytes(self, payment, shipping, carts, user):
        return evaluar(
            {
                "aristas": [
                    edge("orders", "carts", 150, nbytes=carts),
                    edge("orders", "payment", 150, nbytes=payment),
                    edge("orders", "shipping", 150, nbytes=shipping),
                    edge("orders", "user", 150, nbytes=user),
                ],
                "completo": True,
            }
        )

    def test_r4_fires_when_one_edge_holds_at_least_k_over_n_of_the_bytes(self):
        result = self._bytes(payment=45600, shipping=11850, carts=0, user=0)
        r4 = [item for item in result["recomendaciones"] if item["regla"] == "R4"]
        self.assertEqual([(item["target"], item["k_superados"]) for item in r4], [("payment", [2])])
        self.assertIsNone(r4[0]["k_elegido"])

    def test_r4_stays_silent_when_bytes_are_balanced(self):
        result = self._bytes(payment=5000, shipping=5000, carts=5000, user=5000)
        self.assertNotIn("R4", [item["regla"] for item in result["recomendaciones"]])

    def test_r4_abstains_when_one_edge_has_no_bytes(self):
        result = self._bytes(payment=45600, shipping=11850, carts=0, user=None)
        self.assertNotIn("R4", [item["regla"] for item in result["recomendaciones"]])
        self.assertIn("r4_sin_bytes_de_arista", [item["motivo"] for item in result["silencio"]])

    def _polling(self, silence_calls):
        return evaluar(
            {
                "aristas": [edge("probe", "app", 60), edge("orders", "payment", 60)],
                "completo": True,
                "silencio_por_arista": [
                    {
                        "source": "probe",
                        "target": "app",
                        "llamadas_meseta": 60,
                        "llamadas_silencio": silence_calls,
                        "duracion_meseta_s": 60,
                        "duracion_silencio_s": 60,
                    }
                ],
            }
        )

    def test_r3_fires_on_a_poll_that_keeps_its_rate_in_silence(self):
        r3 = [item for item in self._polling(60)["recomendaciones"] if item["regla"] == "R3"]
        self.assertEqual(r3[0]["q_superados"], [0.25, 0.5, 1.0])

    def test_r3_stops_when_the_poll_becomes_a_notification(self):
        self.assertNotIn("R3", [item["regla"] for item in self._polling(0)["recomendaciones"]])


class ByteTotalTests(unittest.TestCase):
    def test_r4_with_bytes_summing_zero_abstains_instead_of_dividing_by_zero(self):
        result = evaluar(
            {
                "aristas": [edge("a", "b", 5, nbytes=0), edge("a", "c", 1, nbytes=0), edge("a", "d", 1, nbytes=0)],
                "completo": True,
            }
        )
        self.assertNotIn("R4", [item["regla"] for item in result["recomendaciones"]])
        self.assertIn("r4_bytes_suman_cero", [item["motivo"] for item in result["silencio"]])
        self.assertNotIn("r4_sin_bytes_de_arista", [item["motivo"] for item in result["silencio"]])


class EmptyGraphTests(unittest.TestCase):
    def test_no_edges_is_named_and_not_an_ordinary_abstention(self):
        result = evaluar({"aristas": [], "completo": True})
        motivos = [item["motivo"] for item in result["silencio"]]
        self.assertEqual(motivos, ["sin_aristas"])
        self.assertEqual(result["recomendaciones"], [])

    def test_no_edges_is_named_also_when_the_graph_is_incomplete(self):
        result = evaluar({"aristas": [edge("a", "b", 0)], "completo": False})
        self.assertEqual([item["motivo"] for item in result["silencio"]], ["grafo_incompleto", "sin_aristas"])


class SelfEdgeTests(unittest.TestCase):
    def test_a_self_edge_neither_fires_nor_counts_in_n(self):
        result = evaluar(
            {
                "aristas": [edge("a", "a", 8), edge("a", "c", 1), edge("a", "d", 1), edge("a", "e", 1)],
                "completo": True,
            }
        )
        self.assertEqual(result["recomendaciones"], [])


class ObservationInputTests(unittest.TestCase):
    """The observation is checked before any predicate: a malformed field is invalid data."""

    WOULD_FIRE = [edge("a", "b", 6), edge("a", "c", 1), edge("a", "d", 1), edge("a", "e", 1)]

    def test_the_same_pair_in_two_rows_is_one_edge(self):
        result = evaluar(
            {"aristas": [edge("a", "b", 3), edge("a", "b", 3), edge("a", "c", 1), edge("a", "d", 1)], "completo": True}
        )
        fired = [(item["regla"], item["source"], item["target"], item["k_superados"]) for item in result["recomendaciones"]]
        self.assertEqual(fired, [("R1", "a", "b", [2]), ("R2", "a", "b", [2])])

    def test_merged_rows_keep_bytes_only_if_every_row_has_them(self):
        rows = [edge("a", "b", 3, nbytes=10), edge("a", "b", 3, nbytes=None), edge("a", "c", 1, nbytes=1)]
        result = evaluar({"aristas": rows, "completo": True})
        self.assertIn("r4_sin_bytes_de_arista", [item["motivo"] for item in result["silencio"]])

    def test_complete_as_a_string_is_rejected_not_read_as_true(self):
        for value in ("false", "true", 1):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "completo"):
                    evaluar({"aristas": self.WOULD_FIRE, "completo": value})

    def test_calls_must_be_non_negative_whole_numbers(self):
        for calls in ("5", -5, 2.5, True):
            with self.subTest(calls=calls):
                with self.assertRaisesRegex(ValueError, "calls"):
                    evaluar({"aristas": [edge("a", "b", calls), edge("a", "c", 1)], "completo": True})

    def test_bytes_must_be_absent_or_non_negative_whole_numbers(self):
        with self.assertRaisesRegex(ValueError, "bytes"):
            evaluar({"aristas": [edge("a", "b", 1, nbytes=-1), edge("a", "c", 1, nbytes=1)], "completo": True})

    def test_declared_flags_must_be_booleans(self):
        with self.assertRaisesRegex(ValueError, "factor_red_cambio"):
            evaluar({"aristas": self.WOULD_FIRE, "completo": True, "factor_red_cambio": "no"})

    def test_an_unknown_main_signal_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "senal_principal"):
            evaluar({"aristas": self.WOULD_FIRE, "completo": True, "senal_principal": "latencia"})

    def test_g1_fires_on_energy_as_main_signal_without_the_joules_flag(self):
        result = evaluar({"aristas": self.WOULD_FIRE, "completo": True, "senal_principal": "joules"})
        self.assertEqual(result["recomendaciones"], [])
        self.assertIn("G1", [item.get("guarda") for item in result["silencio"]])

    def test_a_silence_duration_must_be_positive(self):
        row = {
            "source": "a",
            "target": "b",
            "llamadas_meseta": 5,
            "llamadas_silencio": 5,
            "duracion_meseta_s": 60,
            "duracion_silencio_s": 0,
        }
        with self.assertRaisesRegex(ValueError, "duracion_silencio_s"):
            evaluar({"aristas": self.WOULD_FIRE, "completo": True, "silencio_por_arista": [row]})

    def test_r3_only_reads_edges_of_e(self):
        row = {
            "source": "x",
            "target": "y",
            "llamadas_meseta": 5,
            "llamadas_silencio": 10,
            "duracion_meseta_s": 60,
            "duracion_silencio_s": 60,
        }
        result = evaluar({"aristas": self.WOULD_FIRE, "completo": True, "silencio_por_arista": [row]})
        self.assertNotIn("R3", [item["regla"] for item in result["recomendaciones"]])



class InjectedParametersTests(unittest.TestCase):
    """k and q are data passed to the engine; the inscribed sets come from the catalog."""

    GRAPH = {"aristas": [edge("orders", "user", 9), edge("orders", "carts", 1)], "completo": True}

    def test_inscribed_sets_are_the_catalog_ones(self):
        self.assertEqual(motor.INSCRIBED_K, (2, 4, 8))
        self.assertEqual(motor.INSCRIBED_Q, (0.25, 0.5, 1.0))

    def test_injected_k_is_reported_and_the_inscribed_set_is_untouched(self):
        result = evaluar(self.GRAPH, k=(1.75,))
        fired = [item for item in result["recomendaciones"] if item["source"] == "orders" and item["target"] == "user"]
        self.assertEqual(fired[0]["k_informados"], [1.75])
        self.assertEqual(fired[0]["k_superados"], [1.75])
        self.assertEqual(motor.INSCRIBED_K, (2, 4, 8))
        self.assertEqual(evaluar(self.GRAPH), evaluar(self.GRAPH, k=(2, 4, 8), q=(0.25, 0.5, 1.0)))


if __name__ == "__main__":
    unittest.main()
