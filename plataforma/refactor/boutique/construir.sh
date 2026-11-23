#!/usr/bin/env bash
# Thesis images of Online Boutique v0.10.7 (campaigns B0 to B6), built from the
# upstream tag with the upstream Dockerfiles and toolchains.
#
#   plataforma/refactor/boutique/construir.sh [--cargar] [--contexto DIR] IMAGEN...
#
# IMAGEN is one of (or "todas" for the first four, "referencias" for the last four):
#   frontend-x                tesis-ob-frontend:0.10.7-x               flags lote, divisas_en_proceso and
#                                                                      catalogo_en_proceso (B6), and
#                                                                      the cache flags of B4 (cache_catalogo,
#                                                                      cache_divisas, cache_ttl_s, cache_max)
#                                                                      (POST /admin/brazo, GET /admin/estado),
#                                                                      gRPC sizes on the client spans
#   checkoutservice-x         tesis-ob-checkoutservice:0.10.7-x        the same flags (control point on
#                                                                      TESIS_ADMIN_PORT, 8081), sizes on
#                                                                      client and server spans
#   productcatalogservice-x   tesis-ob-productcatalogservice:0.10.7-x  + GetProducts(ids) (B2) and ListProductIds
#                                                                      (B5), sizes and pod name on the server spans
#   recommendationservice-x   tesis-ob-recommendationservice:0.10.7-x  sizes on the client spans (hooks); flag
#                                                                      solo_ids of B5 with its control point on
#                                                                      TESIS_ADMIN_PORT (8081)
#   frontend-ref, checkoutservice-ref, productcatalogservice-ref, recommendationservice-ref
#                             tesis-ob-SERVICE:0.10.7-ref              upstream unchanged, rebuilt with the
#                                                                      same chain (for the flag-off equivalence)
#
# What the x images add, file by file:
#   genproto/demo.proto.patch   GetProducts and GetProductsRequest (B2), ListProductIds and ProductIds
#                               (B5) in protos/demo.proto; genproto is
#                               regenerated for frontend, checkoutservice and productcatalogservice with
#                               protoc 3.6.1, protoc-gen-go 1.34.2 and protoc-gen-go-grpc 1.5.1
#                               (genproto/Dockerfile). Control first: regenerating the unchanged proto
#                               must give the versioned genproto byte for byte, or the build stops.
#   parches/SERVICE.patch       the edits to upstream files (all small; marked "thesis")
#   fuentes/comun/              tesis_observacion.go (stats.Handler with the sizes) and
#                               tesis_banderas.go (flags), copied into the Go services that use them
#   fuentes/SERVICE/            new files of each service, with their tests
#   fuentes/divisas/            the port of currencyservice's conversion (package divisas) with the
#                               upstream rate table copied in at build time, for frontend and checkout
#   fuentes/catalogo/           the catalogue read in process (package catalogo, B6) with the upstream
#                               products.json embedded, for frontend and checkout; its test compares it
#                               with answers recorded from the real service (oraculo/catalogo.py);
#                               recommendationservice gets products.json too (flag catalogo_en_proceso)
#   oraculo/main.go             the equivalence oracle, compiled inside the frontend module
# The Go tests of the thesis files run in the builder stage (go test -run Tesis and the
# package divisas, which replays 17 340 answers of the real currencyservice), and the Python
# tests of recommendationservice (tesis_recomendacion_test.py) in its final stage; a failure
# stops the build. The final stage is the upstream one with gcr.io/distroless/static pinned by digest.
#
# --cargar imports each built image into every node of the kind cluster "tesis".
# --contexto DIR leaves the build contexts in DIR (for inspection) instead of a temporary dir.
# OB_UPSTREAM=PATH uses a local clone instead of cloning; its HEAD must be the pinned commit.
# Every build appends its image id to plataforma/refactor/boutique/imagenes.jsonl.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
OB_REPO="https://github.com/GoogleCloudPlatform/microservices-demo.git"
OB_TAG="v0.10.7"
OB_COMMIT="5b608cb1dfe317d05e4f1bb8c99b7618452fde87"
DISTROLESS="gcr.io/distroless/static@sha256:1a64f46364620465ef9e9a8f5413757dfdf22695e050bbfd7303eeaf17a59383"
PROTOC_IMAGE="tesis-ob-protoc:3.6.1"
KIND_NODES=(tesis-control-plane tesis-worker tesis-worker2)
REGISTRO="$HERE/imagenes.jsonl"

cargar=0
work=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --cargar) cargar=1; shift ;;
    --contexto) mkdir -p "$2"; work="$(cd "$2" && pwd)"; shift 2 ;;
    *) break ;;
  esac
done
if [[ $# -eq 0 ]]; then
  sed -n '2,52p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
fi
if [[ -z "$work" ]]; then
  work="$(mktemp -d)"
  trap 'rm -rf "$work"' EXIT
fi

upstream() {
  if [[ -d "$work/upstream" ]]; then
    return
  fi
  if [[ -n "${OB_UPSTREAM:-}" ]]; then
    cp -r "$OB_UPSTREAM" "$work/upstream"
  else
    git clone -q --branch "$OB_TAG" --depth 1 "$OB_REPO" "$work/upstream"
  fi
  local head
  head="$(git -C "$work/upstream" rev-parse HEAD)"
  if [[ "$head" != "$OB_COMMIT" ]]; then
    echo "upstream Online Boutique is $head, expected $OB_COMMIT" >&2
    exit 1
  fi
}

# genproto_lote: the regenerated Go stubs with GetProducts, in $work/genproto-lote.
genproto_lote() {
  if [[ -d "$work/genproto-lote" ]]; then
    return
  fi
  upstream
  docker build -q -t "$PROTOC_IMAGE" "$HERE/genproto" >/dev/null
  local v
  for v in control lote; do
    mkdir -p "$work/proto-$v"
    cp "$work/upstream/protos/demo.proto" "$work/proto-$v/"
    if [[ $v == lote ]]; then
      patch -s -d "$work/proto-$v" -p2 < "$HERE/genproto/demo.proto.patch"
    fi
    # The versioned genproto of v0.10.7 was generated with go_package spelled
    # ".../miscroservices-demo/..." (it is inside the raw descriptor); the tag's proto
    # says "microservices-demo". The option is reproduced so the control is exact.
    sed -i 's#GoogleCloudPlatform/microservices-demo/hipstershop#GoogleCloudPlatform/miscroservices-demo/hipstershop#' \
      "$work/proto-$v/demo.proto"
    docker run --rm -u "$(id -u):$(id -g)" -v "$work:/w" "$PROTOC_IMAGE" "/w/proto-$v" "/w/genproto-$v" >/dev/null
  done
  local s
  for s in frontend checkoutservice productcatalogservice; do
    if ! diff -r -q "$work/genproto-control" "$work/upstream/src/$s/genproto" >/dev/null; then
      echo "control failed: regenerated genproto differs from upstream src/$s/genproto" >&2
      exit 1
    fi
  done
}

# contexto SERVICE VARIANT: build context of SERVICE (x or ref) in $work/SERVICE-VARIANT.
contexto() {
  local s="$1" v="$2" dest="$work/$1-$2"
  upstream
  rm -rf "$dest"
  cp -r "$work/upstream/src/$s" "$dest"
  sed "s#^FROM gcr.io/distroless/static\$#FROM $DISTROLESS#" "$work/upstream/src/$s/Dockerfile" > "$dest/Dockerfile"
  if [[ $v == ref ]]; then
    return
  fi
  patch -s -d "$dest" -p3 < "$HERE/parches/$s.patch"
  case "$s" in
    frontend|checkoutservice|productcatalogservice)
      genproto_lote
      cp "$work/genproto-lote/"*.go "$dest/genproto/"
      cp "$HERE/fuentes/comun/tesis_observacion.go" "$dest/"
      cp "$HERE/fuentes/$s/"*.go "$dest/"
      local pruebas="go test -vet=off -run Tesis ."
      if [[ $s != productcatalogservice ]]; then
        cp "$HERE/fuentes/comun/tesis_banderas.go" "$HERE/fuentes/comun/tesis_banderas_test.go" "$dest/"
        mkdir -p "$dest/divisas/testdata"
        cp "$HERE/fuentes/divisas/divisas.go" "$HERE/fuentes/divisas/divisas_test.go" "$dest/divisas/"
        cp "$HERE/fuentes/divisas/testdata/oraculo.json.gz" "$dest/divisas/testdata/"
        cp "$work/upstream/src/currencyservice/data/currency_conversion.json" "$dest/divisas/"
        pruebas="$pruebas ./divisas"
        # package catalogo (B6): the upstream products.json embedded, MODULO set to the service
        mkdir -p "$dest/catalogo/testdata"
        sed "s#MODULO#github.com/GoogleCloudPlatform/microservices-demo/src/$s#" "$HERE/fuentes/catalogo/catalogo.go" > "$dest/catalogo/catalogo.go"
        sed "s#MODULO#github.com/GoogleCloudPlatform/microservices-demo/src/$s#" "$HERE/fuentes/catalogo/catalogo_test.go" > "$dest/catalogo/catalogo_test.go"
        cp "$HERE/fuentes/catalogo/testdata/oraculo.json.gz" "$dest/catalogo/testdata/"
        cp "$work/upstream/src/productcatalogservice/products.json" "$dest/catalogo/"
        pruebas="$pruebas ./catalogo"
      fi
      if [[ $s == frontend ]]; then
        mkdir -p "$dest/tesis_oraculo"
        cp "$HERE/oraculo/main.go" "$dest/tesis_oraculo/"
      fi
      # Thesis tests in the builder stage, right after the sources are copied.
      awk -v t="RUN $pruebas" '{print} /^COPY \. \.$/ && !hecho {print t; hecho=1}' "$dest/Dockerfile" > "$dest/Dockerfile.t"
      mv "$dest/Dockerfile.t" "$dest/Dockerfile"
      ;;
    recommendationservice)
      cp "$HERE/fuentes/recommendationservice/"*.py "$dest/"
      cp "$work/upstream/src/productcatalogservice/products.json" "$dest/"  # B6: catalogo_en_proceso
      # Thesis tests (flag solo_ids of B5) in the final stage, right after the sources.
      awk '{print} /^COPY \. \.$/ && !hecho {print "RUN python -m unittest tesis_recomendacion_test"; hecho=1}' "$dest/Dockerfile" > "$dest/Dockerfile.t"
      mv "$dest/Dockerfile.t" "$dest/Dockerfile"
      ;;
  esac
}

build() {
  local name="$1" s v image
  s="${name%-*}"
  v="${name##*-}"
  case "$s" in
    frontend|checkoutservice|productcatalogservice|recommendationservice) ;;
    *) echo "unknown image: $name" >&2; exit 2 ;;
  esac
  case "$v" in
    x|ref) ;;
    *) echo "unknown variant: $name" >&2; exit 2 ;;
  esac
  image="tesis-ob-$s:0.10.7-$v"
  contexto "$s" "$v"
  docker build -q -t "$image" "$work/$s-$v" >/dev/null
  local id
  id="$(docker image inspect --format '{{.Id}}' "$image")"
  printf '{"imagen":"%s","id":"%s","fecha":"%s","upstream":"%s","parche_sha256":"%s"}\n' \
    "$image" "$id" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$OB_COMMIT" \
    "$( [[ $v == x ]] && sha256sum "$HERE/parches/$s.patch" | cut -c1-64 || echo -)" >> "$REGISTRO"
  echo "built $image $id"
  if [[ $cargar -eq 1 ]]; then
    local node
    for node in "${KIND_NODES[@]}"; do
      docker save "$image" | docker exec -i "$node" ctr -n k8s.io images import - >/dev/null
    done
    echo "loaded $image"
  fi
}

nombres=()
for n in "$@"; do
  case "$n" in
    todas) nombres+=(frontend-x checkoutservice-x productcatalogservice-x recommendationservice-x) ;;
    referencias) nombres+=(frontend-ref checkoutservice-ref productcatalogservice-ref recommendationservice-ref) ;;
    *) nombres+=("$n") ;;
  esac
done
for name in "${nombres[@]}"; do
  build "$name"
done
