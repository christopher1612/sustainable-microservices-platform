import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from entorno.frontend_trazas import censo


def span(sid, proceso, tipo, operacion, padre=None, url=None):
    tags = [{"key": "span.kind", "value": tipo}]
    if url:
        tags.append({"key": "http.url", "value": url})
    refs = [{"refType": "CHILD_OF", "traceID": "t", "spanID": padre}] if padre else []
    return {"spanID": sid, "processID": proceso, "operationName": operacion, "tags": tags, "references": refs}


def traza_pedido():
    """POST /orders: front-end -> user (enlazado) y -> orders (enlazado), orders -> user."""
    return {
        "traceID": "t",
        "processes": {"p1": {"serviceName": "front-end"}, "p2": {"serviceName": "user"}, "p3": {"serviceName": "orders"}},
        "spans": [
            span("s0", "p1", "server", "POST /orders"),
            span("c1", "p1", "client", "GET /customers/{id}", "s0", "http://user/customers/1"),
            span("u1", "p2", "server", "GET /customers", "c1"),
            span("c2", "p1", "client", "POST /orders", "s0", "http://orders/orders"),
            span("o1", "p3", "server", "post orders", "c2"),
            span("c3", "p3", "client", "get", "o1", "http://user/customers/1"),
            span("u2", "p2", "server", "GET /customers", "c3"),
            span("c4", "p1", "client", "GET /cards", "s0", "http://user/cards"),
        ],
    }


class Analisis(unittest.TestCase):
    def test_enlaces_raices_y_peticiones(self):
        r = censo.analizar({"data": [traza_pedido()]})
        self.assertEqual(r["enlaces"]["user"], {"clientes": 2, "padre_es_entrada": 2, "con_hijo_del_destino": 1})
        self.assertEqual(r["enlaces"]["orders"], {"clientes": 1, "padre_es_entrada": 1, "con_hijo_del_destino": 1})
        self.assertEqual(r["raices"], {"front-end: POST /orders": 1})
        self.assertEqual(r["clientes_hacia"], {"user": 3, "orders": 1})
        self.assertEqual(r["servidores_de"], {"front-end": 1, "user": 2, "orders": 1})
        self.assertEqual(censo.por_pedido(r["clientes_hacia"], 1), {"user": 3.0, "orders": 1.0})
        self.assertIsNone(censo.por_pedido({}, 0))


class MetricasUser(unittest.TestCase):
    def test_suma_por_ruta_sin_health(self):
        texto = "\n".join([
            "# HELP request_duration_seconds Time",
            'request_duration_seconds_bucket{isWS="false",method="GET",route="customers",status_code="200",le="1"} 9',
            'request_duration_seconds_count{isWS="false",method="GET",route="customers",status_code="200"} 10',
            'request_duration_seconds_count{isWS="false",method="GET",route="customers",status_code="500"} 2',
            'request_duration_seconds_count{isWS="false",method="GET",route="health",status_code="200"} 40',
            'request_duration_seconds_count{isWS="false",method="GET",route="login",status_code="200"} 5',
        ])
        self.assertEqual(censo.parse_peticiones_user(texto), {"GET customers": 12, "GET login": 5})
        self.assertEqual(censo.diferencia({"GET login": 5}, {"GET login": 8, "GET cards": 1}), {"GET cards": 1, "GET login": 3})


if __name__ == "__main__":
    unittest.main()
