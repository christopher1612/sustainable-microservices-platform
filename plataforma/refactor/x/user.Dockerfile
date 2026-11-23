# Flagged user image (tesis-user-x): upstream user 0.4.7 with the overlay in user-src/,
# built with the toolchain of the reference image (Go 1.7 and the glide.lock pins, as
# r2n/user.Dockerfile). The tests of the flags (api/banderas_x_test.go) run in the build
# stage; a failure stops the build. The runtime stage keeps the official image and
# replaces only /user.
FROM golang:1.7 AS build
ENV GOPATH=/go CGO_ENABLED=0
COPY deps.sh /deps.sh
RUN sh /deps.sh
COPY user-src /go/src/github.com/microservices-demo/user
WORKDIR /go/src/github.com/microservices-demo/user
RUN go test -run X ./api/
RUN go build -a -installsuffix cgo -o /user main.go

FROM weaveworksdemos/user:0.4.7
USER root
COPY --from=build /user /user
RUN chmod +x /user && chown myuser:mygroup /user && setcap 'cap_net_bind_service=+ep' /user
USER myuser
