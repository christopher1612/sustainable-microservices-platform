# The projection proxy is compiled from proyeccion/main.go; no prebuilt binary is copied.
FROM golang:1.22 AS build
WORKDIR /src
COPY proyeccion/ /src/
RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -o /proyeccion-proxy .

FROM weaveworksdemos/user:0.4.7
USER root
COPY --from=build /proyeccion-proxy /proyeccion-proxy
RUN chmod 755 /proyeccion-proxy
ENTRYPOINT ["/proyeccion-proxy"]
