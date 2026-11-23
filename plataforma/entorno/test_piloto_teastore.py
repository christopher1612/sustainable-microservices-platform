"""Pruebas del piloto de TeaStore (`piloto_teastore.py`): la relectura declarada y el recálculo versionado."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import piloto_teastore as p  # noqa: E402


def _span(ident, proceso, padre=None, inicio=1_000, duracion=1_000):
    return {"traceID": "t", "spanID": ident, "operationName": "op", "processID": proceso, "startTime": inicio,
            "duration": duracion, "logs": [], "references": [{"refType": "CHILD_OF", "traceID": "t", "spanID": padre}] if padre else [],
            "tags": [{"key": "span.kind", "type": "string", "value": "client"}]}


VOLCADO = {"data": [{"traceID": "t", "warnings": None,
                     "processes": {"p1": {"serviceName": "tools.descartes.teastore.webui", "tags": []},
                                   "p2": {"serviceName": "tools.descartes.teastore.persistence", "tags": []},
                                   "p3": {"serviceName": "tools.descartes.teastore.auth", "tags": []}},
                     "spans": [_span("a", "p1", duracion=9_000), _span("b", "p2", "a", 2_000), _span("c", "p2", "a", 4_000),
                               _span("d", "p3", "a", 6_000), _span("e", "p2", "d", 6_500, 500)]}]}


def _etiquetas(span):
    return {e["key"]: e["value"] for e in span["tags"]}


class Relectura(unittest.TestCase):
    def setUp(self):
        self.t = p.releer(VOLCADO)["data"][0]
        self.por_id = {s["spanID"]: s for s in self.t["spans"]}

    def test_raiz_de_webui_servidor_con_la_firma_de_lo_que_llama(self):
        raiz = _etiquetas(self.por_id["a"])
        self.assertEqual((raiz["span.kind"], raiz["http.path"]), ("server", "/auth+persistence"))
        self.assertEqual(self.por_id["a"]["references"], [])

    def test_cada_par_padre_hijo_entre_procesos_es_una_llamada(self):
        clientes = [s for s in self.t["spans"] if _etiquetas(s)["span.kind"] == "client"]
        self.assertEqual(len(clientes), 4)
        for hijo in ("b", "c", "d", "e"):
            servidor = self.por_id[hijo]
            cliente = self.por_id[servidor["references"][0]["spanID"]]
            e = _etiquetas(cliente)
            self.assertEqual(e["span.kind"], "client")
            self.assertEqual(e["peer.service"], self.t["processes"][servidor["processID"]]["serviceName"])
            self.assertEqual((cliente["startTime"], cliente["duration"]), (servidor["startTime"], servidor["duration"]))
            self.assertEqual(_etiquetas(servidor)["span.kind"], "server")
        # La llamada de auth a persistence nace en el proceso de auth, hija de su span.
        cliente_e = self.por_id[self.por_id["e"]["references"][0]["spanID"]]
        self.assertEqual((cliente_e["processID"], cliente_e["references"][0]["spanID"]), ("p3", "d"))

    def test_resolucion_declarada_y_entrada_intacta(self):
        self.assertTrue(all(_etiquetas(s)["trazado.resolucion_us"] == 1000 for s in self.t["spans"]))
        self.assertEqual(_etiquetas(VOLCADO["data"][0]["spans"][0]), {"span.kind": "client"})


class Versionado(unittest.TestCase):
    def test_el_recalculo_coincide_con_el_versionado(self):
        p.main(["--check"])


if __name__ == "__main__":
    unittest.main()
