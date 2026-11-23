import unittest

if __package__:
    from .aristas import edges_from_jaeger
    from .ventanas import filas_cliente, partir_por_tramos, payload_de_filas
else:
    from aristas import edges_from_jaeger
    from ventanas import filas_cliente, partir_por_tramos, payload_de_filas


def _span(span_id, start, kind="client", url="http://user/customers/1", request=0, response=300):
    tags = [{"key": "span.kind", "value": kind}, {"key": "http.url", "value": url}]
    if request is not None:
        tags.append({"key": "http.request.size", "value": str(request)})
    if response is not None:
        tags.append({"key": "http.response.size", "value": str(response)})
    return {"traceID": "t1", "spanID": span_id, "processID": "p1", "startTime": start, "operationName": "get", "tags": tags}


PAYLOAD = {
    "data": [
        {
            "traceID": "t1",
            "processes": {"p1": {"serviceName": "orders"}},
            "spans": [
                _span("a", 100),
                _span("b", 199),
                _span("c", 200),
                _span("d", 250, kind="server"),
                _span("e", 300),
            ],
        }
    ]
}


class TramoTests(unittest.TestCase):
    def test_spans_are_split_by_their_own_start_time(self):
        tramos = partir_por_tramos(PAYLOAD, {"meseta": (100, 200), "drenaje": (200, 300), "silencio": (300, 400)})
        self.assertEqual(edges_from_jaeger(tramos["meseta"])[0]["calls"], 2)
        self.assertEqual(edges_from_jaeger(tramos["drenaje"])[0]["calls"], 1)
        self.assertEqual(edges_from_jaeger(tramos["silencio"])[0]["calls"], 1)

    def test_a_span_outside_every_window_enters_none(self):
        tramos = partir_por_tramos(PAYLOAD, {"meseta": (150, 200)})
        self.assertEqual(edges_from_jaeger(tramos["meseta"])[0]["calls"], 1)

    def test_empty_window_has_no_edges(self):
        tramos = partir_por_tramos(PAYLOAD, {"silencio": (1000, 2000)})
        self.assertEqual(edges_from_jaeger(tramos["silencio"]), [])


class FilaTests(unittest.TestCase):
    def test_rows_keep_only_client_spans_with_their_window(self):
        filas = filas_cliente(PAYLOAD, {"meseta": (100, 200), "silencio": (300, 400)}, condicion="original", usuarios=1)
        self.assertEqual([fila["span"] for fila in filas], ["a", "b", "c", "e"])
        self.assertEqual([fila["tramo"] for fila in filas], ["meseta", "meseta", None, "silencio"])
        self.assertEqual(filas[0]["servicio"], "orders")
        self.assertEqual(filas[0]["condicion"], "original")
        self.assertEqual(filas[0]["usuarios"], 1)
        self.assertEqual(filas[0]["tags"]["http.response.size"], "300")

    def test_rows_rebuild_the_same_edges_without_the_cluster(self):
        filas = filas_cliente(PAYLOAD, {"meseta": (100, 400)}, condicion="r2", usuarios=5)
        original = edges_from_jaeger(PAYLOAD)
        rebuilt = edges_from_jaeger(payload_de_filas(filas))
        self.assertEqual(rebuilt, original)

    def test_rows_can_be_filtered_by_window_before_rebuilding(self):
        filas = filas_cliente(PAYLOAD, {"meseta": (100, 200), "silencio": (300, 400)}, condicion="r2", usuarios=5)
        silencio = payload_de_filas([fila for fila in filas if fila["tramo"] == "silencio"])
        self.assertEqual(edges_from_jaeger(silencio)[0]["calls"], 1)


if __name__ == "__main__":
    unittest.main()
