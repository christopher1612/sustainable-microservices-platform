# tesis_recomendacion_test.py (thesis, campaign B5): run at build time in the image of
# recommendationservice (python -m unittest tesis_recomendacion_test); a failure stops it.
#
# Equivalence of the flag solo_ids: ListRecommendations is called with the flag off and
# on, with the random state reset to the same seed before each call, on the nine ids of
# the catalogue of v0.10.7 and every request of 0 to 3 of those ids plus 2 000 random
# requests (with repetitions and unknown ids); the answers must be identical. The
# selection is random.sample over a list built from a set: within one process the order
# of that list depends only on the ids and their insertion order, which the flag keeps
# (ListProductIds returns the ids of ListProducts in the same order).

import itertools
import json
import random
import unittest
import urllib.request

import demo_pb2
import recommendation_server as rs
import tesis_recomendacion as tr

IDS = ["OLJCESPC7Z", "66VCHSJNUP", "1YMWWN1N4O", "L9ECAV7KIM", "2ZYFJ3GM2N", "0PUK6V6EV0",
       "LS4PSXUNUM", "9SIQT8TOJO", "6E92ZMYYFZ"]


class _Catalogo:
    """ListProducts as productcatalogservice answers it (only the ids matter here)."""

    def ListProducts(self, _):
        r = demo_pb2.ListProductsResponse()
        for i in IDS:
            r.products.add(id=i, name="n " + i, description="d", picture="/p.jpg", categories=["c"])
        return r


def _list_product_ids(_):
    return tr.ProductIds(ids=IDS)


class Equivalencia(unittest.TestCase):
    def setUp(self):
        rs.product_catalog_stub = _Catalogo()
        tr._list_product_ids = _list_product_ids
        self.servicio = rs.RecommendationService()

    def tearDown(self):
        tr.aplicar({"solo_ids": False, "catalogo_en_proceso": False})

    def recomendar(self, ids, solo, semilla, en_proceso=False):
        tr.aplicar({"solo_ids": solo, "catalogo_en_proceso": en_proceso})
        random.seed(semilla)
        return list(self.servicio.ListRecommendations(demo_pb2.ListRecommendationsRequest(user_id="u", product_ids=ids), None).product_ids)

    def test_misma_respuesta_con_la_misma_semilla(self):
        peticiones = [[]]
        for n in (1, 2, 3):
            peticiones += [list(p) for p in itertools.product(IDS, repeat=n)]
        rng = random.Random(20261115)
        for _ in range(2000):
            peticiones.append([rng.choice(IDS + ["XXXXXXXXXX"]) for _ in range(rng.randint(0, 12))])
        antes = dict(tr.llamadas()["por_rpc"])
        for k, ids in enumerate(peticiones):
            a, b = self.recomendar(ids, False, k), self.recomendar(ids, True, k)
            self.assertEqual(a, b, f"request {ids}")
            self.assertEqual(len(a), min(5, len(set(IDS) - set(ids))))
        despues = tr.llamadas()["por_rpc"]
        self.assertEqual(despues["ListProducts"] - antes.get("ListProducts", 0), len(peticiones))
        self.assertEqual(despues["ListProductIds"] - antes.get("ListProductIds", 0), len(peticiones))
        print(f"solo_ids: {len(peticiones)} requests, identical answers with the flag off and on")

    def test_catalogo_en_proceso(self):
        # B6: los identificadores de products.json, en el orden de ListProducts y sin llamada
        self.assertEqual(tr.ids_locales(), IDS)
        antes = tr.llamadas()["total"]
        rng = random.Random(20261116)
        for k in range(500):
            ids = [rng.choice(IDS) for _ in range(rng.randint(0, 4))]
            self.assertEqual(self.recomendar(ids, False, k), self.recomendar(ids, False, k, en_proceso=True), f"request {ids}")
        self.assertEqual(tr.llamadas()["total"] - antes, 500)  # solo las de la bandera apagada

    def test_tamano_de_las_respuestas(self):
        lista = _Catalogo().ListProducts(None)
        ids = _list_product_ids(None)
        self.assertEqual(tr.ProductIds.FromString(ids.SerializeToString()).ids, IDS)
        print(f"answers in this test: ListProducts {lista.ByteSize()} B, ListProductIds {ids.ByteSize()} B")


class PuntoDeControl(unittest.TestCase):
    def setUp(self):
        self.srv = tr.servir_admin(0)
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        tr.aplicar({"solo_ids": False, "catalogo_en_proceso": False})

    def pedir(self, ruta, cuerpo=None):
        datos = None if cuerpo is None else cuerpo.encode()
        req = urllib.request.Request(self.base + ruta, data=datos, method="POST" if datos is not None else "GET")
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            with e:
                return e.code, json.loads(e.read())

    def test_estado_y_cambios(self):
        self.assertEqual(self.pedir("/admin/estado"), (200, {"solo_ids": False, "catalogo_en_proceso": False}))
        self.assertEqual(self.pedir("/admin/brazo", '{"solo_ids": true}'), (200, {"solo_ids": True, "catalogo_en_proceso": False}))
        self.assertTrue(tr.solo_ids())
        for malo in ('{"solo_ids": "si"}', '{"otra": true}', '[1]', 'no es json'):
            codigo, _ = self.pedir("/admin/brazo", malo)
            self.assertEqual(codigo, 400, malo)
        self.assertTrue(tr.solo_ids())
        self.assertEqual(self.pedir("/admin/brazo")[0], 405)
        codigo, ll = self.pedir("/admin/llamadas")
        self.assertEqual(codigo, 200)
        self.assertIn("por_rpc", ll)


if __name__ == "__main__":
    unittest.main()
