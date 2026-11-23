import hashlib
import tempfile
import unittest
from pathlib import Path

if __package__:
    from .diagnostico_boutique import completitud, frontend_5xx, no_disponibles, reinicios, verificar_sha256
else:
    from diagnostico_boutique import completitud, frontend_5xx, no_disponibles, reinicios, verificar_sha256


def deploy(name, replicas, available):
    status = {} if available is None else {"availableReplicas": available}
    return {"metadata": {"name": name}, "spec": {"replicas": replicas}, "status": status}


def span(service_pid, kind, status_key=None, status=None):
    tags = [{"key": "span.kind", "value": kind}]
    if status_key:
        tags.append({"key": status_key, "value": status})
    return {"spanID": f"{service_pid}{kind}{status}", "processID": service_pid, "startTime": 1, "tags": tags}


def payload(*spans):
    return {
        "data": [
            {
                "traceID": "t1",
                "processes": {"p1": {"serviceName": "frontend"}, "p2": {"serviceName": "checkoutservice"}},
                "spans": list(spans),
            }
        ]
    }


class ChecksumTests(unittest.TestCase):
    def test_matching_manifest_returns_its_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "m.yaml"
            path.write_bytes(b"kind: Deployment\n")
            esperado = hashlib.sha256(b"kind: Deployment\n").hexdigest()
            self.assertEqual(verificar_sha256(path, esperado), esperado)

    def test_mismatching_manifest_stops_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "m.yaml"
            path.write_bytes(b"kind: Deployment\n# altered\n")
            with self.assertRaises(RuntimeError):
                verificar_sha256(path, hashlib.sha256(b"kind: Deployment\n").hexdigest())


class AvailabilityTests(unittest.TestCase):
    def test_deployment_below_its_replicas_or_at_zero_is_unavailable(self):
        items = [
            deploy("frontend", 1, 1),
            deploy("cartservice", 1, 0),
            deploy("adservice", 1, None),
            deploy("loadgenerator", 0, None),
        ]
        self.assertEqual(no_disponibles(items), ["adservice", "cartservice", "loadgenerator"])

    def test_restart_or_replaced_pod_is_reported(self):
        antes = {"frontend-a": 0, "cartservice-a": 1, "adservice-a": 0}
        despues = {"frontend-a": 0, "cartservice-a": 2, "adservice-b": 0}
        self.assertEqual(reinicios(antes, despues), ["adservice-a", "adservice-b", "cartservice-a"])

    def test_unchanged_pods_report_nothing(self):
        self.assertEqual(reinicios({"frontend-a": 3}, {"frontend-a": 3}), [])


class Frontend5xxTests(unittest.TestCase):
    def test_counts_frontend_server_spans_with_status_500_or_more(self):
        p = payload(
            span("p1", "server", "http.response.status_code", "503"),
            span("p1", "server", "http.response.status_code", "200"),
            span("p1", "server", "http.response.status_code", "302"),
            span("p1", "server", "http.status_code", "500"),
        )
        self.assertEqual(frontend_5xx(p), 2)

    def test_ignores_client_spans_and_other_services(self):
        p = payload(
            span("p1", "client", "http.response.status_code", "500"),
            span("p2", "server", "http.response.status_code", "500"),
            span("p1", "server"),
        )
        self.assertEqual(frontend_5xx(p), 0)


class CompletitudTests(unittest.TestCase):
    def test_all_three_conditions_hold(self):
        result = completitud([], [], 0, [])
        self.assertTrue(result["completo"])
        self.assertEqual(result["motivos"], [])
        self.assertEqual(set(result["condiciones"].values()), {True})

    def test_unavailable_deployment_fails_condition_1(self):
        result = completitud(["cartservice"], [], 0, [])
        self.assertFalse(result["completo"])
        self.assertFalse(result["condiciones"]["despliegues_disponibles"])
        self.assertEqual(result["motivos"], ["despliegue no disponible en la meseta: cartservice"])

    def test_restart_fails_condition_1(self):
        result = completitud([], ["adservice-a"], 0, [])
        self.assertFalse(result["completo"])
        self.assertEqual(result["motivos"], ["pod reiniciado o reemplazado en la meseta: adservice-a"])

    def test_frontend_5xx_fails_condition_2(self):
        result = completitud([], [], 3, [])
        self.assertFalse(result["completo"])
        self.assertFalse(result["condiciones"]["frontend_sin_5xx"])
        self.assertEqual(result["motivos"], ["3 spans servidor del frontend con HTTP >= 500 en la meseta"])

    def test_truncated_read_fails_condition_3(self):
        result = completitud([], [], 0, ["frontend"])
        self.assertFalse(result["completo"])
        self.assertFalse(result["condiciones"]["jaeger_sin_truncar"])
        self.assertEqual(result["motivos"], ["lectura de Jaeger truncada en: frontend"])

    def test_every_failing_condition_keeps_its_reason(self):
        result = completitud(["frontend"], [], 1, ["currencyservice"])
        self.assertEqual(len(result["motivos"]), 3)


if __name__ == "__main__":
    unittest.main()
