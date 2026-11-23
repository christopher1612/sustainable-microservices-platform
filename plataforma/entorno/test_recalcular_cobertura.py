import unittest

if __package__:
    from .recalcular_cobertura import diagnostico_de_filas
else:
    from recalcular_cobertura import diagnostico_de_filas


def fila(target, tramo, request, response, n):
    return [
        {
            "condicion": "original",
            "usuarios": 1,
            "tramo": tramo,
            "trace": f"{target}{tramo}{i}",
            "span": f"{target}{tramo}{i}",
            "inicio_us": i,
            "servicio": "orders",
            "operacion": "call",
            "tags": {
                "span.kind": "client",
                "http.url": f"http://{target}/x",
                "http.request.size": str(request),
                "http.response.size": str(response),
            },
        }
        for i in range(n)
    ]


FILAS = [
    *fila("user", "meseta", 0, 400, 6),
    *fila("carts", "meseta", 0, 100, 2),
    *fila("payment", "meseta", 300, 60, 2),
    *fila("shipping", "meseta", 80, 120, 2),
    *fila("user", "drenaje", 0, 400, 1),
]


class RecalculoTests(unittest.TestCase):
    def test_table_reports_calls_bytes_p_r_and_silence_per_edge(self):
        result = diagnostico_de_filas(FILAS, 60, 60, True)
        by_target = {row["target"]: row for row in result["tabla"]}
        self.assertEqual(by_target["user"]["llamadas"], 6)
        self.assertEqual(by_target["user"]["bytes_peticion"], 0)
        self.assertEqual(by_target["user"]["bytes_respuesta"], 2400)
        self.assertEqual(by_target["user"]["p"], 0.5)
        # total bytes: 2400 + 200 + 720 + 400 = 3720
        self.assertEqual(by_target["user"]["r"], round(2400 / 3720, 4))
        self.assertEqual(by_target["user"]["llamadas_silencio"], 0)

    def test_drain_rows_enter_neither_window(self):
        result = diagnostico_de_filas(FILAS, 60, 60, True)
        by_target = {row["target"]: row for row in result["tabla"]}
        self.assertEqual(by_target["user"]["llamadas"], 6)
        self.assertEqual(by_target["user"]["llamadas_silencio"], 0)

    def test_engine_runs_on_the_recomputed_cell(self):
        result = diagnostico_de_filas(FILAS, 60, 60, True)
        reglas = {(item["regla"], item["target"]) for item in result["recomendacion"]["recomendaciones"]}
        self.assertIn(("R2", "user"), reglas)
        self.assertIn(("R4", "user"), reglas)

    def test_incomplete_cell_stays_silent(self):
        result = diagnostico_de_filas(FILAS, 60, 60, False)
        self.assertEqual(result["recomendacion"]["recomendaciones"], [])


if __name__ == "__main__":
    unittest.main()
