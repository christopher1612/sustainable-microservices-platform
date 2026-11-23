# Prueba local de B5 (sin clúster): tesis-ob-productcatalogservice:0.10.7-x y
# tesis-ob-recommendationservice:0.10.7-x en una red de docker, y este cliente dentro de la
# imagen de recommendationservice (tiene grpc, demo_pb2 y tesis_recomendacion):
#
#   docker network create tesis-b5
#   docker run -d --rm --name pcat --network tesis-b5 -e PORT=3550 -e DISABLE_PROFILER=1 tesis-ob-productcatalogservice:0.10.7-x
#   docker run -d --rm --name rec --network tesis-b5 -e PORT=8080 -e PRODUCT_CATALOG_SERVICE_ADDR=pcat:3550 \
#       -e DISABLE_PROFILER=1 -e ENABLE_TRACING=0 tesis-ob-recommendationservice:0.10.7-x
#   docker run --rm --network tesis-b5 -v $PWD/solo_ids_local.py:/recommendationservice/cliente.py:ro \
#       --entrypoint python tesis-ob-recommendationservice:0.10.7-x cliente.py
#
# Compara ListProductIds con los identificadores de ListProducts en el servicio real, da los
# tamaños de las dos respuestas y pide 50 recomendaciones con solo_ids apagada, encendida y
# apagada otra vez, con los contadores de /admin/llamadas de cada fase. Las recomendaciones son
# aleatorias en el servicio: se comprueba que sean válidas (cinco distintas, del catálogo y fuera
# de la petición); la igualdad exacta con la misma semilla la da tesis_recomendacion_test.py.
import json, sys, urllib.request
import grpc, demo_pb2, demo_pb2_grpc
import tesis_recomendacion as tr

def admin(ruta, cuerpo=None):
    req = urllib.request.Request("http://rec:8081" + ruta, data=None if cuerpo is None else json.dumps(cuerpo).encode(),
                                 method="POST" if cuerpo is not None else "GET")
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

cat = grpc.insecure_channel("pcat:3550")
lista = demo_pb2_grpc.ProductCatalogServiceStub(cat).ListProducts(demo_pb2.Empty())
ids = cat.unary_unary("/hipstershop.ProductCatalogService/ListProductIds",
                      request_serializer=demo_pb2.Empty.SerializeToString,
                      response_deserializer=tr.ProductIds.FromString)(demo_pb2.Empty())
out = {"ids_iguales": [p.id for p in lista.products] == list(ids.ids),
       "ListProducts_B": lista.ByteSize(), "ListProductIds_B": ids.ByteSize()}
rec = demo_pb2_grpc.RecommendationServiceStub(grpc.insecure_channel("rec:8080"))
catalogo = set(p.id for p in lista.products)
out["fases"] = []
for solo in (False, True, False):
    admin("/admin/brazo", {"solo_ids": solo})
    antes = admin("/admin/llamadas")["por_rpc"]
    validas = 0
    for i in range(50):
        pedidos = sorted(catalogo)[i % 9: i % 9 + 1]
        r = list(rec.ListRecommendations(demo_pb2.ListRecommendationsRequest(user_id="u", product_ids=pedidos)).product_ids)
        validas += len(r) == 5 and len(set(r)) == 5 and set(r) <= catalogo - set(pedidos)
    despues = admin("/admin/llamadas")["por_rpc"]
    out["fases"].append({"solo_ids": solo, "peticiones": 50, "respuestas_validas": validas, "estado": admin("/admin/estado"),
                         "llamadas": {k: despues.get(k, 0) - antes.get(k, 0) for k in despues}})
print(json.dumps(out, indent=1))
