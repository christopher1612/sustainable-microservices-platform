# The checkout proxy is compiled from checkout/main.go; no prebuilt binary is copied.
FROM golang:1.22 AS build
WORKDIR /src
COPY checkout/ /src/
RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -o /checkout-proxy .

FROM weaveworksdemos/user:0.4.7
USER root
COPY --from=build /checkout-proxy /checkout-proxy
RUN chmod 755 /checkout-proxy
ENTRYPOINT ["/checkout-proxy"]
