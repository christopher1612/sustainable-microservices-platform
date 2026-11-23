#!/bin/sh
# generar.sh PROTODIR OUTDIR: the command of upstream src/frontend/genproto.sh.
set -eu
protoc --version
mkdir -p "$2"
protoc --proto_path="$1" --go_out="$2" --go_opt=paths=source_relative \
  --go-grpc_out="$2" --go-grpc_opt=paths=source_relative "$1/demo.proto"
