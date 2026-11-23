import unittest

if __package__:
    from .aristas import aristas_y_descartes, destino_de_etiquetas, edges_from_jaeger
else:
    from aristas import aristas_y_descartes, destino_de_etiquetas, edges_from_jaeger


SPAN = {
    "data": [
        {
            "processes": {
                "p1": {"serviceName": "orders"},
                "p2": {"serviceName": "orders-db"},
            },
            "spans": [
                {
                    "processID": "p1",
                    "operationName": "POST /orders",
                    "tags": [{"key": "span.kind", "value": "server"}],
                },
                {
                    "processID": "p1",
                    "operationName": "pay",
                    "tags": [
                        {"key": "span.kind", "value": "client"},
                        {"key": "peer.service", "value": "payment"},
                        {"key": "http.request.size", "value": "120"},
                        {"key": "http.response.size", "value": "45"},
                    ],
                },
                {
                    "processID": "p1",
                    "operationName": "save",
                    "tags": [
                        {"key": "span.kind", "value": "client"},
                        {"key": "peer.service", "value": "orders-db"},
                    ],
                },
                {
                    "processID": "p2",
                    "operationName": "find",
                    "tags": [
                        {"key": "span.kind", "value": "client"},
                        {"key": "http.url", "value": "amqp://rabbitmq:5672/"},
                    ],
                },
            ],
        }
    ]
}


class EdgeTests(unittest.TestCase):
    def test_client_span_becomes_a_directed_edge(self):
        edges = edges_from_jaeger(SPAN)
        self.assertEqual(edges[0]["source"], "orders")
        self.assertEqual(edges[0]["target"], "payment")
        self.assertEqual(edges[0]["calls"], 1)
        self.assertEqual(edges[0]["bytes"], 165)

    def test_server_span_does_not_invent_a_caller(self):
        edges = edges_from_jaeger(SPAN)
        self.assertNotIn("POST /orders", [edge["target"] for edge in edges])

    def test_database_and_broker_are_not_application_edges(self):
        edges = edges_from_jaeger(SPAN)
        targets = [edge["target"] for edge in edges]
        self.assertNotIn("orders-db", targets)
        self.assertNotIn("rabbitmq", targets)

    def test_zipkin_client_span_uses_http_host_not_peer_service(self):
        payload = {
            "data": [
                {
                    "processes": {"p3": {"serviceName": "orders"}},
                    "spans": [
                        {
                            "processID": "p3",
                            "operationName": "http:/cards/1",
                            "tags": [
                                {"key": "span.kind", "value": "client"},
                                {"key": "peer.service", "value": "orders"},
                                {"key": "http.url", "value": "http://user/cards/1"},
                            ],
                        }
                    ],
                }
            ]
        }
        edges = edges_from_jaeger(payload)
        self.assertEqual(
            edges,
            [
                {
                    "source": "orders",
                    "target": "user",
                    "calls": 1,
                    "bytes": None,
                    "bytes_peticion": None,
                    "bytes_respuesta": None,
                    "spans_con_tamano": 0,
                    "protocolos": ["http"],
                }
            ],
        )

    def test_missing_size_is_not_a_zero(self):
        payload = {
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
        edges = edges_from_jaeger(payload)
        self.assertEqual(edges[0]["target"], "payment")
        self.assertIsNone(edges[0]["bytes"])

    def test_queue_master_is_not_an_application_edge(self):
        payload = {
            "data": [
                {
                    "processes": {"p1": {"serviceName": "shipping"}},
                    "spans": [
                        {
                            "processID": "p1",
                            "operationName": "publish",
                            "tags": [
                                {"key": "span.kind", "value": "client"},
                                {"key": "peer.service", "value": "queue-master"},
                            ],
                        }
                    ],
                }
            ]
        }
        edges = edges_from_jaeger(payload)
        self.assertEqual(edges, [])


def _client(url, request=None, response=None):
    tags = [{"key": "span.kind", "value": "client"}, {"key": "http.url", "value": url}]
    if request is not None:
        tags.append({"key": "http.request.size", "value": str(request)})
    if response is not None:
        tags.append({"key": "http.response.size", "value": str(response)})
    return {"processID": "p1", "operationName": "call", "tags": tags}


def _payload(*spans):
    return {"data": [{"processes": {"p1": {"serviceName": "orders"}}, "spans": list(spans)}]}


class EdgeByteTests(unittest.TestCase):
    """B(e) is the request body plus the response body of every client span."""

    def test_edge_bytes_add_request_and_response(self):
        edges = edges_from_jaeger(_payload(_client("http://user/customers/1", 0, 412)))
        self.assertEqual(edges[0]["bytes"], 412)
        self.assertEqual(edges[0]["bytes_peticion"], 0)
        self.assertEqual(edges[0]["bytes_respuesta"], 412)
        self.assertEqual(edges[0]["spans_con_tamano"], 1)

    def test_edge_bytes_sum_over_spans(self):
        edges = edges_from_jaeger(
            _payload(
                _client("http://payment/paymentAuth", 304, 60),
                _client("http://payment/paymentAuth", 304, 61),
            )
        )
        self.assertEqual(edges[0]["calls"], 2)
        self.assertEqual(edges[0]["bytes_peticion"], 608)
        self.assertEqual(edges[0]["bytes_respuesta"], 121)
        self.assertEqual(edges[0]["bytes"], 729)
        self.assertEqual(edges[0]["spans_con_tamano"], 2)

    def test_a_get_with_empty_body_still_counts_its_response(self):
        # The first tag is the request size. A zero there must not hide the response.
        edges = edges_from_jaeger(_payload(_client("http://carts/carts/1/items", 0, 250)))
        self.assertEqual(edges[0]["bytes"], 250)

    def test_span_without_response_tag_leaves_the_edge_without_bytes(self):
        edges = edges_from_jaeger(
            _payload(
                _client("http://user/addresses/1", 0, 300),
                _client("http://user/addresses/1", 0, None),
            )
        )
        self.assertEqual(edges[0]["calls"], 2)
        self.assertIsNone(edges[0]["bytes"])
        self.assertEqual(edges[0]["spans_con_tamano"], 1)

    def test_span_without_request_tag_leaves_the_edge_without_bytes(self):
        edges = edges_from_jaeger(
            _payload(
                _client("http://shipping/shipping", 79, 120),
                _client("http://shipping/shipping", None, 120),
            )
        )
        self.assertIsNone(edges[0]["bytes"])
        self.assertIsNone(edges[0]["bytes_peticion"])
        self.assertIsNone(edges[0]["bytes_respuesta"])
        self.assertEqual(edges[0]["spans_con_tamano"], 1)

    def test_empty_size_tag_is_absent_not_zero(self):
        span = _client("http://user/cards/1", 0, None)
        span["tags"].append({"key": "http.response.size", "value": ""})
        edges = edges_from_jaeger(_payload(span))
        self.assertIsNone(edges[0]["bytes"])




def _grpc_trace(service, *client_tags):
    return {
        "data": [
            {
                "processes": {"p1": {"serviceName": service}},
                "spans": [
                    {"processID": "p1", "tags": [{"key": "span.kind", "value": "client"}, *tags]}
                    for tags in client_tags
                ],
            }
        ]
    }


def _tag(key, value):
    return {"key": key, "value": value}


class GrpcEdgeTests(unittest.TestCase):
    """OpenTelemetry gRPC client spans carry no http.url; the target is the gRPC service."""

    def test_go_style_span_takes_the_service_from_rpc_method(self):
        payload = _grpc_trace("frontend", [_tag("rpc.method", "hipstershop.CartService/GetCart"), _tag("rpc.system.name", "grpc")])
        rows = edges_from_jaeger(payload)
        self.assertEqual([(row["source"], row["target"], row["calls"]) for row in rows], [("frontend", "cartservice", 1)])

    def test_python_style_span_takes_the_service_from_rpc_service(self):
        payload = _grpc_trace(
            "recommendationservice",
            [_tag("rpc.service", "hipstershop.ProductCatalogService"), _tag("rpc.method", "ListProducts")],
            [_tag("rpc.method", "/hipstershop.ProductCatalogService/GetProduct")],
        )
        rows = edges_from_jaeger(payload)
        self.assertEqual(
            [(row["source"], row["target"], row["calls"]) for row in rows],
            [("recommendationservice", "productcatalogservice", 2)],
        )

    def test_trace_exporter_calls_are_not_application_edges(self):
        payload = _grpc_trace(
            "checkoutservice",
            [_tag("rpc.method", "opentelemetry.proto.collector.trace.v1.TraceService/Export")],
            [_tag("rpc.method", "hipstershop.PaymentService/Charge")],
        )
        rows = edges_from_jaeger(payload)
        self.assertEqual([(row["source"], row["target"]) for row in rows], [("checkoutservice", "paymentservice")])

    def test_grpc_edge_without_size_tags_has_no_bytes(self):
        payload = _grpc_trace("frontend", [_tag("rpc.method", "hipstershop.AdService/GetAds")])
        row = edges_from_jaeger(payload)[0]
        self.assertIsNone(row["bytes"])
        self.assertEqual(row["spans_con_tamano"], 0)

    def test_grpc_size_tags_give_the_edge_its_bytes(self):
        payload = _grpc_trace(
            "frontend",
            [_tag("rpc.method", "hipstershop.ProductCatalogService/GetProduct"), _tag("rpc.request.size", 12), _tag("rpc.response.size", "150")],
            [_tag("rpc.method", "hipstershop.ProductCatalogService/ListProducts"), _tag("rpc.request.size", "0"), _tag("rpc.response.size", 1365)],
        )
        row = edges_from_jaeger(payload)[0]
        self.assertEqual((row["calls"], row["spans_con_tamano"]), (2, 2))
        self.assertEqual((row["bytes_peticion"], row["bytes_respuesta"], row["bytes"]), (12, 1515, 1527))

    def test_a_grpc_span_with_one_size_leaves_the_edge_without_bytes(self):
        payload = _grpc_trace(
            "frontend",
            [_tag("rpc.method", "hipstershop.CartService/GetCart"), _tag("rpc.request.size", "38"), _tag("rpc.response.size", "35")],
            [_tag("rpc.method", "hipstershop.CartService/GetCart"), _tag("rpc.request.size", "38")],
        )
        row = edges_from_jaeger(payload)[0]
        self.assertIsNone(row["bytes"])
        self.assertEqual(row["spans_con_tamano"], 1)

    def test_http_size_tags_win_over_the_grpc_aliases(self):
        payload = _grpc_trace(
            "frontend",
            [_tag("rpc.method", "hipstershop.CartService/GetCart"), _tag("http.request.size", "7"), _tag("rpc.request.size", "38"),
             _tag("rpc.response.size", "35")],
        )
        row = edges_from_jaeger(payload)[0]
        self.assertEqual((row["bytes_peticion"], row["bytes_respuesta"]), (7, 35))

    def test_a_bad_grpc_size_names_its_tag(self):
        payload = _grpc_trace("frontend", [_tag("rpc.method", "hipstershop.AdService/GetAds"), _tag("rpc.request.size", "-1"),
                                          _tag("rpc.response.size", "3")])
        with self.assertRaisesRegex(ValueError, "rpc.request.size"):
            edges_from_jaeger(payload)

    def test_method_without_a_service_gives_no_edge(self):
        payload = _grpc_trace("frontend", [_tag("rpc.method", "GetAds")])
        self.assertEqual(edges_from_jaeger(payload), [])

    def test_http_target_still_wins_over_rpc_attributes(self):
        payload = _grpc_trace("orders", [_tag("http.url", "http://user/customers/1"), _tag("rpc.method", "x.CartService/Get")])
        self.assertEqual([row["target"] for row in edges_from_jaeger(payload)], ["user"])


class FormatTests(unittest.TestCase):
    """A payload the reader does not recognize is invalid data, not a graph without edges."""

    def test_otlp_json_is_rejected_and_named(self):
        with self.assertRaisesRegex(ValueError, "OTLP"):
            edges_from_jaeger({"resourceSpans": [{"scopeSpans": []}]})

    def test_a_list_is_rejected_instead_of_a_traceback(self):
        with self.assertRaisesRegex(ValueError, "formato no reconocido"):
            edges_from_jaeger([])

    def test_jaeger_errors_are_reported(self):
        with self.assertRaisesRegex(ValueError, "service not found"):
            edges_from_jaeger({"data": None, "errors": [{"code": 400, "msg": "service not found"}]})

    def test_an_empty_answer_is_still_a_valid_payload(self):
        self.assertEqual(edges_from_jaeger({"data": []}), [])

    def test_a_size_that_is_not_a_whole_number_names_the_tag(self):
        span = {
            "processID": "p1",
            "tags": [
                {"key": "span.kind", "value": "client"},
                {"key": "http.url", "value": "http://payment/x"},
                {"key": "http.request.size", "value": "12.5"},
                {"key": "http.response.size", "value": "4"},
            ],
        }
        payload = {"data": [{"processes": {"p1": {"serviceName": "orders"}}, "spans": [span]}]}
        with self.assertRaisesRegex(ValueError, "http.request.size"):
            edges_from_jaeger(payload)

    def test_a_negative_size_is_rejected(self):
        span = {
            "processID": "p1",
            "tags": [
                {"key": "span.kind", "value": "client"},
                {"key": "http.url", "value": "http://payment/x"},
                {"key": "http.request.size", "value": "-1"},
                {"key": "http.response.size", "value": "4"},
            ],
        }
        payload = {"data": [{"processes": {"p1": {"serviceName": "orders"}}, "spans": [span]}]}
        with self.assertRaisesRegex(ValueError, "http.request.size"):
            edges_from_jaeger(payload)


class IdentityTests(unittest.TestCase):
    """Who is at each end of an edge, and how many times it was called."""

    def test_a_repeated_trace_is_counted_once(self):
        span = {**_client("http://payment/paymentAuth", 10, 5), "traceID": "t1", "spanID": "s1"}
        trace = {"traceID": "t1", "processes": {"p1": {"serviceName": "orders"}}, "spans": [span]}
        edges = edges_from_jaeger({"data": [trace, dict(trace)]})
        self.assertEqual(edges[0]["calls"], 1)
        self.assertEqual(edges[0]["bytes"], 15)

    def test_distinct_spans_of_one_trace_all_count(self):
        spans = [{**_client("http://user/x"), "traceID": "t1", "spanID": f"s{i}"} for i in range(3)]
        edges = edges_from_jaeger(_payload(*spans))
        self.assertEqual(edges[0]["calls"], 3)

    def test_spans_without_identifiers_are_not_merged(self):
        edges = edges_from_jaeger(_payload(_client("http://user/x"), _client("http://user/x")))
        self.assertEqual(edges[0]["calls"], 2)

    def test_a_literal_ip_host_is_not_a_service(self):
        for url in ("http://10.244.2.15:8080/x", "http://[fd00::1]:8080/x", "http://localhost:8080/x"):
            with self.subTest(url=url):
                self.assertEqual(edges_from_jaeger(_payload(_client(url))), [])

    def test_a_literal_ip_host_falls_back_to_a_named_tag(self):
        span = _client("http://10.244.2.15:8080/x")
        span["tags"].append({"key": "peer.hostname", "value": "payment.sock-shop.svc"})
        self.assertEqual(edges_from_jaeger(_payload(span))[0]["target"], "payment")

    def test_a_service_calling_itself_is_not_an_edge(self):
        self.assertEqual(edges_from_jaeger(_payload(_client("http://orders/orders/1"))), [])


class ProtocolTests(unittest.TestCase):
    """The reader keeps the protocol the source reports for each edge."""

    def test_http_spans_report_http(self):
        self.assertEqual(edges_from_jaeger(_payload(_client("http://user/x")))[0]["protocolos"], ["http"])

    def test_grpc_spans_report_their_rpc_system(self):
        for key in ("rpc.system", "rpc.system.name"):
            with self.subTest(key=key):
                payload = _grpc_trace("frontend", [_tag("rpc.method", "hipstershop.CartService/GetCart"), _tag(key, "grpc")])
                self.assertEqual(edges_from_jaeger(payload)[0]["protocolos"], ["grpc"])

    def test_a_span_without_protocol_tags_reports_none(self):
        span = {"processID": "p1", "tags": [{"key": "span.kind", "value": "client"}, {"key": "peer.hostname", "value": "user"}]}
        self.assertEqual(edges_from_jaeger(_payload(span))[0]["protocolos"], [])



def _cliente(span_id, servicio, **etiquetas):
    tags = [{"key": "span.kind", "value": "client"}] + [{"key": k.replace("_", "."), "value": v} for k, v in etiquetas.items()]
    return {"traceID": "t", "spanID": span_id, "processID": servicio, "tags": tags}


class DescartesTests(unittest.TestCase):
    """The reader counts every span it leaves out, by reason, without changing the edges."""

    def test_each_reason_is_counted(self):
        payload = {
            "data": [
                {
                    "processes": {"orders": {"serviceName": "orders"}, "nadie": {}},
                    "spans": [
                        {"traceID": "t", "spanID": "s0", "processID": "orders", "tags": [{"key": "span.kind", "value": "server"}]},
                        _cliente("s1", "orders", http_url="http://user/x"),
                        _cliente("s1", "orders", http_url="http://user/x"),
                        _cliente("s2", "orders"),
                        _cliente("s3", "orders", http_url="http://orders-db/x"),
                        _cliente("s4", "orders", http_url="http://orders/x"),
                        _cliente("s5", "nadie", http_url="http://user/x"),
                    ],
                }
            ]
        }
        edges, descartes = aristas_y_descartes(payload)
        self.assertEqual(edges, edges_from_jaeger(payload))
        self.assertEqual([(e["source"], e["target"], e["calls"]) for e in edges], [("orders", "user", 1)])
        self.assertEqual(
            descartes,
            {
                "auto_llamada": 1,
                "destino_no_resuelto": 1,
                "duplicados": 1,
                "infraestructura": 1,
                "no_cliente": 1,
                "sin_servicio": 1,
            },
        )

    def test_destination_strategy_is_named(self):
        self.assertEqual(destino_de_etiquetas({"http.url": "http://user:80/x"}), ("user", "anfitrion"))
        self.assertEqual(destino_de_etiquetas({"rpc.method": "hipstershop.CartService/GetCart"}), ("cartservice", "rpc"))
        self.assertEqual(destino_de_etiquetas({"http.url": "http://10.0.0.1/x", "peer.service": "pay:80"}), ("pay", "peer"))
        self.assertIsNone(destino_de_etiquetas({"http.url": "http://10.0.0.1/x"}))


if __name__ == "__main__":
    unittest.main()
