# Code generation for the thesis images of Online Boutique: protoc and plugins at the
# versions written in the headers of the upstream genproto/*.pb.go of v0.10.7
# (protoc v3.6.1, protoc-gen-go v1.34.2, protoc-gen-go-grpc v1.5.1), on the Go image of
# the upstream Dockerfiles. protoc 3.6.1 is a glibc binary: gcompat runs it on Alpine.
FROM golang:1.27.0-alpine@sha256:4c9fe60190a2a3350ddc51de80d0224b8a6698d12bdfc999fee45ea9d6c46dbc
RUN apk add --no-cache gcompat libstdc++ curl unzip
RUN curl -sSLo /tmp/protoc.zip https://github.com/protocolbuffers/protobuf/releases/download/v3.6.1/protoc-3.6.1-linux-x86_64.zip \
 && echo "6003de742ea3fcf703cfec1cd4a3380fd143081a2eb0e559065563496af27807  /tmp/protoc.zip" | sha256sum -c - \
 && unzip -q /tmp/protoc.zip -d /usr/local && rm /tmp/protoc.zip
RUN GOTOOLCHAIN=local go install google.golang.org/protobuf/cmd/protoc-gen-go@v1.34.2 \
 && GOTOOLCHAIN=local go install google.golang.org/grpc/cmd/protoc-gen-go-grpc@v1.5.1
COPY generar.sh /usr/local/bin/generar.sh
ENTRYPOINT ["/bin/sh", "/usr/local/bin/generar.sh"]
