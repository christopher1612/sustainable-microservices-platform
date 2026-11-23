# Oráculo del catálogo en proceso (B6, R1 sobre productcatalogservice): graba las respuestas del
# servicio real para que catalogo_test.go las compare con el paquete catalogo sin clúster.
# Se ejecuta dentro de la imagen de recommendationservice (tiene grpc y demo_pb2) contra un
# contenedor de tesis-ob-productcatalogservice:0.10.7-x:
#
#   docker network create tesis-cat
#   docker run -d --rm --name pcat --network tesis-cat -e PORT=3550 -e DISABLE_PROFILER=1 \
#       tesis-ob-productcatalogservice:0.10.7-x
#   docker run --rm --network tesis-cat -u $(id -u):$(id -g) -v $PWD/catalogo.py:/recommendationservice/catalogo.py:ro \
#       -v $PWD/../fuentes/catalogo/testdata:/t --entrypoint python tesis-ob-recommendationservice:0.10.7-x \
#       catalogo.py /t/oraculo.json.gz
#
# (desde plataforma/refactor/boutique/oraculo).
#
# Guarda ListProducts, GetProduct de cada identificador (serializados y en base64) y el código y
# el mensaje del error de un identificador desconocido, con el código en la forma de Go.
import base64
import gzip
import json
import sys

import grpc
import demo_pb2
import demo_pb2_grpc

stub = demo_pb2_grpc.ProductCatalogServiceStub(grpc.insecure_channel("pcat:3550"))
lista = stub.ListProducts(demo_pb2.Empty())
b64 = lambda m: base64.b64encode(m.SerializeToString(deterministic=True)).decode()
out = {"ListProducts": b64(lista), "GetProduct": {}}
for p in lista.products:
    out["GetProduct"][p.id] = b64(stub.GetProduct(demo_pb2.GetProductRequest(id=p.id)))
try:
    stub.GetProduct(demo_pb2.GetProductRequest(id="XXXXXXXXXX"))
    raise SystemExit("an unknown id did not fail")
except grpc.RpcError as e:
    codigo = "".join(x.capitalize() for x in e.code().name.split("_"))
    out["desconocido"] = {"id": "XXXXXXXXXX", "codigo": codigo, "mensaje": e.details()}
with gzip.GzipFile(sys.argv[1], "wb", mtime=0) as f:
    f.write(json.dumps(out, sort_keys=True).encode())
print(json.dumps({"productos": len(lista.products), "ListProducts_B": lista.ByteSize(), "desconocido": out["desconocido"]}))
