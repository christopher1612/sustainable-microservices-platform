import unittest

from entorno.analisis_b2_lazo import nombre_versionado, tratada_divisas, tratadas_lote


def _r(id_, regla, estado, u, v):
    return {"id": id_, "regla": regla, "estado": estado, "alcance": {"u": u, "v": v}}


INFORME = {"resultados": [
    _r("R2|GET /cart|frontend->productcatalogservice", "R2", "emitida", "frontend", "productcatalogservice"),
    _r("R2|POST /cart/checkout|checkoutservice->productcatalogservice", "R2", "emitida", "checkoutservice", "productcatalogservice"),
    _r("R2|GET /cart|frontend->currencyservice", "R2", "emitida", "frontend", "currencyservice"),
    _r("R2|GET /|frontend->productcatalogservice", "R2", "no_emitida", "frontend", "productcatalogservice"),
    _r("R1|frontend->currencyservice", "R1", "abstenida", "frontend", "currencyservice"),
    _r("R1|frontend->productcatalogservice", "R1", "abstenida", "frontend", "productcatalogservice"),
]}


class LazoB2Tests(unittest.TestCase):
    def test_nombre_versionado(self):
        self.assertEqual(nombre_versionado("b2-viajes/censo-ref-jaeger.json.gz"), "b2CensoRefJaeger.json.gz")
        self.assertEqual(nombre_versionado("b2-viajes/censo-fin-jaeger.json.gz"), "b2CensoFinJaeger.json.gz")

    def test_tratadas_lote_solo_r2_emitidas_hacia_el_catalogo(self):
        self.assertEqual(tratadas_lote(INFORME), ["R2|GET /cart|frontend->productcatalogservice",
                                                  "R2|POST /cart/checkout|checkoutservice->productcatalogservice"])

    def test_tratada_divisas_es_r1_sobre_frontend_currencyservice(self):
        self.assertEqual(tratada_divisas(INFORME), ["R1|frontend->currencyservice"])


if __name__ == "__main__":
    unittest.main()
