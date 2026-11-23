import unittest
from pathlib import Path

if __package__:
    from .recalcular_boutique import comparar, diagnostico_de_filas
else:
    from recalcular_boutique import comparar, diagnostico_de_filas


# Start of each window: the rows of a window start inside it, as in a capture.
INICIO = {"meseta": 0, "drenaje": 1000, "silencio": 2000, None: 5000}
TRAMOS_US = {"meseta": [0, 1000], "drenaje": [1000, 2000], "silencio": [2000, 3000]}


def filas(servicio, metodo, tramo, n):
    inicio = INICIO[tramo]
    return [
        {
            "nivel": 1,
            "repeticion": 1,
            "tramo": tramo,
            "trace": f"{servicio}{metodo}{tramo}{i}",
            "span": f"{servicio}{metodo}{tramo}{i}",
            "inicio_us": inicio + i,
            "duracion_us": 10,
            "servicio": servicio,
            "operacion": metodo,
            "tags": {"span.kind": "client", "rpc.method": metodo, "rpc.system": "grpc"},
        }
        for i in range(n)
    ]


FILAS = [
    *filas("frontend", "hipstershop.ProductCatalogService/GetProduct", "meseta", 6),
    *filas("frontend", "hipstershop.CurrencyService/Convert", "meseta", 1),
    *filas("frontend", "hipstershop.CartService/GetCart", "meseta", 2),
    *filas("checkoutservice", "hipstershop.PaymentService/Charge", "meseta", 1),
    *filas("frontend", "opentelemetry.proto.collector.trace.v1.TraceService/Export", "meseta", 5),
    *filas("frontend", "hipstershop.ProductCatalogService/GetProduct", "drenaje", 4),
    *filas("frontend", "hipstershop.CurrencyService/Convert", "silencio", 2),
    *filas("frontend", "hipstershop.CartService/GetCart", None, 3),
]


def registro(resultado, completo=True):
    return {
        "nivel": 1,
        "repeticion": 1,
        "duracion_meseta_s": 300,
        "duracion_silencio_s": 60,
        "tramos_us": TRAMOS_US,
        "jaeger_limite": 20000,
        "jaeger_truncado": [],
        "completitud": {"completo": completo},
        "n": resultado["n"],
        "llamadas_totales": resultado["llamadas_totales"],
        "aristas": resultado["tabla"],
        "recomendacion": resultado["recomendacion"],
    }


class RecalculoBoutiqueTests(unittest.TestCase):
    def test_p_table_counts_plateau_grpc_calls_only(self):
        result = diagnostico_de_filas(FILAS, 300, 60, True)
        by_target = {(row["source"], row["target"]): row for row in result["tabla"]}
        self.assertEqual(result["n"], 4)
        self.assertEqual(result["llamadas_totales"], 10)
        self.assertEqual(by_target[("frontend", "productcatalogservice")]["llamadas"], 6)
        self.assertEqual(by_target[("frontend", "productcatalogservice")]["p"], 0.6)
        self.assertEqual(by_target[("checkoutservice", "paymentservice")]["p"], 0.1)
        self.assertIsNone(by_target[("frontend", "cartservice")]["bytes"])
        self.assertEqual(by_target[("frontend", "currencyservice")]["llamadas_silencio"], 2)
        self.assertNotIn(("frontend", "traceservice"), by_target)

    def test_engine_fires_call_rules_and_abstains_on_r4(self):
        result = diagnostico_de_filas(FILAS, 300, 60, True)
        reglas = {
            (item["regla"], item["target"]): item.get("k_superados") or item.get("q_superados")
            for item in result["recomendacion"]["recomendaciones"]
        }
        # p = 0.6 >= 2/4, < 4/4.
        self.assertEqual(reglas[("R1", "productcatalogservice")], [2])
        self.assertEqual(reglas[("R2", "productcatalogservice")], [2])
        # (2/60) / (1/300) = 10 >= every q.
        self.assertEqual(reglas[("R3", "currencyservice")], [0.25, 0.5, 1.0])
        motivos = {item["motivo"] for item in result["recomendacion"]["silencio"]}
        self.assertIn("r4_sin_bytes_de_arista", motivos)

    def test_incomplete_cell_stays_silent(self):
        result = diagnostico_de_filas(FILAS, 300, 60, False)
        self.assertEqual(result["recomendacion"]["recomendaciones"], [])

    def test_recomputed_cell_matches_its_record(self):
        celda = registro(diagnostico_de_filas(FILAS, 300, 60, True))
        self.assertEqual(set(comparar(celda, FILAS, spans_path=Path(__file__)).values()), {True})

    def test_a_changed_count_is_detected(self):
        celda = registro(diagnostico_de_filas(FILAS, 300, 60, True))
        celda["aristas"][0]["llamadas"] += 1
        self.assertFalse(comparar(celda, FILAS, spans_path=Path(__file__))["aristas_iguales"])

    def test_the_v0_adapter_reproduces_the_engine_output(self):
        celda = registro(diagnostico_de_filas(FILAS, 300, 60, True))
        self.assertTrue(comparar(celda, FILAS, spans_path=Path(__file__))["adaptador_igual"])

    def test_a_changed_rule_is_detected(self):
        celda = registro(diagnostico_de_filas(FILAS, 300, 60, True))
        celda["recomendacion"]["recomendaciones"] = celda["recomendacion"]["recomendaciones"][1:]
        self.assertFalse(comparar(celda, FILAS, spans_path=Path(__file__))["reglas_iguales"])


if __name__ == "__main__":
    unittest.main()
