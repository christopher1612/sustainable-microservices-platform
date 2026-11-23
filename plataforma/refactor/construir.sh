#!/usr/bin/env bash
# Rebuild the thesis images from the repository.
#
#   plataforma/refactor/construir.sh [--cargar] IMAGEN...
#
# IMAGEN is one of:
#   orders-obs      tesis-orders-obs:0.4.7     upstream orders 0.4.7 + observation overlay (sizes,
#                                              response hash, Content-Encoding, pod name)
#   orders-r2-obs   tesis-orders-r2-obs:0.4.7  upstream orders 0.4.7 + R2 overlay + size tags
#   orders-r4-obs   tesis-orders-r4-obs:0.4.7  orders-obs with the R4 field projection
#   user-r2         tesis-user-r2:0.4.7        weaveworksdemos/user:0.4.7 + checkout proxy
#   user-r2-pool    tesis-user-r2:0.4.7-pool   same build; the shared Transport (D11) is
#                                              enabled by POOL_IDLE_PER_HOST in the pod
#   user-r4         tesis-user-r4:0.4.7        weaveworksdemos/user:0.4.7 + R4 projection proxy
#   sondeo          tesis-sondeo:1.0           R3 polling/notification component
#   envio           tesis-envio:1.0            S4 constructed case: shipment status by polling or by notice (s4/)
#   v1              tesis-v1:1.0               V1 injection specimen: switchable antipatterns with known ground truth (v1/)
#   orders-ref      tesis-orders-ref:0.4.7     upstream orders 0.4.7, unchanged (Campaign 3 reference)
#   orders-r2n      tesis-orders-r2n:0.4.7     upstream orders 0.4.7 + native R2 overlay (exact address and card ids)
#   user-ref        tesis-user-ref:0.4.7       upstream user 0.4.7 rebuilt with Go 1.7 and glide.lock pins
#   user-r2n        tesis-user-r2n:0.4.7       same build + GET /customers/{id}/checkout read from user-db
#   orders-x        tesis-orders-x:0.4.7       orders-ref + run-time flags agregacion, proyeccion (x/)
#   orders-x-obs    tesis-orders-x-obs:0.4.7   orders-x + observation overlay, for structural censuses only
#   user-x          tesis-user-x:0.4.7         user-ref build + run-time flags lectura_descartada,
#                                              proyeccion, relleno_kib (x/); flag tests run in the build;
#                                              server spans tagged with k8s.pod.name
#   ob-*            Online Boutique v0.10.7 images (B0-B3): ob-SERVICE-x or ob-SERVICE-ref, with SERVICE
#                   frontend, checkoutservice, productcatalogservice or recommendationservice; built by
#                   boutique/construir.sh (tesis-ob-SERVICE:0.10.7-x|ref), which documents them
#
# --cargar imports each built image into every node of the kind cluster "tesis".
#
# Upstream orders is fetched at a fixed commit. Each overlay file replaces the
# upstream file of the same Java package and class name.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ORDERS_REPO="https://github.com/microservices-demo/orders.git"
ORDERS_TAG="0.4.7"
ORDERS_COMMIT="e97ec65"
USER_REPO="https://github.com/microservices-demo/user.git"
USER_TAG="0.4.7"
USER_COMMIT="1968fe0"
KIND_NODES=(tesis-control-plane tesis-worker tesis-worker2)

cargar=0
if [[ "${1:-}" == "--cargar" ]]; then
  cargar=1
  shift
fi
if [[ $# -eq 0 ]]; then
  sed -n '2,31p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

upstream_orders() {
  if [[ ! -d "$work/upstream" ]]; then
    git clone -q --branch "$ORDERS_TAG" --depth 1 "$ORDERS_REPO" "$work/upstream"
    local head
    head="$(git -C "$work/upstream" rev-parse --short=7 HEAD)"
    if [[ "$head" != "$ORDERS_COMMIT" ]]; then
      echo "upstream orders $ORDERS_TAG is $head, expected $ORDERS_COMMIT" >&2
      exit 1
    fi
  fi
}

# orders_context DEST OVERLAY_FILE...
orders_context() {
  local dest="$1"
  shift
  upstream_orders
  mkdir -p "$dest"
  cp -r "$work/upstream" "$dest/orders-src"
  rm -rf "$dest/orders-src/.git"
  local file pkg target
  for file in "$@"; do
    pkg="$(sed -n 's/^package \(.*\);/\1/p' "$file" | head -1)"
    target="$dest/orders-src/src/main/java/${pkg//.//}/$(basename "$file")"
    mkdir -p "$(dirname "$target")"
    cp "$file" "$target"
  done
}

# user_context DEST [OVERLAY_DIR]: upstream user 0.4.7, deps.sh and an optional overlay tree.
user_context() {
  local dest="$1" overlay="${2:-}" head
  if [[ ! -d "$work/upstream-user" ]]; then
    git clone -q --branch "$USER_TAG" --depth 1 "$USER_REPO" "$work/upstream-user"
    head="$(git -C "$work/upstream-user" rev-parse --short=7 HEAD)"
    if [[ "$head" != "$USER_COMMIT" ]]; then
      echo "upstream user $USER_TAG is $head, expected $USER_COMMIT" >&2
      exit 1
    fi
  fi
  mkdir -p "$dest"
  cp -r "$work/upstream-user" "$dest/user-src"
  rm -rf "$dest/user-src/.git"
  cp "$HERE/r2n/deps.sh" "$dest/deps.sh"
  if [[ -n "$overlay" ]]; then
    cp -r "$overlay"/. "$dest/user-src/"
  fi
}

build() {
  local name="$1" image context dockerfile
  case "$name" in
    orders-obs)
      image="tesis-orders-obs:0.4.7"
      context="$work/$name"
      orders_context "$context" \
        "$HERE/observacion/RestProxyTemplate.java" \
        "$HERE/observacion/SizeTagInterceptor.java" \
        "$HERE/observacion/InstanceTagInterceptor.java" \
        "$HERE/observacion/ObservationWebConfig.java" \
        "$HERE/observacion/AsyncGetService.java"
      dockerfile="$HERE/observacion/Dockerfile"
      ;;
    orders-r2-obs)
      image="tesis-orders-r2-obs:0.4.7"
      context="$work/$name"
      orders_context "$context" "$HERE"/r2/orders-src/*.java
      dockerfile="$HERE/observacion/Dockerfile.r2"
      ;;
    orders-r4-obs)
      image="tesis-orders-r4-obs:0.4.7"
      context="$work/$name"
      orders_context "$context" \
        "$HERE/observacion/RestProxyTemplate.java" \
        "$HERE/observacion/SizeTagInterceptor.java" \
        "$HERE/observacion/InstanceTagInterceptor.java" \
        "$HERE/observacion/ObservationWebConfig.java" \
        "$HERE/observacion/AsyncGetService.java" \
        "$HERE"/r4/orders-src/*.java
      dockerfile="$HERE/observacion/Dockerfile.r2"
      ;;
    user-r2)
      image="tesis-user-r2:0.4.7"
      context="$HERE/r2"
      dockerfile="$HERE/r2/user.Dockerfile"
      ;;
    user-r2-pool)
      image="tesis-user-r2:0.4.7-pool"
      context="$HERE/r2"
      dockerfile="$HERE/r2/user.Dockerfile"
      ;;
    user-r4)
      image="tesis-user-r4:0.4.7"
      context="$HERE/r4"
      dockerfile="$HERE/r4/user.Dockerfile"
      ;;
    orders-ref)
      image="tesis-orders-ref:0.4.7"
      context="$work/$name"
      orders_context "$context"
      dockerfile="$HERE/observacion/Dockerfile"
      ;;
    orders-r2n)
      image="tesis-orders-r2n:0.4.7"
      context="$work/$name"
      orders_context "$context" \
        "$HERE/r2/orders-src/AsyncGetService.java" \
        "$HERE/r2/orders-src/Checkout.java" \
        "$HERE/r2n/orders-src/OrdersController.java"
      dockerfile="$HERE/observacion/Dockerfile"
      ;;
    user-ref)
      image="tesis-user-ref:0.4.7"
      context="$work/$name"
      user_context "$context"
      dockerfile="$HERE/r2n/user.Dockerfile"
      ;;
    user-r2n)
      image="tesis-user-r2n:0.4.7"
      context="$work/$name"
      user_context "$context" "$HERE/r2n/user-src"
      dockerfile="$HERE/r2n/user.Dockerfile"
      ;;
    orders-x)
      image="tesis-orders-x:0.4.7"
      context="$work/$name"
      orders_context "$context" "$HERE"/x/orders-src/*.java
      dockerfile="$HERE/observacion/Dockerfile"
      ;;
    orders-x-obs)
      image="tesis-orders-x-obs:0.4.7"
      context="$work/$name"
      orders_context "$context" "$HERE"/x/orders-src/*.java \
        "$HERE/observacion/RestProxyTemplate.java" \
        "$HERE/observacion/SizeTagInterceptor.java" \
        "$HERE/observacion/InstanceTagInterceptor.java" \
        "$HERE/observacion/ObservationWebConfig.java" \
        "$HERE/r2/orders-src/AsyncGetService.java"
      dockerfile="$HERE/observacion/Dockerfile"
      ;;
    user-x)
      image="tesis-user-x:0.4.7"
      context="$work/$name"
      user_context "$context" "$HERE/x/user-src"
      dockerfile="$HERE/x/user.Dockerfile"
      ;;
    sondeo)
      image="tesis-sondeo:1.0"
      context="$HERE/r3"
      dockerfile="$HERE/r3/Dockerfile"
      ;;
    envio)
      image="tesis-envio:1.0"
      context="$HERE/s4"
      dockerfile="$HERE/s4/Dockerfile"
      ;;
    v1)
      image="tesis-v1:1.0"
      context="$HERE/v1"
      dockerfile="$HERE/v1/Dockerfile"
      ;;
    ob-*)
      if [[ $cargar -eq 1 ]]; then
        "$HERE/boutique/construir.sh" --cargar "${name#ob-}"
      else
        "$HERE/boutique/construir.sh" "${name#ob-}"
      fi
      return
      ;;
    *)
      echo "unknown image: $name" >&2
      exit 2
      ;;
  esac
  docker build -q -f "$dockerfile" -t "$image" "$context"
  if [[ $cargar -eq 1 ]]; then
    for node in "${KIND_NODES[@]}"; do
      docker save "$image" | docker exec -i "$node" ctr -n k8s.io images import - >/dev/null
    done
    echo "loaded $image"
  fi
}

for name in "$@"; do
  build "$name"
done
