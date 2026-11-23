import json
import unittest
from pathlib import Path

from informe import informe_de_fuentes

FIXTURE_JAEGER = json.loads(
    (Path(__file__).resolve().parent / "ejemplos" / "alternativa" / "jaeger.json").read_text(encoding="utf-8")
)


def pods(a, b, units=100):
    return {
        "namespace": "demo",
        "magnitud": "cpu_ms",
        "unidad_funcional": "pedido completado",
        "unidades": units,
        "servicios": {"a": a, "b": b, "c": 100.0},
    }


JAEGER = {
    "data": [
        {
            "processes": {"p1": {"serviceName": "orders"}},
            "spans": [
                {
                    "processID": "p1",
                    "operationName": "pay",
                    "tags": [
                        {"key": "span.kind", "value": "client"},
                        {"key": "http.url", "value": "http://payment/paymentAuth"},
                    ],
                }
            ],
        }
    ]
}

FRONT = "Posting Order: {}\nPOST to carts: http://carts/carts/1/items\n"

CPU = {
    "status": "success",
    "data": {
        "result": [
            {
                "metric": {"namespace": "sock-shop", "pod": "orders-abc", "container": "orders"},
                "value": [1, "0.2"],
            }
        ]
    },
}

NET = {
    "status": "success",
    "data": {
        "result": [
            {
                "metric": {"namespace": "sock-shop", "pod": "orders-abc"},
                "value": [1, "10"],
            }
        ]
    },
}

KEPLER = {
    "status": "success",
    "data": {
        "result": [
            {
                "metric": {
                    "pod_namespace": "sock-shop",
                    "pod_name": "orders-abc",
                    "node_name": "worker",
                    "zone": "core",
                },
                "value": [1, "4"],
            },
            {
                "metric": {
                    "pod_namespace": "sock-shop",
                    "pod_name": "orders-abc",
                    "node_name": "worker",
                    "zone": "package",
                },
                "value": [1, "9"],
            },
        ]
    },
}


class InformeTests(unittest.TestCase):
    def test_sources_stay_labeled_and_energy_is_not_a_trigger(self):
        report = informe_de_fuentes(JAEGER, FRONT, CPU, NET, KEPLER, completo=False)
        origins = {row["origen"] for row in report["aristas"]}
        self.assertEqual(origins, {"jaeger", "registro-front"})
        self.assertEqual(report["pods"][0]["cpu_millicores"], 200)
        self.assertEqual(len(report["energia"]), 2)
        self.assertEqual(sum(row["joules_total"] for row in report["energia"]), 13)
        self.assertEqual(report["recomendacion"]["recomendaciones"], [])
        motivos = [item["motivo"] for item in report["recomendacion"]["silencio"]]
        self.assertIn("grafo_incompleto", motivos)
        self.assertNotIn("cpu_o_energia_no_parten_ni_unen", motivos)
        self.assertNotIn("joules", report["recomendacion"]["recomendaciones"])

    def test_silence_window_is_ingested_from_the_same_jaeger_source(self):
        silencio = {
            "data": [
                {
                    "processes": {"p1": {"serviceName": "orders"}},
                    "spans": [
                        {
                            "processID": "p1",
                            "operationName": "pay",
                            "tags": [
                                {"key": "span.kind", "value": "client"},
                                {"key": "http.url", "value": "http://payment/paymentAuth"},
                            ],
                        },
                        {
                            "processID": "p1",
                            "operationName": "pay",
                            "tags": [
                                {"key": "span.kind", "value": "client"},
                                {"key": "http.url", "value": "http://payment/paymentAuth"},
                            ],
                        },
                    ],
                }
            ]
        }
        report = informe_de_fuentes(
            JAEGER, FRONT, None, None, None, completo=True, jaeger_silencio=silencio
        )
        rates = {(row["source"], row["target"]): row for row in report["silencio_por_arista"]}
        self.assertEqual(rates[("orders", "payment")]["llamadas_meseta"], 1)
        self.assertEqual(rates[("orders", "payment")]["llamadas_silencio"], 2)
        self.assertNotIn(
            "r3_sin_ventana_de_silencio",
            [item["motivo"] for item in report["recomendacion"]["silencio"]],
        )


class GuardDeclarationTests(unittest.TestCase):
    def test_each_declared_guard_silences_a_graph_that_fires(self):
        base = informe_de_fuentes(FIXTURE_JAEGER, "", None, None, None, completo=True)
        self.assertTrue(base["recomendacion"]["recomendaciones"])
        self.assertNotIn("declaraciones", base)
        declared = {
            "G1": {"senal_principal": "cpu_millicores"},
            "G3": {"factor_red_cambio": True},
            "G4": {"operacional": "keda"},
        }
        for guard, declaraciones in declared.items():
            with self.subTest(guard=guard):
                report = informe_de_fuentes(
                    FIXTURE_JAEGER, "", None, None, None, completo=True, declaraciones=declaraciones
                )
                self.assertEqual(report["recomendacion"]["recomendaciones"], [])
                self.assertIn(guard, [item["guarda"] for item in report["recomendacion"]["silencio"]])
                self.assertEqual(report["declaraciones"], declaraciones)


class BalanceTests(unittest.TestCase):
    def test_pod_metrics_are_context_and_do_not_change_the_rules(self):
        base = informe_de_fuentes(FIXTURE_JAEGER, "", None, None, None, completo=True)
        self.assertNotIn("balance", base)
        report = informe_de_fuentes(
            FIXTURE_JAEGER, "", None, None, None, completo=True, metricas_pods=pods(300.0, 100.0)
        )
        self.assertEqual(report["recomendacion"], base["recomendacion"])
        balance = report["balance"]
        self.assertEqual(balance["modo"], "ventana")
        pair = balance["pares"][0]
        self.assertEqual((pair["source"], pair["target"]), ("a", "b"))
        self.assertAlmostEqual(pair["peso"]["par"], 0.8)
        self.assertAlmostEqual(pair["por_unidad"]["par"], 4.0)

    def test_before_after_records_report_the_verdict_on_the_declared_edge(self):
        report = informe_de_fuentes(
            FIXTURE_JAEGER,
            "",
            None,
            None,
            None,
            completo=True,
            antes=pods(581.0, 498.0),
            despues=pods(465.0, 785.0),
            arista=("a", "b"),
        )
        balance = report["balance"]
        self.assertEqual(balance["modo"], "antes_despues")
        self.assertEqual(balance["veredicto"], "desplazamiento hacia el proveedor")
        self.assertEqual(len(report["recomendacion"]["recomendaciones"]), 2)

    def test_before_after_needs_the_edge(self):
        with self.assertRaises(ValueError):
            informe_de_fuentes(
                FIXTURE_JAEGER, "", None, None, None, completo=True, antes=pods(1.0, 1.0), despues=pods(1.0, 1.0)
            )


if __name__ == "__main__":
    unittest.main()
