#!/bin/sh
# Prueba local de S6 (sin clúster): tesis-user-x con user-db en una red de docker.
#
#   docker network create tesis-s6
#   docker run -d --rm --name user-db --network tesis-s6 weaveworksdemos/user-db:0.3.0
#   docker run -d --rm --name user --network tesis-s6 -e mongo=user-db:27017 -e MONGO_URL=mongodb://user-db:27017 \
#       -e MONGO_DB=users tesis-user-x:0.4.7
#   docker run --rm --network tesis-s6 -v $PWD/s6-local.sh:/prueba.sh:ro --entrypoint sh curlimages/curl:8.10.1 /prueba.sh
#
# Bytes de cuerpo de la lectura separada del cliente (como la pide orders) y de la lectura
# agregada, sin y con &campos=, en cuatro estados de relleno_kib y proyeccion. El cliente es el
# primero de la base de user-db 0.3.0 (no la cuenta carga-01 de las campañas): sus tamaños base
# difieren de los de los protocolos; lo que se comprueba son las diferencias.
U=http://user:80
c() { curl -s -o /dev/null -w '%{size_download}' "$@"; }
cid=$(curl -s $U/customers | sed 's/.*"id":"\([0-9a-f]*\)".*/\1/' | head -c 24)
aid=$(curl -s $U/customers/$cid/addresses | grep -o '"id":"[0-9a-f]*"' | head -1 | cut -d'"' -f4)
kid=$(curl -s $U/customers/$cid/cards | grep -o '"id":"[0-9a-f]*"' | head -1 | cut -d'"' -f4)
agr="$U/customers/$cid/checkout?addressId=$aid&cardId=$kid"
campos="&campos=firstName,lastName,username"
brazo() { curl -s -X POST -H 'Content-Type: application/json' -d "$1" $U/admin/brazo; echo; }
hal="Accept: application/hal+json"
for estado in '{"relleno_kib":0,"proyeccion":false}' '{"relleno_kib":16,"proyeccion":false}' '{"relleno_kib":16,"proyeccion":true}' '{"relleno_kib":0,"proyeccion":true}'; do
  echo "estado $(brazo "$estado")"
  sep=$(( $(c -H "$hal" "$U/customers/$cid$( [ "$(echo $estado | grep -c '"proyeccion":true')" = 1 ] && echo '?campos=firstName,lastName,username')") ))
  echo "  separada cliente (hal${campos:+, campos si proyeccion}): $sep B"
  echo "  agregada sin campos: $(c -H 'Accept: application/json' "$agr") B"
  echo "  agregada con campos: $(c -H 'Accept: application/json' "$agr$campos") B"
done
brazo '{"relleno_kib":0,"proyeccion":false}' >/dev/null
