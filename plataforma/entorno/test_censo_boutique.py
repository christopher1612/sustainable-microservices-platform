import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import censo_boutique as cb


def traza(tid, *spans):
    return {"traceID": tid, "processes": {"p1": {"serviceName": "frontend"}},
            "spans": [{"spanID": f"{tid}-{i}", "traceID": tid, "processID": "p1", "startTime": t, "tags": []} for i, t in enumerate(spans)]}


class Fusion(unittest.TestCase):
    def test_una_traza_repetida_entre_consultas_cuenta_una_vez(self):
        a = {"data": [traza("b", 10), traza("a", 5)]}
        b = {"data": [traza("a", 5), traza("c", 7)]}
        fundido = cb.fundir_trazas([a, b])
        self.assertEqual([t["traceID"] for t in fundido["data"]], ["a", "b", "c"])
        self.assertEqual(fundido["total"], 3)
        self.assertIsNone(fundido["errors"])

    def test_el_orden_de_las_consultas_no_cambia_el_documento(self):
        a, b = {"data": [traza("x", 1)]}, {"data": [traza("y", 2)]}
        self.assertEqual(cb.fundir_trazas([a, b]), cb.fundir_trazas([b, a]))

    def test_una_respuesta_con_errores_es_un_error(self):
        with self.assertRaises(ValueError):
            cb.fundir_trazas([{"data": None, "errors": [{"msg": "x"}]}])

    def test_intervalo_por_inicio_de_span(self):
        datos = {"data": [traza("a", 5, 15), traza("b", 20)]}
        dentro = cb.en_intervalo(datos, 10, 20)
        self.assertEqual([(t["traceID"], len(t["spans"])) for t in dentro["data"]], [("a", 1)])


class Contadores(unittest.TestCase):
    def test_suma_de_pods_y_llamadas_por_viaje_por_metodo(self):
        antes = cb.sumar_contadores({"checkoutservice": [{"por_servicio": {"emailservice": 3},
                                                          "por_metodo": {"/hipstershop.EmailService/SendOrderConfirmation": 3}}]})
        despues = cb.sumar_contadores({"checkoutservice": [
            {"por_servicio": {"emailservice": 13}, "por_metodo": {"/hipstershop.EmailService/SendOrderConfirmation": 13,
                                                                  "/opentelemetry.proto.collector.trace.v1.TraceService/Export": 4}},
            {"por_servicio": {"emailservice": 10}, "por_metodo": {"/hipstershop.EmailService/SendOrderConfirmation": 10}}]})
        self.assertEqual(despues["checkoutservice"]["por_servicio"]["emailservice"], 23)
        self.assertEqual(cb.diferencia_metodos(antes, despues, 20),
                         {"checkoutservice→hipstershop.EmailService/SendOrderConfirmation": 1.0})


if __name__ == "__main__":
    unittest.main()
